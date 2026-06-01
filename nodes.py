import io
import os
import time
from typing import Iterable

import numpy as np
import torch
from PIL import Image

import folder_paths

try:
    from pptx import Presentation
    from pptx.util import Inches
except Exception as e:
    Presentation = None
    _PPTX_IMPORT_ERROR = e


_EMU_PER_INCH = 914400
_DEFAULT_DPI = 96


def _px_to_emu(px: int, dpi: int = _DEFAULT_DPI) -> int:
    return int(round(px * _EMU_PER_INCH / dpi))


def _tensor_to_pil_rgb(image: torch.Tensor) -> Image.Image:
    if not torch.is_tensor(image):
        raise TypeError("图像输入不是torch.Tensor")

    if image.dim() == 4:
        if image.shape[0] != 1:
            raise ValueError("列表输入的IMAGE应为单张(批次=1)，但检测到批次>1")
        image = image[0]

    if image.dim() != 3:
        raise ValueError(f"不支持的IMAGE维度: {tuple(image.shape)}")

    if image.shape[-1] not in (3, 4):
        raise ValueError(f"不支持的通道数: {image.shape[-1]}")

    x = image.detach().float().clamp(0.0, 1.0)
    if x.shape[-1] == 4:
        x = x[..., :3]
    arr = (x.cpu().numpy() * 255.0).round()
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB")


def _as_image_list(images) -> list[torch.Tensor]:
    if isinstance(images, list):
        out = []
        for it in images:
            if torch.is_tensor(it) and it.dim() == 4 and it.shape[0] == 1:
                out.append(it[0])
            else:
                out.append(it)
        return out

    if torch.is_tensor(images):
        if images.dim() == 4:
            return [images[i] for i in range(images.shape[0])]
        if images.dim() == 3:
            return [images]

    raise TypeError("images必须是IMAGE或IMAGE列表")


def _iter_first(xs: Iterable):
    for x in xs:
        return x
    return None


def _first_value(value):
    if isinstance(value, list):
        return value[0] if value else None
    return value


class HAIGCImagesToPPTX:
    def __init__(self):
        self.output_dir = folder_paths.get_output_directory()
        self.type = "output"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "图像列表": ("IMAGE",),
                "文件名前缀": ("STRING", {"default": "ppt/HAIGC", "multiline": False}),
                "幻灯片尺寸": (["16:9", "4:3", "A4横向", "首图尺寸(96DPI)"], {"default": "首图尺寸(96DPI)"}),
                "填充方式": (["适应(留白)", "铺满(裁剪)"], {"default": "适应(留白)"}),
                "边距(px@96DPI)": ("INT", {"default": 0, "min": 0, "max": 512, "step": 1}),
                "图片格式": (["PNG", "JPEG"], {"default": "PNG"}),
                "JPEG质量": ("INT", {"default": 92, "min": 1, "max": 100, "step": 1}),
            }
        }

    CATEGORY = "HAIGC/PPT"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("PPTX相对路径",)
    FUNCTION = "save_pptx"
    OUTPUT_NODE = True
    INPUT_IS_LIST = True

    def save_pptx(self, **kwargs):
        if Presentation is None:
            msg = f"缺少依赖：python-pptx。请先安装：pip install python-pptx。原始错误：{_PPTX_IMPORT_ERROR}"
            return {"ui": {"text": [msg]}, "result": ("",)}

        images = _as_image_list(kwargs["图像列表"])
        if len(images) == 0:
            raise ValueError("图像列表为空")

        filename_prefix = _first_value(kwargs["文件名前缀"])
        slide_preset = _first_value(kwargs["幻灯片尺寸"])
        fit_mode = _first_value(kwargs["填充方式"])
        margin_px = int(_first_value(kwargs["边距(px@96DPI)"]))
        image_format = _first_value(kwargs["图片格式"])
        jpeg_quality = int(_first_value(kwargs["JPEG质量"]))

        first_img = _iter_first(images)
        first_pil = _tensor_to_pil_rgb(first_img)
        first_w_px, first_h_px = first_pil.size

        prs = Presentation()

        if slide_preset == "首图尺寸(96DPI)":
            prs.slide_width = _px_to_emu(first_w_px, _DEFAULT_DPI)
            prs.slide_height = _px_to_emu(first_h_px, _DEFAULT_DPI)
        elif slide_preset == "4:3":
            prs.slide_width = Inches(10.0)
            prs.slide_height = Inches(7.5)
        elif slide_preset == "A4横向":
            prs.slide_width = Inches(11.69)
            prs.slide_height = Inches(8.27)
        else:
            prs.slide_width = Inches(13.333)
            prs.slide_height = Inches(7.5)

        slide_w = int(prs.slide_width)
        slide_h = int(prs.slide_height)

        margin_emu = _px_to_emu(margin_px, _DEFAULT_DPI)
        avail_w = slide_w - 2 * margin_emu
        avail_h = slide_h - 2 * margin_emu
        if avail_w <= 0 or avail_h <= 0:
            raise ValueError("边距过大，导致可用区域为0")

        blank_layout = prs.slide_layouts[6]

        for img in images:
            pil = _tensor_to_pil_rgb(img)
            img_w_px, img_h_px = pil.size
            img_w_emu = _px_to_emu(img_w_px, _DEFAULT_DPI)
            img_h_emu = _px_to_emu(img_h_px, _DEFAULT_DPI)

            if fit_mode == "铺满(裁剪)":
                scale = max(avail_w / img_w_emu, avail_h / img_h_emu)
            else:
                scale = min(avail_w / img_w_emu, avail_h / img_h_emu)

            pic_w = int(round(img_w_emu * scale))
            pic_h = int(round(img_h_emu * scale))
            left = int(round(margin_emu + (avail_w - pic_w) / 2))
            top = int(round(margin_emu + (avail_h - pic_h) / 2))

            bio = io.BytesIO()
            if image_format == "JPEG":
                pil.save(bio, format="JPEG", quality=jpeg_quality, optimize=True)
            else:
                pil.save(bio, format="PNG", optimize=True)
            bio.seek(0)

            slide = prs.slides.add_slide(blank_layout)
            slide.shapes.add_picture(bio, left, top, width=pic_w, height=pic_h)

        full_output_folder, filename, counter, subfolder, _ = folder_paths.get_save_image_path(
            filename_prefix, self.output_dir, first_w_px, first_h_px
        )
        file = f"{filename}_{counter:05}_.pptx"
        file_path = os.path.join(full_output_folder, file)
        prs.save(file_path)

        result_filename = os.path.join(subfolder, file) if subfolder else file
        return {
            "ui": {
                "text": [result_filename],
                "pptx_filename": [file],
                "pptx_subfolder": [subfolder],
                "pptx_type": [self.type],
            },
            "result": (result_filename,),
        }

    @classmethod
    def IS_CHANGED(cls, **_kwargs):
        return time.time()


NODE_CLASS_MAPPINGS = {
    "HAIGC_ImagesToPPTX": HAIGCImagesToPPTX,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "HAIGC_ImagesToPPTX": "HAIGC 图像列表保存为PPTX",
}

# ComfyUI-HAIGC-ppt

一个用于 **将图像列表保存为 PPTX 文件** 的 ComfyUI 自定义节点。

适合以下场景：

- 批量生成 PPT 幻灯片
- 将一组 AI 生成图片快速整理成演示文稿
- 输出可直接下载的 `.pptx` 文件

## 功能特性

- 支持 `IMAGE` 批次或图像列表输入
- 每张图片自动生成一页 PPT
- 支持多种幻灯片尺寸：
  - `首图尺寸(96DPI)`，默认
  - `16:9`
  - `4:3`
  - `A4横向`
- 支持两种图片填充方式：
  - `适应(留白)`
  - `铺满(裁剪)`
- 支持设置边距
- 支持导出为 `PNG` 或 `JPEG` 嵌入 PPT
- 节点运行成功后可直接点击按钮下载 PPTX

## 节点信息

- 节点分类：`HAIGC/PPT`
- 节点名称：`HAIGC 图像列表保存为PPTX`
- 节点标识：`HAIGC_ImagesToPPTX`

## 安装方法

将本仓库放到 ComfyUI 的 `custom_nodes` 目录下：

```bash
ComfyUI/custom_nodes/ComfyUI-HAIGC-ppt
```

安装依赖：

```bash
python -m pip install -r requirements.txt
```

或单独安装：

```bash
python -m pip install python-pptx
```

安装完成后，**重启 ComfyUI**。

## 依赖

`requirements.txt` 内容：

```txt
python-pptx>=0.6.23
```

## 输入参数

### 图像列表

- 类型：`IMAGE`
- 支持单张、批次图像、图像列表

### 文件名前缀

- 默认值：`ppt/HAIGC`
- 输出会保存到 ComfyUI 的 `output` 目录下

示例输出：

```txt
output/ppt/HAIGC_00001_.pptx
```

### 幻灯片尺寸

- `首图尺寸(96DPI)`：根据第一张图像尺寸创建 PPT 页面，默认
- `16:9`
- `4:3`
- `A4横向`

### 填充方式

- `适应(留白)`：完整显示图片，可能出现留白
- `铺满(裁剪)`：铺满整页，可能裁剪图片边缘

### 边距(px@96DPI)

- 默认值：`0`
- 单位基于 `96 DPI` 的像素换算

### 图片格式

- `PNG`
- `JPEG`

### JPEG质量

- 默认值：`92`
- 当图片格式为 `JPEG` 时生效

## 输出

### PPTX相对路径

- 类型：`STRING`
- 返回生成的 PPTX 相对路径

示例：

```txt
ppt/HAIGC_00001_.pptx
```

## 使用方法

1. 准备一组图片
2. 将图片输入连接到 `HAIGC 图像列表保存为PPTX`
3. 设置文件名前缀、幻灯片尺寸、填充方式等参数
4. 运行工作流
5. 生成成功后：
   - 可在 ComfyUI `output` 目录中找到 `.pptx`
   - 可直接点击节点下方的 `下载PPTX` 按钮下载

## 下载按钮说明

节点执行成功后，会在节点底部自动显示：

```txt
下载PPTX
```

如果没有显示，请按以下顺序检查：

- 确认 `python-pptx` 已正确安装
- 确认节点已经成功执行，没有报错
- 重启 ComfyUI
- 浏览器执行一次强制刷新：`Ctrl + F5`

## 常见问题

### 1. 节点爆红，提示缺少 `python-pptx`

安装依赖：

```bash
python -m pip install -r requirements.txt
```

### 2. 下载按钮不显示

通常是以下原因：

- 前端扩展脚本还没有加载，需重启 ComfyUI
- 浏览器缓存未刷新，执行 `Ctrl + F5`
- 节点执行失败，未生成 PPTX 文件

### 3. 为什么导出的 PPT 页尺寸和原图一致？

当 `幻灯片尺寸` 选择默认值 `首图尺寸(96DPI)` 时，会使用第一张图的宽高作为整份 PPT 的页面尺寸。

### 4. 为什么图片有留白或被裁剪？

这是由 `填充方式` 决定的：

- `适应(留白)`：保留完整图像，可能留白
- `铺满(裁剪)`：优先铺满页面，可能裁切边缘

## 目录结构

```txt
ComfyUI-HAIGC-ppt/
├─ __init__.py
├─ nodes.py
├─ requirements.txt
├─ README.md
└─ web/
   └─ haigc_pptx_download.js
```

## 更新说明

当前版本已包含：

- 图像列表导出 PPTX
- 默认幻灯片尺寸为首图尺寸
- 节点下载按钮
- `requirements.txt`
- `INPUT_IS_LIST=True` 参数兼容修复

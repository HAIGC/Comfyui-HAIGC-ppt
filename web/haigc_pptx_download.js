import { app } from "/scripts/app.js";
import { api } from "/scripts/api.js";

app.registerExtension({
	name: "HAIGC.ImagesToPPTX.Download",
	async beforeRegisterNodeDef(nodeType, nodeData) {
		if (nodeData.name !== "HAIGC_ImagesToPPTX") return;

		const onExecuted = nodeType.prototype.onExecuted;
		nodeType.prototype.onExecuted = function (message) {
			onExecuted?.apply(this, arguments);

			const filename = message?.pptx_filename?.[0];
			if (!filename) return;

			const subfolder = message?.pptx_subfolder?.[0] ?? "";
			const type = message?.pptx_type?.[0] ?? "output";

			const widgetName = "下载PPTX";
			const openDownload = () => {
				const params = new URLSearchParams({
					filename: filename,
					subfolder: subfolder,
					type: type,
				});
				const url = api.apiURL(`/view?${params.toString()}`);
				const a = document.createElement("a");
				a.href = url;
				a.download = filename.split("/").pop() || "slides.pptx";
				a.style.display = "none";
				document.body.appendChild(a);
				a.click();
				setTimeout(() => a.remove(), 0);
			};

			const existing = this.widgets?.find((w) => w.name === widgetName);
			if (!existing) {
				const btn = this.addWidget("button", widgetName, "点击下载", openDownload);
				btn.serialize = false;
			} else {
				existing.callback = openDownload;
			}

			if (typeof this.computeSize === "function" && typeof this.setSize === "function") {
				this.setSize(this.computeSize());
			} else if (typeof this.setSize === "function" && Array.isArray(this.size)) {
				this.setSize([this.size[0], this.size[1] + 30]);
			}
			this.setDirtyCanvas(true, true);
		};
	},
});

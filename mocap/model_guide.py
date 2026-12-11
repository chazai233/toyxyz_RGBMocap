"""Compact model comparison with recorded input and measurement conditions."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QDesktopServices, QTextOption
from PySide6.QtWidgets import QApplication, QDialog, QHBoxLayout, QPushButton, QTextBrowser, QVBoxLayout
from .motion_tools import MOTION_TOOLS
from .theme import appearance_style, set_appearance_style

# exmr-eval-2026-10-22/summary-body.json, clip_01 (210 frames at 30 fps).
# Historical processing-only runs; FlowHMR predates Fast SAM.
# MAMMA: separate 413-frame/three-view manual run (SAM 2.1, VGGT, two people).
# Time includes correction/preview; memory is measured across four inference workers.
BENCHMARKS = {
    'gvhmr': ('7秒<br>1 个视频', '2分01秒', '5.08', '12.47'),
    'flowhmr': ('7秒<br>1 个视频', '2分49秒', '14.89', '22.19'),
    'exmr': ('7秒<br>1 个视频', '1分08秒', '11.32', '19.31'),
    'mamma': ('13.8秒<br>3 个视频<br>2 人', '11分52秒', '6.47', '9.11'),
    'prompthmr': ('14.1秒<br>1 个视频<br>2 人', '3分56秒', '4.61', '8.74'),
    'gemx': ('9.8秒<br>1 个视频<br>1 人', '1分44秒', '3.48', '—'),
}
PROJECT_URLS = {
    'vidihand2': 'https://github.com/NTUYWANG103/ViDiHand',
    'prompthmr': 'https://github.com/yufu-wang/PromptHMR',
    'mamma': 'https://mamma.is.tue.mpg.de/',
    'gvhmr': 'https://github.com/zju3dv/GVHMR',
    'flowhmr': 'https://github.com/flowhmr/flowhmr',
    'exmr': 'https://github.com/twehrbein/ExMR',
    'gemx': 'https://github.com/NVlabs/GEM-X',
}
DESCRIPTIONS = {
    'vidihand2': '在第一人称视频中追踪双手和手指。相机运动将双手放置到 3D 空间并驱动头部。参见 docs/FIRST_PERSON_ARMS.md。',
    'prompthmr': '从单个视频中同时重建多个人物。在我们的主观测试中，它的相对位置和交互可能更准确，但整体动作质量低于 ExMR。接触、深度和穿插仍可能出错。默认为固定相机；可选的移动相机使用带遮罩的 DroidCalib + Metric3D，需要单独的相机编译和两个额外模型。估计的追踪/比例可能漂移。人数默认为 2；0 为自动检测，最多 8 人。无需“查找人物”。“交互提示”默认开启；关闭则沿用官方默认视频流程。身体动作使用 SMPL-X。不追踪手指；未追踪的手指使用固定的中性姿势。支持常规的可选脚部/手部接触校正、重定向以及 FBX/BVH/Blender 导出。需要 Setup_PromptHMR.cmd 和单独的权重。非商业科研许可。参见 docs/models/PROMPTHMR.md。',
    'mamma': '利用同一场表演的两个或更多同步固定相机视频，对一人或多人进行多视角重建。相机数量没有固定上限；实际容量取决于可用内存和显存。自动检测人物，无需“查找人物”。使用 SAM 2.1 遮罩和 FP32 标记点。自动相机在 3D 拟合前结合 VGGT-Omega 位置估计和 GeoCalib 背景重力；手动标定会跳过两者。GeoCalib 使用基础 Flow 支持组件以及模型管理器中的共享检查点。重力不可靠时需要手动标定或更清晰的视角；不会退回到以人物作为竖直参考。会保留身体和手指动作、原始结果以及接触校正后的结果。最适合相互补充的视角；遮挡和错误遮罩可能导致误差。比单视频方法慢。需要独立的 Setup_MAMMA.cmd 运行环境和需注册的受限模型。参见“模型管理器 > 运行环境设置”和 docs/MAMMA.md。',
    'gvhmr': '在我们的测试中整体动作质量最低，但对后空翻等特殊姿势有时更好。没有原生手指追踪。可选的 HandFlow 添加手指动作；FootMR 优化脚踝，HTD 优化身体动作。这些都会增加处理时间。',
    'flowhmr': '速度较慢，但在我们的测试中整体动作质量最好。无需单独的手部附加组件即可追踪身体和手指。动作生成使用 FP32 的 256 查询注意力批次和完整的时间上下文，可降低显存占用，长片段尤为明显。Fast SAM 提供独立的自适应批处理、GPU 手部裁剪和默认开启的 4 帧手部采样。4 帧手部会对中间特征插值：测试中预热后的特征时间减少 41-49%，批大小 16 时已分配显存从 5.43 降至 4.21 GiB，但手指精度、身体/手腕动作和自动接触可能变化。关闭它可逐帧推断手部。“自动”选择 1-16 个空间帧；“低内存”使用 1 帧并保留手部采样。整体任务的提升因情况而异，因为短片段主要耗时在加载上。查询大小、手部间隔、批次和 OOM 重试会显示在控制台和 CMD 中。可选的“优化相机旋转”只改变相机显示。参见 docs/models/FLOWHMR.md。',
    'exmr': '通常速度较快，在我们的测试中动作质量良好。适合作为首次尝试的实用选择。无需单独的手指附加组件即可同时追踪身体和手指。可选的“优化相机旋转”会验证基于背景的小幅修正，只用于相机显示；源动作不变。',
    'gemx': '在我们的测试中，GEM-X 处理片段很快，但整体动作质量相对较低。请在 Windows 上使用单个固定相机视频，并裁剪到 60 秒以内。GEM-X 会自动选择一个主要人物，并在 SOMA Native77 骨架上以 30 fps 重建身体和手指动作。动作校正支持在 Native77 骨架和表面上编辑脚部和手部接触。可将所选 Native77 骨架动作导出为 FBX 或 BVH，将表面和视频导出为 Blender 包，或将动作重定向到导入的角色。原生源数据不使用 SMPL 模型。在 install.cmd 之后运行 Setup_GEMX.cmd，然后在模型管理器中准备其公开资源。复用 ExMR Python 并使用隔离的推理软件包。参见 docs/models/GEMX.md。',
}


DESCRIPTIONS['flowhmr'] += (' 可选的“HaMeR 手指优化”旨在提升手指追踪精度，默认关闭。它使用 ExMR 手部裁剪和高斯旋转平滑，而非 ExMR 学习的 HandMR 推理。只替换手指；无效裁剪保留 FlowHMR 的手部。速度较慢且仍可能抖动。启用它会同时启用 Fast SAM 和 4 帧手部采样；HaMeR 本身逐帧处理。共享的 HaMeR/MANO 文件在模型管理器中准备，由现有的 ExMR 运行环境执行。更改后请运行“重建 3D”。')


def guide_html(selected):
    descriptions = ''.join(
        f"<p><b>{tool.label}</b> &nbsp; <a href=\"{PROJECT_URLS[key]}\">原始项目</a><br>{DESCRIPTIONS[key]}</p>" for key, tool in MOTION_TOOLS.items())
    rows = ''.join(
        ('<tr bgcolor="#303f50">' if key == selected else '<tr>') +
        f'<td><b>{MOTION_TOOLS[key].label}</b></td>' +
        ''.join(f'<td>{value}</td>' for value in values) + '</tr>'
        for key, values in BENCHMARKS.items())
    html = '<html><head><style>\nbody { font-size:12px; } h3 { margin-top:15px; } a { color:#8ed2ff; }\nth { text-align:left; background-color:#333333; } td, th { padding:7px; }\n</style></head><body>\n<h3>选择模型</h3>\n<p>如需实时追踪，请参阅 <a href="https://github.com/toyxyz/rgbmocap_live">RGB MoCap Live</a>。</p>\n<p>以下是基于我们测试视频的主观观察，并非通用排名或精度基准。\n如果某个动作看起来不对，请尝试其他模型。</p>' + descriptions + '\n<p><b>查找人物</b>为 ExMR、FlowHMR 和 GVHMR 提供可选的 SAM 3.1 追踪。先使用 <code>person</code> 提示词，也可以在标记预览中单击人物以保留其轨迹。运行一次 Setup_SAM31.cmd，并在模型管理器中准备公开的 FP16 权重。参见 docs/models/SAM31.md。</p>\n<p>“文件 &gt; 导出”为 SMPL 源动作提供 FBX、BVH 和便携式 Blender 项目。MAMMA 还提供整场景 Blender 包。GEM-X 提供 Native77 FBX、BVH 和 Blender 导出。请保持导出的视频/网格文件夹完整。</p>\n<p><b>资源安全</b>默认开启，位于“资源模式”下方。开启时保留低内存停止和 PyTorch 显存分配上限。关闭则绕过这些限制；自动批处理、支持的低内存路径以及实际的分配错误处理仍然保留。该偏好保存在本地，与项目分开。详情参见 docs/PERFORMANCE.md。</p>\n<h3>记录的处理时间和内存</h3>\n<table width="98%" border="0" cellspacing="1" cellpadding="7">\n<tr><th>模型</th><th>输入</th><th>处理时间</th><th>峰值显存 (GiB)</th><th>峰值内存 (GiB)</th></tr>' + rows + '</table>\n<p>测试电脑：RTX 5090 32 GB · Ryzen 9 9950X · 96 GB 内存。</p>\n<p>GVHMR：开启 HTD + FootMR + HandFlow。FlowHMR：原始 SAM；如今的 Fast SAM 可能\n更快。这三个模型使用同一个七秒片段；其时间不包括\n追踪、程序校正和预览/导出。</p>\n<p>MAMMA 使用了不同的片段：三个缩放到 1920×1080 以内的同步视频，\n两个人，30 fps 下 413 帧。其时间包括准备、校正和预览；\n内存涵盖遮罩、标记点、VGGT 和 3D 拟合。这不是直接的速度对比。\n该行数据早于 SAM 直接读取视频的功能。新的成对四视角测试跳过了中间\nRGB PNG，使遮罩阶段时间减少 17–21%，内存/显存几乎不变且遮罩\n完全相同；这并非整体任务的提速。参见 docs/MAMMA.md 和 docs/PERFORMANCE.md。</p>\n<p>PromptHMR 使用 30 fps 下 422 帧、单个固定相机视频和两个人，\n开启交互提示和程序校正。时间包括追踪、原生推理、\n后优化、校正以及预览/骨骼准备；不包括写出公开 FBX 文件。\n其峰值 CUDA 保留内存为 7.83 GiB。它使用的片段不同于较早的三模型测试。</p>\n<p>GEM-X 使用了单独的 294 帧固定相机片段。其时间包括模型验证、视频准备、推理和 SOMA 网格评估。本次运行未记录峰值内存。</p>\n<p>显存为 PyTorch 峰值已分配内存，而非 GPU 总占用。ExMR/FlowHMR/GVHMR 的内存为\n峰值私有内存；MAMMA/PromptHMR 的内存为工作进程峰值工作集。较早的四模型\n测量早于最新的低内存改动。这些不是最低配置要求。\n结果因输入和电脑而异。</p>\n<p>离线重建模型提供针对脚部和手部接触的动作校正，可在姿态估计后减少滑动。</p></body></html>'
    return appearance_style(html)


class ModelGuideDialog(QDialog):
    def __init__(self, parent, selected):
        super().__init__(parent)
        self.setWindowTitle('动作模型指南')
        self.setMinimumSize(360, 260)
        area = self.screen().availableGeometry()
        self.resize(min(740, max(360, area.width()-80)),
                    min(540, max(260, area.height()-100)))
        layout = QVBoxLayout(self)
        self.browser = QTextBrowser()
        self.browser.setAccessibleName('动作模型说明与短片段基准测试')
        set_appearance_style(self.browser, 'QTextBrowser { font-family:"' + QApplication.font().family() + '"; font-size:12px; padding:6px; }')
        self.browser.setWordWrapMode(QTextOption.WrapAtWordBoundaryOrAnywhere)
        self.browser.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.browser.setTextInteractionFlags(Qt.TextBrowserInteraction)
        self.browser.setOpenLinks(False)
        self.browser.setOpenExternalLinks(False)
        self.browser.anchorClicked.connect(QDesktopServices.openUrl)
        self.browser.setHtml(guide_html(selected))
        layout.addWidget(self.browser)
        actions = QHBoxLayout(); actions.addStretch()
        close = QPushButton('关闭'); close.clicked.connect(self.accept)
        close.setToolTip('关闭模型指南。')
        actions.addWidget(close); layout.addLayout(actions)

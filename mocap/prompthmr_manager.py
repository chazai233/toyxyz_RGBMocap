"""PromptHMR optional-runtime readiness and concise installation guidance."""
from .theme import set_appearance_style
from PySide6.QtWidgets import QWidget,QHBoxLayout,QLabel,QPushButton,QDialog,QVBoxLayout,QTextBrowser,QApplication
from .paths import ROOT
import json


def runtime_panel(parent):
    panel=QWidget();layout=QHBoxLayout(panel);layout.setContentsMargins(0,0,0,0);label=QLabel();label.setWordWrap(True)
    try:
        from .prompthmr_runtime import configuration
        cfg=configuration();label.setText('PromptHMR 运行环境：就绪');label.setToolTip('隔离的 Python：'+cfg['python'])
        try:
            from .prompthmr_camera_runtime import configuration as camera_configuration
            camera_configuration();label.setText(label.text()+'\n移动相机支持：就绪')
        except (OSError,ValueError,RuntimeError):label.setText(label.text()+'\n移动相机支持：可选安装')
        label.setText(label.text()+'\nGeoCalib 选项使用共享的“场景重力 / GeoCalib”文件，不需要 SPEC CamCalib。')
    except (OSError,ValueError,RuntimeError) as error:
        label.setText('PromptHMR 运行环境：需要安装');label.setToolTip(str(error));set_appearance_style(label, 'color:#ffb45c')
    button=QPushButton('运行环境设置...');button.setToolTip('显示独立运行环境的设置、磁盘空间和许可要求。权重在下方准备。')
    button.clicked.connect(lambda:setup_instructions(parent));layout.addWidget(label,1);layout.addWidget(button);return panel


def setup_instructions(parent):
    dialog=QDialog(parent);dialog.setWindowTitle('PromptHMR 运行环境设置');dialog.resize(720,530);layout=QVBoxLayout(dialog)
    browser=QTextBrowser();browser.setOpenExternalLinks(True);browser.document().setDefaultStyleSheet('a { color:#8ed2ff; text-decoration:underline; }')
    size='约 6–8 GiB'
    try:
        report=json.loads((ROOT/'.setup/prompthmr-install-report.json').read_text(encoding='utf8'));size=f"本机上 {report['installed_bytes']/2**30:.2f} GiB"
    except (OSError,ValueError,KeyError):pass
    browser.setHtml(f"<h3>PromptHMR 独立 Windows 运行环境</h3><p>已安装的运行环境：<b>{size}</b>，不含权重和编译工具。安装期间请预留约 <b>18 GiB 可用空间</b>。其他模型环境不受影响。</p>\n<ol><li>为基础程序运行 install.cmd。</li><li>安装 <a href=\"https://visualstudio.microsoft.com/downloads/\">Visual Studio 2022 Build Tools</a>（勾选“使用 C++ 的桌面开发”和 Windows SDK）以及 <a href=\"https://developer.nvidia.com/cuda-12-8-0-download-archive\">CUDA Toolkit 12.8</a>。</li><li>关闭 RGB MoCap 并运行 <b>Setup_PromptHMR.cmd</b>。阅读官方许可提示。安装程序会下载固定版本的源码/软件包，为本机 GPU 编译 SAM2 并验证 CUDA 运算。在可选相机提示处选择 Y 可同时编译 DroidCalib/LieTorch（AGPL/BSD；请查看其许可）。相机支持复用此 Python/Torch，需要约 6 GiB 额外编译空间以及 1.55 GiB 的额外相机权重。固定相机不需要这些额外组件。</li><li>重新打开程序。使用模型管理器下载或导入所有必需文件。已有的标准 SMPL-X Neutral 和 SMPL Neutral 身体文件会被复用；MAMMA 的锁定头部身体是不同的文件。</li></ol>\n<p><a href=\"https://github.com/yufu-wang/PromptHMR/blob/main/LICENSE\">PromptHMR 仅限非商业科研用途</a>。RGB MoCap 不会分发其源码、权重和需注册的身体数据。其他组件保留各自的许可。</p><p>Python 3.11 / Torch 2.7.1 CUDA 12.8 / timm 0.9.0。Torch 版本与其他配置重叠，但 Python ABI 和软件包版本不同。已安装的软件包保持隔离；经验证相同的下载压缩包可以复用。不需要 MAMMA/SDF。</p><p>当前支持：单个视频，固定相机或可选的追踪移动相机，自动追踪最多八个人物，共享世界放置，可选交互提示、校正和 FBX。可选的移动相机会添加 DroidCalib + Metric3D 追踪；不推断手指动画。详情：docs/models/PROMPTHMR.md。日志：.setup/logs/prompthmr-*.log。</p>")
    layout.addWidget(browser);buttons=QHBoxLayout();copy=QPushButton('复制安装命令');copy.clicked.connect(lambda:QApplication.clipboard().setText('cd /d "'+str(ROOT)+'"\r\nSetup_PromptHMR.cmd'));close=QPushButton('关闭');close.clicked.connect(dialog.accept)
    buttons.addWidget(copy);buttons.addStretch();buttons.addWidget(close);layout.addLayout(buttons);dialog.exec();dialog.deleteLater()

"""Runtime readiness and setup instructions for the MAMMA model manager."""
from pathlib import Path
from html import escape
import json
from .theme import set_appearance_style
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication,QDialog,QHBoxLayout,QLabel,QPushButton,QTextBrowser,QVBoxLayout,QWidget
from .paths import ROOT


def runtime_panel(parent):
    panel=QWidget();box=QHBoxLayout(panel);box.setContentsMargins(0,0,0,0)
    label=QLabel();label.setWordWrap(True);label.setTextFormat(Qt.PlainText)
    try:
        from .mamma_runtime import configuration
        cfg=configuration()
        label.setText('MAMMA 运行环境：就绪' if cfg.get('version')==3 else 'MAMMA 运行环境：已单独配置')
        label.setToolTip('Python: '+cfg['python']+'\n引擎：'+cfg['engine']+'\n此环境与单视频模型相互隔离。')
    except (OSError,RuntimeError,ValueError) as error:
        label.setText('MAMMA 运行环境：需要安装');label.setToolTip(str(error));set_appearance_style(label, 'color:#ffb45c')
    button=QPushButton('运行环境设置...')
    button.setToolTip('显示独立 MAMMA 运行环境的安装步骤、磁盘需求和许可条件。模型权重在下方表格中安装。')
    button.clicked.connect(lambda:setup_instructions(parent))
    box.addWidget(label,1);box.addWidget(button)
    return panel


def setup_instructions(parent):
    dialog=QDialog(parent);dialog.setWindowTitle('MAMMA 运行环境设置');dialog.resize(690,530)
    layout=QVBoxLayout(dialog);text=QTextBrowser();text.setOpenExternalLinks(True)
    text.document().setDefaultStyleSheet('a { color: #8ed2ff; text-decoration: underline; }')
    report={}
    try:report=json.loads((ROOT/'.setup/mamma-install-report.json').read_text(encoding='utf-8'))
    except (OSError,ValueError):pass
    size=report.get('installed_bytes',0)
    measured=(f"本机上 {size/1024**3:.2f} GiB" if size else '约 6–8 GiB')
    text.setHtml(f"<h3>MAMMA 独立运行环境</h3>\n<p>安装大小：<b>{measured}</b>，不含模型权重和开发工具。\n安装期间请预留约 <b>18 GiB 可用空间</b>用于下载和编译。其他模型的运行环境不受影响。</p>\n<ol><li>安装 <a href=\"https://visualstudio.microsoft.com/downloads/\">Visual Studio 2022 Build Tools</a>，并勾选\n<b>使用 C++ 的桌面开发</b>和 Windows SDK。</li>\n<li>安装 <a href=\"https://developer.nvidia.com/cuda-12-8-0-download-archive\">NVIDIA CUDA Toolkit 12.8</a>。\n仅有 GPU 驱动不包含编译器。</li>\n<li>保存工作并关闭 RGB MoCap，然后运行程序文件夹中的 <b>Setup_MAMMA.cmd</b>。</li>\n<li>阅读上游许可提示。安装程序会下载固定版本的 Python/软件包和官方源码，\n为本机 GPU 编译 SAM 2 和 SDF，并在启用运行环境前测试 CUDA 内核。</li>\n<li>重新打开程序。选择 MAMMA 并在模型管理器中准备文件。</li></ol>\n<p><a href=\"https://github.com/cuevhv/mamma/blob/main/LICENSE\">MAMMA</a> 和\n<a href=\"https://github.com/cuevhv/pytorch_sdf/blob/main/LICENSE\">pytorch_sdf</a> 采用受限的非商业许可。\nRGB MoCap 不会分发它们的代码和编译模块，而是在本地下载并编译。\n编译工具可能在运行环境之外占用大量磁盘空间。</p>\n<p>需注册的 MAMMA 检查点、对应关系数据以及三个锁定头部的 SMPL-X 身体文件需要\n手动下载。MAMMA 检查点和体表标记点请打开\n<a href=\"https://mamma.is.tue.mpg.de/\">MAMMA 官方网站</a>，点击 <b>Data</b>，\n如有需要先注册，阅读并接受提供方条款，然后登录下载文件。\n回到模型管理器，对每个匹配的行使用<b>导入</b>。\n锁定头部的身体文件来自单独的 SMPL-X 网站。\n表格中提供说明和 SHA-256 校验导入。公开的辅助权重可以在那里下载。</p>\n<p>安装日志：<code>.setup/logs/mamma-*.log</code>。<br>详情：<code>docs/MAMMA.md</code>。</p>")
    layout.addWidget(text);buttons=QHBoxLayout()
    copy=QPushButton('复制安装命令');copy.setToolTip('复制一条在关闭 RGB MoCap 后运行的命令。')
    copy.clicked.connect(lambda:QApplication.clipboard().setText('cd /d "'+str(ROOT)+'"\r\nSetup_MAMMA.cmd'))
    close=QPushButton('关闭');close.clicked.connect(dialog.accept)
    buttons.addWidget(copy);buttons.addStretch();buttons.addWidget(close);layout.addLayout(buttons)
    dialog.exec();dialog.deleteLater()

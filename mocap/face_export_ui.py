"""Shared options for exporting facial expression tracks beside motion files."""
from PySide6.QtWidgets import QCheckBox, QComboBox, QHBoxLayout, QWidget


class FaceExportControls(QWidget):
    def __init__(self, parent=None, shape_keys=False):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.checkbox = QCheckBox('导出面部')
        self.checkbox.setToolTip('将源人物的 ARKit 风格表情保存在动作文件旁边。')
        layout.addWidget(self.checkbox)
        self.format = QComboBox()
        self.format.addItem('RGB MoCap 面部 (.txt)', 'txt')
        self.format.addItem('Unreal Live Link Face (.csv)', 'livelink_csv')
        if shape_keys:
            self.format.addItem('角色形态键 (FBX)', 'shape_keys')
        self.format.setAccessibleName('面部导出格式')
        self.format.setToolTip('TXT 包含追踪状态和源时间。Unreal CSV 会作为 Level Sequence 导入。'
                               + ('“角色形态键”会在 FBX 中驱动以 52 个 ARKit 通道命名的角色形态键。' if shape_keys else ''))
        self.format.hide()
        self.checkbox.toggled.connect(self.format.setVisible)
        layout.addWidget(self.format, 1)
        self.smooth = QCheckBox('平滑面部')
        self.smooth.setChecked(True)
        self.smooth.setToolTip('使用针对各通道的 One Euro 滤波减少表情抖动。取消勾选则导出未平滑的值。已保存的中性表情校准仍然适用。')
        self.smooth.hide()
        self.checkbox.toggled.connect(self.smooth.setVisible)
        layout.addWidget(self.smooth)
        layout.addStretch(1)

    def options(self):
        return dict(export_face=self.checkbox.isChecked(), face_format=self.format.currentData(),
                    smooth_face=self.smooth.isChecked())

    def controls(self):
        # Remembered by the export windows under the same names as options().
        return dict(export_face=self.checkbox, face_format=self.format, smooth_face=self.smooth)

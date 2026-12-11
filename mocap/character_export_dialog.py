"""Export choices for an already baked character."""
from PySide6.QtWidgets import QDialog,QVBoxLayout,QFormLayout,QComboBox,QCheckBox,QLabel,QDialogButtonBox,QMessageBox

from .face_export_ui import FaceExportControls
from .local_choices import apply_choices, control_values, remember, restore

CHOICES = 'character_export'


class CharacterExportDialog(QDialog):
    def __init__(self,kind,parent=None):
        super().__init__(parent)
        self.setWindowTitle('导出角色')
        self.setMinimumWidth(max(440,self.fontMetrics().horizontalAdvance('M')*32))
        layout=QVBoxLayout(self);form=QFormLayout();layout.addLayout(form)
        self.format=QComboBox();self.format.addItem('FBX (.fbx)','fbx')
        if kind=='pmx':self.format.addItem('VMD (.vmd)','vmd')
        form.addRow('格式',self.format)
        self.position_label = QLabel('位置')
        self.vmd_placement = QComboBox()
        self.vmd_placement.addItem('保持原始位置', 'original')
        self.vmd_placement.addItem('放置到原点', 'origin')
        self.vmd_placement.addItem('原地', 'in-place')
        self.position_label.setBuddy(self.vmd_placement)
        self.vmd_placement.setToolTip('“放置到原点”会将第一帧居中并保留位移；“原地”会移除水平根位移。两者都保留高度和旋转。')
        form.addRow(self.position_label, self.vmd_placement)
        self.root_motion_label = QLabel('根运动骨骼')
        self.vmd_root_bone = QComboBox()
        self.vmd_root_bone.addItem('自动', 'auto')
        self.vmd_root_bone.addItem('当前根骨骼', 'root')
        self.vmd_root_bone.addItem('中心 (センター)', 'center')
        self.root_motion_label.setBuddy(self.vmd_root_bone)
        self.vmd_root_bone.setToolTip(
            '启用脚部 IK 且 PMX 支持独立的脚部目标时，“自动”使用“中心”；否则使用“当前根骨骼”。“中心”会将根运动放在 センター 上，让主根骨骼可自由用于摆放位置。'
        )
        form.addRow(self.root_motion_label, self.vmd_root_bone)
        self.vmd_foot_ik = QCheckBox('导出脚部 IK（实验性）')
        self.vmd_foot_ik.setToolTip('在兼容的 PMX 腿部上，整个片段保持启用脚部 IK。导入后请检查膝部和脚部姿势。')
        form.addRow(self.vmd_foot_ik)
        self.mesh=QCheckBox('包含角色网格');self.mesh.setChecked(True)
        self.mesh.setToolTip('勾选：保存角色网格和骨架动画。不勾选：只保存骨架和动画。')
        layout.addWidget(self.mesh)
        self.face_export = FaceExportControls(shape_keys=True)
        layout.addWidget(self.face_export)
        self.note=QLabel();self.note.setWordWrap(True);layout.addWidget(self.note)
        buttons=QDialogButtonBox(QDialogButtonBox.Save|QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept);buttons.rejected.connect(self.reject);layout.addWidget(buttons)
        self.defaults_button = buttons.addButton('默认值', QDialogButtonBox.ResetRole)
        self.defaults_button.clicked.connect(self.reset_defaults)
        self.initial_choices = control_values(self.remembered_controls())
        self.kept_choices=restore(self.remembered_controls(),CHOICES)
        self.format.currentIndexChanged.connect(self.update_format);self.update_format()

    def accept(self):
        options=self.options()
        if options['export_face'] and options['face_format']=='shape_keys' and not options['include_mesh']:
            QMessageBox.warning(self,'导出角色','角色形态键需要带角色网格的 FBX。');return
        try:remember(self.remembered_controls(),CHOICES,self.kept_choices)
        except (OSError,ValueError) as error:
            log=getattr(self.parent(),'log',None)
            if log is not None:log.append('无法保存导出选项：'+str(error))
        super().accept()

    def reset_defaults(self):
        apply_choices(self.remembered_controls(), self.initial_choices)
        self.kept_choices.clear()

    def remembered_controls(self):
        return dict(format=self.format, include_mesh=self.mesh, vmd_placement=self.vmd_placement,
                    vmd_root_bone=self.vmd_root_bone, vmd_foot_ik=self.vmd_foot_ik, **self.face_export.controls())

    def update_format(self):
        vmd=self.format.currentData()=='vmd';self.mesh.setVisible(not vmd)
        self.position_label.setVisible(vmd)
        self.vmd_placement.setVisible(vmd)
        self.root_motion_label.setVisible(vmd)
        self.vmd_root_bone.setVisible(vmd)
        self.vmd_foot_ik.setVisible(vmd)
        self.note.setText('仅动作，以 30 fps 为同一 PMX 模型采样。会保存身体和手指动画；不生成面部动画和物理。' if vmd else '保存重定向后的动作。每个片段保存为单独的文件。')
        self.layout().activate()
        self.fit_note()
        self.adjustSize()

    def fit_note(self):
        self.note.setMinimumHeight(self.note.heightForWidth(max(1,self.note.width())))

    def resizeEvent(self,event):
        super().resizeEvent(event)
        self.fit_note()

    def options(self):
        fmt = self.format.currentData()
        options = dict(format=fmt, include_mesh=fmt=='fbx' and self.mesh.isChecked(), **self.face_export.options())
        if fmt == 'vmd':
            options['vmd_placement'] = self.vmd_placement.currentData()
            options['vmd_root_bone'] = self.vmd_root_bone.currentData()
            options['vmd_foot_ik'] = self.vmd_foot_ik.isChecked()
        return options

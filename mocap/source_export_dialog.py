"""Source-motion export options; existing character exports remain separate."""
from PySide6.QtCore import Qt
from .theme import set_appearance_style
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QComboBox,
    QCheckBox, QLabel, QDialogButtonBox, QDoubleSpinBox, QWidget, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QPlainTextEdit, QAbstractItemView)

from .export_options import FBX_A_POSE_DEGREES
from .face_export_ui import FaceExportControls
from .local_choices import apply_choices, control_values, remember, restore
from .tooltips import tooltip_text

CHOICES = 'source_export'


class SourceExportDialog(QDialog):
    def __init__(self,parent=None,*,show_take_scope=False,default_all_takes=False,validate=None,take_choices=None):
        super().__init__(parent);self.setWindowTitle('导出');self.setFixedSize(660,520)
        self.show_take_scope=show_take_scope
        self.validate=validate
        self.checked_exports=None
        self.take_choices=take_choices
        self.selected_take_paths=None
        self.model=parent.model_choice.currentData() if parent is not None and hasattr(parent,'model_choice') else None
        layout=QVBoxLayout(self);layout.setContentsMargins(18,18,18,18);layout.setSpacing(12)
        form=QFormLayout();form.setVerticalSpacing(12);layout.addLayout(form)
        self.format=QComboBox()
        self.format.addItem('FBX (.fbx)','fbx');self.format.addItem('BVH (.bvh)','bvh')
        self.format.addItem('Blender 项目 + 视频 (.blend)','blend')
        form.addRow('格式',self.format)
        self.take_scope=QComboBox()
        self.take_scope.addItem('当前片段', 'current')
        self.take_scope.addItem('已勾选人物的全部片段', 'all')
        self.take_scope.addItem('所选片段', 'selected')
        self.take_scope.setCurrentIndex(int(default_all_takes and show_take_scope))
        self.take_scope_label=QLabel('导出范围')
        self.take_controls=QWidget()
        range_layout=QHBoxLayout(self.take_controls)
        range_layout.setContentsMargins(0,0,0,0)
        range_layout.addWidget(self.take_scope,1)
        self.choose_takes_button=QPushButton('选择片段…')
        self.choose_takes_button.clicked.connect(self.choose_takes)
        range_layout.addWidget(self.choose_takes_button)
        form.addRow(self.take_scope_label,self.take_controls)
        self.blend_layout = QComboBox()
        self.blend_layout.addItem('多个独立的 Blender 文件', 'separate')
        self.blend_layout.addItem('单个 Blender 文件', 'combined')
        self.blend_layout.setToolTip('将所选人物和片段合并到一条 Blender 时间轴上，或为每个片段各导出一个包。')
        self.blend_layout_label = QLabel('Blender 输出')
        form.addRow(self.blend_layout_label, self.blend_layout)
        self.profile=QComboBox();self.profile.addItem('通用 / Blender','generic')
        if self.model!='gemx':self.profile.addItem('3ds Max Biped','biped')
        self.profile.setToolTip('“通用 / Blender”保留解剖学名称和原始旋转顺序。“3ds Max Biped”使用 Character Studio 名称和统一的 ZXY 旋转。两者都使用米为单位且 Y 轴向上。')
        self.profile_label=QLabel('BVH 配置');form.addRow(self.profile_label,self.profile)
        self.fbx_profile = QComboBox()
        self.fbx_profile.addItem('通用 / Blender', 'generic')
        self.fbx_profile.addItem('UE5 人体模型 (Manny/Quinn)', 'ue5_mannequin')
        self.fbx_profile_label = QLabel('FBX 配置')
        form.addRow(self.fbx_profile_label, self.fbx_profile)
        self.ue5_target = QComboBox()
        self.ue5_target.addItem('Manny', 'manny')
        self.ue5_target.addItem('Quinn', 'quinn')
        self.ue5_target_label = QLabel('目标人体模型')
        form.addRow(self.ue5_target_label, self.ue5_target)
        self.ue5_root = QComboBox()
        self.ue5_root.addItem('根运动', False)
        self.ue5_root.addItem('原地', True)
        self.ue5_root.setToolTip('“根运动”将平面位移保留在根骨骼上；“原地”会移除这部分位移。')
        self.ue5_root_label = QLabel('根骨骼移动')
        form.addRow(self.ue5_root_label, self.ue5_root)
        self.ue5_mesh = QCheckBox('包含人体模型网格')
        self.ue5_mesh.setToolTip('为没有 SK_Mannequin 的项目包含所选人体模型的蒙皮网格。')
        layout.addWidget(self.ue5_mesh)
        self.fbx_rest_pose = QComboBox()
        self.fbx_rest_pose.addItem('T-pose', 't')
        self.fbx_rest_pose.addItem('A-pose', 'a')
        self.fbx_rest_pose.setToolTip(
            f"选择导出 FBX 的参考姿势。A-pose 会将上臂降低到水平线以下 {FBX_A_POSE_DEGREES}°。动作关键帧保持原始姿势。")
        self.fbx_rest_label = QLabel('静止姿势')
        form.addRow(self.fbx_rest_label, self.fbx_rest_pose)
        self.fbx_compatibility=QCheckBox('FBX 兼容模式 (Maya)')
        self.fbx_compatibility.setToolTip('使用内置 Blender 运行环境写出适用于 Maya 和 Blender 的 FBX。不勾选则使用原始 FBX 写出器。')
        layout.addWidget(self.fbx_compatibility)
        self.whole_scene=QCheckBox('MAMMA 整个场景：身体网格和所有相机');layout.addWidget(self.whole_scene)
        self.whole_scene.setToolTip('导出已勾选的人物、精确的动画表面、参考骨架以及每个已标定的相机/视频。保留原始时间轴。网格缓存可能很大。')
        self.tpose=QCheckBox('在动作前添加 T-pose');self.tpose.setChecked(False)
        layout.addWidget(self.tpose)
        self.place_at_origin=QCheckBox('放置到原点');layout.addWidget(self.place_at_origin)
        self.place_at_origin.setToolTip('将每个人物导出的第一帧在世界 X/Z 上居中。高度和位移会保留。各人物独立居中，相对位置会改变。')
        self.symmetric_rest=QCheckBox('对称静止姿势');layout.addWidget(self.symmetric_rest)
        self.symmetric_rest.setToolTip('使用左右镜像的静止骨骼（成对长度取平均）和竖直的脊柱。动画旋转和时间保持不变；比例变化可能导致手脚位置移动。仅影响导出文件。')
        self.animate_camera=QCheckBox('导出已保存的相机追踪');self.animate_camera.setChecked(True);layout.addWidget(self.animate_camera)
        self.background_refine=QCheckBox('优化相机旋转');layout.addWidget(self.background_refine)
        from .camera_ui import BACKGROUND_HELP
        self.background_refine.setToolTip(BACKGROUND_HELP)
        if parent is not None and hasattr(parent,'camera_tools'):self.background_refine.setChecked(parent.camera_tools.background_options().get(self.model,False))
        self.translation_scale=QDoubleSpinBox();self.translation_scale.setRange(0,100);self.translation_scale.setDecimals(3);self.translation_scale.setValue(1);self.translation_scale.setSingleStep(.1)
        if parent is not None and hasattr(parent,'camera_tools'):self.translation_scale.setValue(parent.camera_tools.scale.value())
        self.translation_scale.setToolTip('近似已保存的相机运动。0 固定相机中心；1 使用估计值。不会改变源动画。')
        self.scale_label=QLabel('相机运动比例');form.addRow(self.scale_label,self.translation_scale)
        self.face_export = FaceExportControls()
        layout.addWidget(self.face_export)
        self.note=QLabel();self.note.setWordWrap(True);layout.addWidget(self.note)
        self.validation_error=QPlainTextEdit()
        self.validation_error.setReadOnly(True)
        self.validation_error.setFixedHeight(90)
        self.validation_error.setAccessibleName('导出阻碍与修复方法')
        set_appearance_style(self.validation_error, 'color: #f2b899;')
        self.validation_error.hide()
        layout.addWidget(self.validation_error)
        self.take_scope.currentIndexChanged.connect(self.update_format)
        layout.addStretch(1)
        buttons=QDialogButtonBox(QDialogButtonBox.Save|QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Save).setText('继续...');buttons.accepted.connect(self.accept);buttons.rejected.connect(self.reject);layout.addWidget(buttons)
        self.defaults_button = buttons.addButton('默认值', QDialogButtonBox.ResetRole)
        self.defaults_button.clicked.connect(self.reset_defaults)
        self.initial_choices = control_values(self.resettable_controls())
        self.initial_camera_scale = self.translation_scale.value()
        self.kept_choices=restore(self.remembered_controls(),CHOICES)
        for signal in (self.format.currentIndexChanged,self.fbx_profile.currentIndexChanged,self.fbx_rest_pose.currentIndexChanged,self.blend_layout.currentIndexChanged,self.whole_scene.toggled,self.animate_camera.toggled):signal.connect(self.update_format)
        self.update_format()
    def update_format(self):
        fmt=self.format.currentData();blend=fmt=='blend';whole=blend and self.model=='mamma' and self.whole_scene.isChecked()
        self.take_scope_label.setVisible(self.show_take_scope)
        self.take_controls.setVisible(self.show_take_scope)
        self.choose_takes_button.setVisible(self.take_scope.currentData()=='selected')
        self.validation_error.hide()
        self.profile_label.setVisible(fmt=='bvh');self.profile.setVisible(fmt=='bvh')
        mannequin = fmt == 'fbx' and self.fbx_profile.currentData() == 'ue5_mannequin'
        for control in (self.fbx_profile_label, self.fbx_profile):
            control.setVisible(fmt == 'fbx')
        for control in (self.ue5_target_label, self.ue5_target, self.ue5_root_label, self.ue5_root):
            control.setVisible(mannequin)
        self.ue5_mesh.setVisible(mannequin)
        self.fbx_compatibility.setVisible(fmt == 'fbx' and not mannequin)
        self.blend_layout_label.setVisible(blend and not whole)
        self.blend_layout.setVisible(blend and not whole)
        self.fbx_rest_label.setVisible(fmt == 'fbx' and not mannequin)
        self.fbx_rest_pose.setVisible(fmt == 'fbx' and not mannequin)
        leading = self.fbx_rest_pose.currentText() if fmt == 'fbx' else 'T-pose'
        self.tpose.setText(f"在动作前添加 {leading}")
        self.tpose.setToolTip(f"在第一帧动作的根位置插入 {leading}。原始动作将推迟一帧开始。")
        self.whole_scene.setVisible(blend and self.model=='mamma')
        self.tpose.setVisible(not whole and not mannequin)
        for control in (self.place_at_origin, self.symmetric_rest):
            control.setVisible(not blend and not mannequin)
        self.animate_camera.setVisible(blend and not whole)
        camera=blend and not whole and self.model in ('flowhmr','exmr')
        self.background_refine.setVisible(camera);self.background_refine.setEnabled(self.animate_camera.isChecked())
        self.scale_label.setVisible(camera);self.translation_scale.setVisible(camera);self.translation_scale.setEnabled(self.animate_camera.isChecked())
        if mannequin:
            self.note.setText('导出用于 SK_Mannequin 的动画。如需导入到没有该骨架的项目中，请包含网格。')
            self.layout().activate()
            return
        if self.model=='gemx':
            self.symmetric_rest.hide();self.symmetric_rest.setEnabled(False)
            if blend:self.tpose.hide();self.animate_camera.hide()
            self.note.setText('在新的 Blender 包文件夹中导出原生 SOMA 骨架、精确的动画表面和同步视频。请保持文件在一起。' if blend else
                              '以 30 fps 导出所选的 SOMA Native77 骨架和动作。可选的第一帧使用所选的 FBX 静止姿势。' if fmt == 'fbx' else
                              '以 30 fps 导出所选的 SOMA Native77 骨架和动作。BVH 使用米为单位且 Y 轴向上。可选的第一帧使用原生静止姿势。')
            self.layout().activate()
            return
        text=('创建一个包含 .blend、视频和网格缓存的新文件夹，请保持文件夹完整。身体为烘焙的 PC2 表面；骨架是独立的可编辑参考。不会插入 T-pose。' if whole else
              '将所选人物和片段放入同一个 .blend 的共享时间轴。请将同步视频放在其旁边。' if blend and self.blend_layout.currentData() == 'combined' else
              '创建一个包含 .blend 和同步视频的新文件夹，请保持两者在一起。视频是相机视图背景，而非渲染背景。已保存的相机运动为近似值。' if blend else
              '使用所选的 FBX 静止姿势导出所选源骨架。匹配的第一帧动画为可选项。' if fmt == 'fbx' else
              '导出所选源骨架。BVH 使用米为单位且 Y 轴向上。T-pose 是可选的第一帧动画。')
        self.note.setText(text)
        self.layout().activate()
    def choose_takes(self):
        if self.take_choices is None:
            return
        try:
            choices=self.take_choices()
        except (OSError, ValueError, KeyError) as error:
            self.validation_error.setPlainText(str(error))
            self.validation_error.show()
            return
        initial=self.selected_take_paths
        if initial is None:
            initial={getattr(self.parent(), 'project', None)}
        dialog=TakeSelectionDialog(choices, initial, self)
        if dialog.exec()==QDialog.Accepted:
            self.selected_take_paths=dialog.selected_paths()
            count=len(self.selected_take_paths)
            self.choose_takes_button.setText(f"选择片段…（{count}）")
            self.validation_error.hide()

    def accept(self):
        if self.validate is not None:
            try:
                self.checked_exports=self.validate(self.options())
            except (OSError, ValueError, KeyError) as error:
                from .storage import path_error_message
                self.validation_error.setPlainText(path_error_message(error))
                self.validation_error.show()
                return
        try:remember(self.remembered_controls(),CHOICES,self.kept_choices)
        except (OSError,ValueError) as error:
            log=getattr(self.parent(),'log',None)
            if log is not None:log.append('无法保存导出选项：'+str(error))
        super().accept()

    def reset_defaults(self):
        apply_choices(self.resettable_controls(), self.initial_choices)
        self.translation_scale.setValue(self.initial_camera_scale)
        self.kept_choices.clear()
        self.update_format()

    def resettable_controls(self):
        return dict(self.remembered_controls(), blend_layout=self.blend_layout,
                    whole_scene=self.whole_scene, animate_camera=self.animate_camera,
                    background_refine=self.background_refine)

    def remembered_controls(self):
        # Take scope and chosen takes belong to the open project; they are not remembered.
        return dict(format=self.format,bvh_profile=self.profile,fbx_profile=self.fbx_profile,
                    ue5_target=self.ue5_target,ue5_in_place=self.ue5_root,ue5_include_mesh=self.ue5_mesh,
                    fbx_rest_pose=self.fbx_rest_pose,fbx_compatibility=self.fbx_compatibility,
                    prepend_tpose=self.tpose,place_at_origin=self.place_at_origin,symmetric_rest=self.symmetric_rest,
                    **self.face_export.controls())

    def options(self):
        fmt=self.format.currentData();whole=fmt=='blend' and self.model=='mamma' and self.whole_scene.isChecked()
        scope=self.take_scope.currentData() if self.show_take_scope else ('all' if whole else 'current')
        selection=dict(take_scope=scope,**self.face_export.options())
        if scope=='selected':
            selection['selected_takes']=self.selected_take_paths or ()
        if self.model=='gemx' and fmt=='blend':
            return dict(format='blend',animate_camera=False,blend_layout=self.blend_layout.currentData(),
                        **selection)
        value=dict(format='blend_scene' if whole else fmt,bvh_profile=self.profile.currentData() if fmt=='bvh' else 'generic',prepend_tpose=self.tpose.isChecked() and not whole,**selection)
        if fmt == 'fbx':
            value['fbx_profile'] = self.fbx_profile.currentData()
            if value['fbx_profile'] == 'ue5_mannequin':
                return dict(value, ue5_target=self.ue5_target.currentData(),
                            ue5_in_place=self.ue5_root.currentData(), ue5_include_mesh=self.ue5_mesh.isChecked(),
                            prepend_tpose=False,
                            place_at_origin=False, symmetric_rest=False)
            value['fbx_compatibility'] = self.fbx_compatibility.isChecked()
            value['fbx_rest_pose'] = self.fbx_rest_pose.currentData()
        value.update(place_at_origin=self.place_at_origin.isChecked() and fmt in ('fbx','bvh'),symmetric_rest=self.model!='gemx' and self.symmetric_rest.isChecked() and fmt in ('fbx','bvh'))
        if fmt=='blend':value.update(blend_layout=self.blend_layout.currentData(),animate_camera=self.animate_camera.isChecked(),background_refine=self.background_refine.isChecked() and self.animate_camera.isChecked() and self.model in ('flowhmr','exmr'),camera_translation_scale=self.translation_scale.value())
        return value


class TakeSelectionDialog(QDialog):
    def __init__(self, choices, initial, parent=None):
        super().__init__(parent)
        self.setWindowTitle('选择片段')
        self.resize(620,380)
        self.choices=choices
        self.paths=[choice.project for choice in choices]
        layout=QVBoxLayout(self)
        self.table=QTableWidget(len(choices),3,self)
        self.table.setHorizontalHeaderLabels(['人物 / 片段','帧范围','状态'])
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.verticalHeader().hide()
        self.table.horizontalHeader().setSectionResizeMode(0,QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1,QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2,QHeaderView.ResizeToContents)
        layout.addWidget(self.table)
        for row,choice in enumerate(choices):
            name=QTableWidgetItem(f"{choice.person_name} · 片段 {choice.number}")
            flags=Qt.ItemIsEnabled | Qt.ItemIsSelectable
            name.setFlags(flags | Qt.ItemIsUserCheckable if choice.source is not None else flags)
            if choice.source is not None:
                name.setCheckState(Qt.Checked if choice.project in initial else Qt.Unchecked)
            self.table.setItem(row,0,name)
            for column,text in ((1,choice.frames),(2,choice.status)):
                item=QTableWidgetItem(text)
                item.setFlags(flags)
                self.table.setItem(row,column,item)
            if choice.issue is not None:
                detail=choice.issue.report(choice.label)
                for column in range(self.table.columnCount()):
                    self.table.item(row,column).setToolTip(tooltip_text(detail))
        self.details=QPlainTextEdit()
        self.details.setReadOnly(True)
        self.details.setFixedHeight(85)
        self.details.setAccessibleName('所选片段详情')
        layout.addWidget(self.details)
        self.table.currentCellChanged.connect(self.update_details)
        if choices:
            first_problem=next((row for row,choice in enumerate(choices) if choice.issue is not None),0)
            self.table.setCurrentCell(first_problem,2)
        buttons=QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        accept=buttons.button(QDialogButtonBox.Ok)
        accept.setEnabled(bool(self.selected_paths()))
        self.table.itemChanged.connect(lambda _item: accept.setEnabled(bool(self.selected_paths())))

    def update_details(self, row, *_):
        if row<0:
            self.details.clear()
            return
        choice=self.choices[row]
        self.details.setPlainText(choice.issue.report(choice.label) if choice.issue else
                                  f"{choice.label}\n可以导出。")

    def selected_paths(self):
        return {path for row,path in enumerate(self.paths)
                if self.table.item(row,0).checkState()==Qt.Checked}

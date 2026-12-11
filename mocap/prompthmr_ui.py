"""Lightweight PromptHMR controls and worker queue; no model imports in Qt."""
import json,uuid
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget,QVBoxLayout,QGroupBox,QLabel,QSpinBox,QCheckBox,QComboBox


class PromptHMRWorkspace:
    def build_prompthmr_settings(self):
        from .prompthmr_fastcam import SOURCE_URL

        page=QWidget();page.setProperty('motion_tool','prompthmr')
        layout=QVBoxLayout(page);layout.setContentsMargins(0,0,0,0);layout.setSpacing(10);layout.setAlignment(Qt.AlignTop)
        group=QGroupBox('PromptHMR 设置');box=QVBoxLayout(group);box.setSpacing(7);layout.addWidget(group)
        box.addWidget(QLabel('相机'))
        self.prompthmr_camera=QComboBox();self.prompthmr_camera.addItem('固定相机','static');self.prompthmr_camera.addItem('移动相机 / DroidCalib + Metric3D','moving')
        self.prompthmr_camera.addItem('固定相机 + GeoCalib','static_geocalib')
        self.prompthmr_camera.addItem('移动相机 + GeoCalib','moving_geocalib')
        self.prompthmr_camera.setItemData(2, '固定相机，并由 GeoCalib 估计背景竖直方向。', Qt.ToolTipRole)
        self.prompthmr_camera.setItemData(3, 'DroidCalib + Metric3D 轨迹，并由 GeoCalib 估计背景竖直方向。', Qt.ToolTipRole)
        self.prompthmr_camera.setToolTip('“固定”和“移动”默认使用 SPEC。选择 GeoCalib 变体可从多个背景帧估计竖直方向。两种变体中“移动”都使用 DroidCalib + Metric3D。运行“重建 3D”以应用。')
        box.addWidget(self.prompthmr_camera)
        box.addWidget(QLabel('人物'))
        self.prompthmr_people=QSpinBox();self.prompthmr_people.setRange(0,8);self.prompthmr_people.setValue(2)
        self.prompthmr_people.setToolTip('一起追踪的最大人数。0 为自动检测，本程序中最多 8 人。双人交互建议从 2 开始。目标人物应在开头附近可见；这不是身份选择器。在“重建 3D”时生效。')
        box.addWidget(self.prompthmr_people)
        self.prompthmr_interaction=QCheckBox('交互提示');self.prompthmr_interaction.setChecked(True)
        self.prompthmr_interaction.setToolTip('让 PromptHMR 将人物作为整体考虑。可能改善交互时的相对位置；不保证手部接触，也不能防止身体穿插。关闭则沿用官方默认视频流程。在“重建 3D”时生效。')
        box.addWidget(self.prompthmr_interaction)
        self.prompthmr_fastcam=QCheckBox('FastCam 世界校正（实验性）')
        self.prompthmr_fastcam.setToolTip('将 WorldHMR-FastCam 轨迹和相机优化器与推断出的 PromptHMR 人物结合使用。使用已安装的 PromptHMR 模型。运行一次 Setup_FastCam.cmd 以安装优化器。官方源码：'+SOURCE_URL)
        box.addWidget(self.prompthmr_fastcam)
        self.prompthmr_fastcam.toggled.connect(self.prompthmr_settings_changed)
        self.prompthmr_notice=QLabel();self.prompthmr_notice.setWordWrap(True);self.prompthmr_notice.setTextFormat(Qt.PlainText);box.addWidget(self.prompthmr_notice)
        group.setToolTip('单视频固定或移动相机。SAM2 追踪、PromptHMR 图像/视频推理以及原生世界后优化。不推断手指动画。“低内存”保留有界的图像/深度批次；未实现额外的卸载。')
        self.prompthmr_camera.currentIndexChanged.connect(self.prompthmr_settings_changed)
        self.prompthmr_people.valueChanged.connect(self.prompthmr_settings_changed)
        self.prompthmr_interaction.toggled.connect(self.prompthmr_settings_changed)
        self.model_pages.addWidget(page)
        self.model_choice.setItemData(self.model_choice.findData('prompthmr'),'PromptHMR：共享场景的单视频捕捉，尤其适合有交互的人物。固定或移动相机；无手指动画。独立的可选运行环境。',Qt.ToolTipRole)

    def prompthmr_options(self):
        from .prompthmr_pipeline import options
        return options(dict(people=self.prompthmr_people.value(),interaction=self.prompthmr_interaction.isChecked(),
                            camera=self.prompthmr_camera.currentData(),fastcam=self.prompthmr_fastcam.isChecked()))

    def restore_prompthmr_options(self,value):
        from .prompthmr_pipeline import options
        value=options(value)
        mode = value.get('camera','static')
        if value.get('gravity')=='geocalib':
            mode += '_geocalib'
        self.prompthmr_camera.blockSignals(True)
        self.prompthmr_camera.setCurrentIndex(self.prompthmr_camera.findData(mode))
        self.prompthmr_camera.blockSignals(False)
        for control,setting in ((self.prompthmr_people,value['people']),(self.prompthmr_interaction,value['interaction']),
                                (self.prompthmr_fastcam,value.get('fastcam',False))):
            control.blockSignals(True)
            if isinstance(control,QCheckBox):control.setChecked(setting)
            else:control.setValue(setting)
            control.blockSignals(False)

    def prompthmr_settings_changed(self,*_):
        if hasattr(self,'readiness'):self.update_readiness()

    def sync_prompthmr_controls(self):
        if self.model_choice.currentData()!='prompthmr':return
        self.find_person_button.hide()
        self.people_help_dialog.setText('PromptHMR 在“重建 3D”时一并追踪人物，无需“查找人物”。选择固定或移动相机，双人交互时将“人物”设为 2，或设为 0 自动检测（最多 8 人）。目标人物应在开头附近可见。\n\n重建后，勾选行以显示人物，选中行可编辑接触。所有人物共用一个推断出的世界。“交互提示”不保证接触，也不能防止穿插。不会生成手指动画。')
        self.prompthmr_people.setEnabled(not self.busy);self.prompthmr_interaction.setEnabled(not self.busy);self.prompthmr_camera.setEnabled(not self.busy)
        self.prompthmr_fastcam.setEnabled(not self.busy)
        message=''
        try:
            from .prompthmr_runtime import configuration
            configuration()
            selected = self.prompthmr_options()
            if selected.get('camera')=='moving':
                from .prompthmr_camera_runtime import configuration as camera_configuration
                camera_configuration()
            if selected.get('gravity')=='geocalib':
                from .camera_alignment_support import configuration as gravity_configuration
                gravity_configuration()
            if self.prompthmr_fastcam.isChecked():
                from .prompthmr_fastcam import source_files
                from .prompthmr_fastcam_install import source_folder
                source_files(source_folder())
            if self.project is not None:
                state=json.loads((self.project/'project.json').read_text(encoding='utf8'));saved=state.get('prompthmr_options',{})
                if saved!=self.prompthmr_options():message='PromptHMR 设置已更改。请运行“重建 3D”以应用；当前仍显示之前的动作。'
                elif state.get('pipeline',{}).get('model')=='prompthmr':
                    receipt=self.project/'prompthmr_source.json'
                    if receipt.is_file() and not json.loads(receipt.read_text(encoding='utf8')).get('native',{}).get('hand_pose_policy'):
                        message='旧版 PromptHMR 手指占位数据。请运行“重建 3D”以刷新手部；已验证的推理缓存会被复用。'
        except (OSError,ValueError,RuntimeError) as error:
            message=str(error);self.run_button.setEnabled(False)
        self.prompthmr_notice.setText(message);self.prompthmr_notice.setVisible(bool(message))
        self.run_button.setToolTip('使用所选相机模式，从单个视频中一起追踪并重建人物。保留共享的推断场景，然后可选地应用动作校正。不追踪手指。')

    def run_prompthmr(self):
        if self.busy or self.contact_saving or not self.video_path or not self.info:return
        try:
            from .prompthmr_runtime import configuration
            from .models import BY_KEY,ready
            from .prompthmr_models import required_keys
            from .offline_jobs import single_root, write_jobs
            configuration()
            selected = self.prompthmr_options()
            if selected.get('camera')=='moving':
                from .prompthmr_camera_runtime import configuration as camera_configuration
                camera_configuration()
            if selected.get('gravity')=='geocalib':
                from .camera_alignment_support import configuration as gravity_configuration
                gravity_configuration()
            if any(not ready(BY_KEY[key]) for key in required_keys(selected)):
                self.status.setText('请在模型管理器中准备所需的 PromptHMR 相机和身体文件。')
                self.open_model_manager()
                return
            interpolation = self.selected_interpolation()
            if not self.ready_for_interpolation(interpolation):
                return
            first,end=self.processing_range()
            root = self.workspace_root or single_root(self.video_path, self.info)
            _, jobs = write_jobs('prompthmr', dict(root=str(root), video=str(self.video_path), start=first,
                                 end=end, interpolation=interpolation, options=selected,
                                 fps_mode=self.motion_fps.currentData(),
                                 correction_enabled=self.motion_correction.isChecked(), correction=self.selected_correction_options()))
            self.start_jobs(jobs)
        except (OSError,ValueError,RuntimeError) as error:self.status.setText('无法启动 PromptHMR：'+str(error))

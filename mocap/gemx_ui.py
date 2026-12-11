"""Settings and launch for the optional GEM-X worker."""

import json
import uuid

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QGroupBox, QLabel, QMessageBox, QVBoxLayout, QWidget

from .gemx_runtime import configuration


class GemXWorkspace:

    def build_gemx_settings(self):
        from .gemx_options import SMOOTHING, SMOOTHING_HELP
        from .tooltips import tooltip_text
        from .workspace_ui import WrappedLabel

        page = QWidget()
        page.setProperty('motion_tool', 'gemx')
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        layout.setAlignment(Qt.AlignTop)
        group = QGroupBox('GEM-X 设置')
        box = QVBoxLayout(group)
        box.setSpacing(7)
        layout.addWidget(group)
        box.addWidget(QLabel('平滑'))
        self.gemx_smoothing = QComboBox()
        for key, label in SMOOTHING.items():
            self.gemx_smoothing.addItem(label, key)
        self.gemx_smoothing.setToolTip(tooltip_text(SMOOTHING_HELP))
        self.gemx_smoothing.currentIndexChanged.connect(self.gemx_settings_changed)
        box.addWidget(self.gemx_smoothing)
        self.gemx_notice = WrappedLabel()
        self.gemx_notice.setObjectName('muted')
        self.gemx_notice.hide()
        box.addWidget(self.gemx_notice)
        self.model_pages.addWidget(page)

    def gemx_options(self):
        from .gemx_options import options
        return options({'smoothing': self.gemx_smoothing.currentData()})

    def restore_gemx_options(self, value):
        from .gemx_options import options
        try:
            value = options(value)
        except ValueError:
            value = options()
        self.gemx_smoothing.blockSignals(True)
        self.gemx_smoothing.setCurrentIndex(self.gemx_smoothing.findData(value['smoothing']))
        self.gemx_smoothing.blockSignals(False)

    def gemx_settings_changed(self, *_):
        if hasattr(self, 'readiness'):
            self.update_readiness()

    def sync_gemx_controls(self):
        self.gemx_smoothing.setEnabled(not self.busy)
        if self.model_choice.currentData() != 'gemx':
            return
        message = ''
        if self.project is not None:
            try:
                state = json.loads((self.project / 'project.json').read_text(encoding='utf-8'))
                from .gemx_options import options
                if (state.get('pipeline', {}).get('model') == 'gemx'
                        and options(state.get('gemx_options')) != self.gemx_options()):
                    message = '运行“重建 3D”以应用平滑。'
            except (OSError, ValueError, AttributeError):
                pass
        self.gemx_notice.setText(message)
        self.gemx_notice.setVisible(bool(message))
        self.find_person_button.hide()
        self.people_help_dialog.setText(
            'GEM-X 会从单个固定相机视频中自动选择主要人物。请使用目标人物清晰可见的片段。勾选该行以显示重建的人物。')
        self.run_button.setToolTip('将单个固定相机片段重建为原生 SOMA 表面和骨架。')
        self.export_action.setToolTip('将原生 SOMA 导出为 FBX、BVH 或便携式 Blender 包。选择已重定向的角色可导出其动作。')
        self.run_button.setEnabled(not self.busy and not self.contact_saving)

    def show_gemx_start_error(self, reason):
        message = '无法启动 GEM-X：' + reason
        self.status.setText(message)
        self.log.append(message)
        QMessageBox.warning(self, 'GEM-X', reason)

    def run_gemx(self):
        if self.busy or self.contact_saving:
            return
        if not self.info or not self.video_path:
            self.show_gemx_start_error('重建前请先打开视频。')
            return
        from .models import missing
        from .offline_jobs import single_root, write_jobs

        try:
            configuration()
            if missing('gemx_assets'):
                self.status.setText('请在模型管理器中准备缺失的 GEM-X 文件。')
                self.open_model_manager()
                return
            interpolation = self.selected_interpolation()
            if not self.ready_for_interpolation(interpolation):
                return
            start, end = self.processing_range()
            if end - start > 60.001 or round((end - start) * 30) < 4:
                raise ValueError('请裁剪为 30 fps 下 4–1,800 帧（最长 60 秒）。')
            root = self.workspace_root or single_root(self.video_path, self.info)
            _, jobs = write_jobs('gemx', dict(root=str(root), video=str(self.video_path),
                                 start=start, end=end, interpolation=interpolation,
                                 correct=self.motion_correction.isChecked(), correction=self.selected_correction_options(),
                                 gemx_options=self.gemx_options()))
            self.start_jobs(jobs)
        except (OSError, ValueError, RuntimeError) as error:
            self.show_gemx_start_error(str(error))

"""Link the optional face worker to the ordinary offline processing queue."""
import json

from PySide6.QtCore import QSignalBlocker, Qt
from .face_data import FILE, face_options, manifest, root_for, saved_options

FACE_OPTION_BOXES = (('sensitive_detection', 'face_sensitive'), ('jaw_from_lips', 'face_jaw'),
                     ('steady_blinks', 'face_steady_blinks'))


class FaceWorkspace:
    def face_project(self):
        if self.project is None:
            return None
        root = self.people_root if self.people_root is not None else root_for(self.project)
        return root if (root/'input.mp4').is_file() else None

    def face_job(self):
        root = self.face_project()
        if root is None:
            return None
        arguments = ['--project',str(root)]
        if self.people_state is not None:
            selected = self.checked_people()
            if not selected:
                return None
            for person in selected:
                arguments += ['--person',str(person['id'])]
        arguments += ['--face-options',json.dumps(self.selected_face_options())]
        return 'face_track',arguments

    def selected_face_options(self):
        return {key: getattr(self, name).isChecked() for key, name in FACE_OPTION_BOXES}

    def restore_face_options(self, options):
        options = face_options(options)
        for key, name in FACE_OPTION_BOXES:
            box = getattr(self, name)
            with QSignalBlocker(box):
                box.setChecked(options[key])

    def face_options_toggled(self, _checked=False):
        # The face job saves the options; it tracks again only if a capture option changed.
        if self.track_face.isChecked():
            self.track_face_toggled(True)

    def face_playback_archive(self, root):
        from .face_playback import FacePlayback

        if not hasattr(self, '_face_playback'):
            self._face_playback = FacePlayback(self)
            self._face_playback.changed.connect(self.face_playback_ready)
        return self._face_playback.request(root)

    def face_playback_ready(self):
        cache = self._face_playback
        if cache.closed:
            return
        if cache.error:
            self.log.append('面部回放不可用：' + cache.error)
        self._stream_frame = None
        self.update_face_overlay(refresh=True)

    def close_face_playback(self):
        if hasattr(self, '_face_playback'):
            self._face_playback.close()

    def neutral_face_person(self):
        item = self.people_list.currentItem()
        if item is not None and isinstance(item.data(Qt.UserRole), str):
            raise ValueError('请在人物列表中选择人物，而不是角色。')
        person = self.current_person()
        if person is None or not isinstance(person.get('id'), int):
            raise ValueError('请先在人物列表中选择一个人物。')
        return person

    def update_neutral_face_controls(self, archive):
        if not hasattr(self, 'set_neutral_face'):
            return
        ready = archive is not None and not self.busy and not self.contact_saving
        try:
            person = self.neutral_face_person()
            ident = person['id']
            ready = ready and ident in archive.index
        except (ValueError, AttributeError):
            person, ident, ready = None, None, False
        frame = archive.neutral_frames.get(ident) if archive is not None else None
        name = person.get('name', '人物 ' + str(ident)) if person else '面部'
        self.set_neutral_face.setEnabled(bool(ready))
        self.reset_neutral_face.setEnabled(bool(ready and frame is not None))
        self.neutral_face_note.setText(name + (' · 中性帧 ' + str(frame + 1)
                                               if frame is not None else ' · 中性：默认'))

    def set_current_neutral_face(self):
        if self.busy or self.contact_saving:
            return
        try:
            from .face_neutral import set_neutral
            root = self.face_project()
            archive = self.face_playback_archive(root)
            if archive is None:
                raise ValueError('请等待已保存的面部追踪数据加载完成，或先运行“追踪面部”。')
            person = self.neutral_face_person()
            project, frame = self.project, self.motion_view.index
            if self.people_state:
                if self.scene_data is None:
                    raise ValueError('请等待人物场景加载完成。')
                current = self.scene_data.take_at(person['id'], self.motion_view.scene_time, self.project)
                if current is None:
                    raise ValueError('此人物在当前时间轴位置没有片段。')
                take, frame = current
                project = take.project
            slot, sample, source = archive.resolve(project, frame, person=person['id'])
            if sample < 0 or sample != source:
                raise ValueError('请选择该人物面部被成功追踪的帧，而不是保持的表情。')
            self.stop_playback()
            set_neutral(archive, person['id'], int(source))
            self._stream_frame = None
            self.update_face_overlay(refresh=True)
            self.status.setText(person.get('name', 'Person') + ' 的中性表情已设为捕捉帧 ' + str(source + 1) + '.')
        except (OSError, ValueError, KeyError, IndexError) as error:
            self.status.setText('无法设置中性表情：' + str(error))

    def reset_current_neutral_face(self):
        if self.busy or self.contact_saving:
            return
        try:
            from .face_neutral import reset_neutral
            root = self.face_project()
            if root is None:
                return
            person = self.neutral_face_person()
            reset_neutral(root, person['id'])
            self._stream_frame = None
            self.update_face_overlay(refresh=True)
            self.status.setText(person.get('name', 'Person') + ' 的中性表情已重置。')
        except (OSError, ValueError, KeyError) as error:
            self.status.setText('无法重置中性表情：' + str(error))

    def update_face_overlay(self, refresh=False):
        enabled = self.track_face.isChecked()
        archive = None
        try:
            # Also let active streaming reuse this preparation when overlay is off.
            root = self.face_project()
            archive = self.face_playback_archive(root)
        except (OSError, ValueError, KeyError):
            root = None
        self.update_neutral_face_controls(archive)
        visible_archive = archive if enabled else None
        key = (root, id(visible_archive)) if enabled and root is not None else None
        if refresh or key != getattr(self, '_face_overlay_key', None):
            self._face_overlay_key = key
            self.motion_view.face_archive = visible_archive
            self.motion_view.face_surfaces.clear()
            self.motion_view.face_manifests.clear()
            self.motion_view.update()

    def restore_track_face(self, enabled):
        with QSignalBlocker(self.track_face):
            self.track_face.setChecked(enabled is True)
        self.restore_face_options(self.saved_face_options())
        self.update_face_overlay()

    def saved_face_options(self):
        # The options of the saved capture; a project without one starts from the defaults.
        root = self.face_project()
        try:
            state = manifest(root) if root is not None else {}
        except (OSError, ValueError):
            state = {}
        if root is not None and ('face_options' in state or (root/FILE).is_file()):
            return saved_options(root, state)
        defaults = self.default_groups()
        return defaults and defaults['face_options']

    def track_face_toggled(self, enabled):
        self.update_face_overlay(refresh=True)
        if enabled and not self.busy and not self.contact_saving:
            try:
                job=self.face_job()
                if job is not None:
                    self.start_jobs([job])
            except (OSError,ValueError) as error:
                self.status.setText('面部追踪不可用：'+str(error))

    def queue_face_after_reconstruction(self):
        if self.model_choice.currentData()=='vidihand2':
            return
        if (self.jobs or self.failed or self.cancelled or not self.track_face.isChecked()
                or not self._batch_has_motion or self.current_stage not in
                ('export','flow_export','gemx_reconstruct','mamma_publish','prompthmr_publish')):
            return
        try:
            job=self.face_job()
            if job is not None:
                self.jobs.append(job)
        except (OSError,ValueError) as error:
            self.log.append('面部追踪不可用：'+str(error))

"""Saved-take labels and readiness shared by the People and Export controls."""
from dataclasses import dataclass
import json
from pathlib import Path

from .motion_tools import RESULTS, base_result, result_sources, result_is_current
from .person_names import export_stem


@dataclass(frozen=True)
class TakeChoice:
    person_id: int
    person_name: str
    number: int
    total: int
    first: int
    end: int
    project: Path
    source: Path | None
    issue: 'TakeIssue | None'

    @property
    def status(self):
        return '就绪' if self.issue is None else self.issue.status

    @property
    def frames(self):
        return f"第 {self.first + 1}–{self.end} 帧"

    @property
    def stem(self):
        name = export_stem(self.person_name)
        return f'{name}_take_{self.number:02d}' if self.total > 1 else name

    @property
    def label(self):
        return f"{self.person_name}，片段 {self.number}（{self.frames.lower()}）"


@dataclass(frozen=True)
class TakeIssue:
    status: str
    reason: str
    action: str

    def report(self, label):
        return f"{label}\n原因：{self.reason}\n解决方法：{self.action}"


def correction_reason(project, kind):
    from .correction_settings import correction_options, effective_options
    from .foot_contacts import contact_revision
    from .result_artifacts import pending_path
    from .scene_floor import receipt_matches

    if pending_path(project, kind, 'correct').is_file():
        return '之前的动作校正运行未完成。'
    path=project/f'{kind}_correction.json'
    if not path.is_file():
        return '此片段没有所选动作的已保存校正。'
    try:
        state=json.loads((project/'project.json').read_text(encoding='utf-8'))
        report=json.loads(path.read_text(encoding='utf-8'))
        model = state.get('pipeline', {}).get('model', 'gvhmr')
        if correction_options(report.get('options',{}), model=model, result=kind)!=effective_options(project,state,kind):
            return '已保存的动作是用不同的校正或地面设置校正的。'
        if not receipt_matches(project,state,report.get('shared_floor')):
            return '已保存的校正使用了较旧的共享场景地面或相机位置。'
        if report.get('contact_revision')!=contact_revision(project,base_result(kind)):
            return '上次校正后接触锁定时间已更改。'
        if not (project/RESULTS[kind][0]).is_file():
            return '校正后的动作文件缺失。'
        if 'fps' in report and report['fps']!=state.get('fps',30):
            return '上次校正后帧率已更改。'
    except (OSError,ValueError,KeyError,TypeError):
        return '无法读取或验证已保存的校正数据。'
    return '保存的校正与该片段的动作或身体模型不再匹配。'


def diagnose_take(project, kind, pending_contacts=False):
    from .gemx_result import is_project
    from .result_artifacts import artifacts_current, pending_path

    if pending_contacts:
        return TakeIssue('有待保存的接触编辑', '有接触锁定编辑尚未保存完成。',
                         '完成接触编辑的保存后，点击“应用校正”。')
    if is_project(project):
        if result_is_current(project,'initial'):
            return TakeIssue('应用校正', '已保存的 SOMA 校正缺失或与该片段不再匹配。',
                             '选择该片段并点击“应用校正”。')
        return TakeIssue('重建 3D', '已保存的 SOMA 动作缺失、不完整或已过期。',
                         '选择该片段并点击“重建 3D”。')

    if any((project/name).is_file() for name in ('flowhmr_pending.json','exmr_pending.json')):
        return TakeIssue('重建 3D', '之前的 3D 重建未完成。',
                         '选择该片段并点击“重建 3D”。')
    if not (project/RESULTS['initial'][0]).is_file():
        return TakeIssue('重建 3D', '此片段没有已保存的 3D 身体动作。',
                         '选择该片段并点击“重建 3D”。')
    bases=result_sources(base_result(kind))
    if any(not (project/RESULTS[base][0]).is_file() for base in bases):
        return TakeIssue('重建 3D', '该片段有身体动作，但缺少所选的优化结果。',
                         '请选择可用的动作结果，或使用预期的优化选项运行“重建 3D”。')
    if (project/'flow_prediction.pt').is_file():
        from .flow_placement import needs_update
        if needs_update(project):
            reason=('之前的 FlowHMR 位置更新未完成。' if (project/'flow_world_pending.json').is_file()
                    else '已保存的 FlowHMR 位置与其相机或动作输入不再匹配。')
            return TakeIssue('准备预览', reason,
                             '点击“准备预览”。如果程序报告预测无效，请运行“重建 3D”。')
    if kind.startswith('corrected_') and not result_is_current(project,kind):
        if all(result_is_current(project,base) for base in bases):
            return TakeIssue('应用校正', correction_reason(project,kind),
                             '选择该片段并点击“应用校正”。')
    if pending_path(project,kind,'export').is_file() or (project/f'{kind}_mixamo_pending.json').is_file():
        reason='之前的预览或导出骨架准备未完成。'
    elif not result_is_current(project,base_result(kind)):
        return TakeIssue('重建 3D', '所选源动作与其输入或模型不再匹配。',
                         '请重建该片段，或选择其他可用的动作结果。')
    elif not artifacts_current(project,kind):
        reason='预览文件缺失或与所选动作不再匹配。'
    elif not (project/f'{kind}_mixamo.json').is_file():
        reason='尚未为所选动作准备导出骨架。'
    else:
        reason='已保存的导出骨架与所选动作或预览不再匹配。'
    return TakeIssue('准备预览', reason, '选择该片段并点击“准备预览”。')

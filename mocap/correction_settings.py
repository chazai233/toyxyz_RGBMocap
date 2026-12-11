"""Lightweight correction settings shared by GUI, cache and CPU worker."""

PRESETS = {
    'weak': dict(confidence=.75, release=.75, minimum=.06, ramp=.16,
                 anchor_drift=.12, strength=.6, gap=0.),
    # Keep legacy contact thresholds, timing and strength. Solver defect fixes
    # are shared by all presets and may change the corrected pose.
    'normal': dict(confidence=.65, release=.65, minimum=.06, ramp=.1,
                   anchor_drift=.12, strength=1., gap=0.),
    'strong': dict(confidence=.65, release=.5, minimum=.06, ramp=.06,
                   anchor_drift=.20, strength=1., gap=.08),
}

DESCRIPTIONS = {
    'weak': '较温和的锁定；保留更多原始脚部动作。接触位置校正为 60%，接触外的过渡平滑。',
    'normal': '均衡的脚部锁定。稳定接触时完全锁定位置，过渡自适应，自动位移交接平滑。保留推断出的脚部旋转。',
    'strong': '更牢固的锁定：保留置信度较低的接触，并桥接短暂的着地中断。稳定接触完全锁定位置；自动位移交接保持平滑。请避免有意的脚部滑动；保留推断出的脚部旋转。',
}

MODES = {'flat': '平坦地面', 'multi_level': '多层级'}
MODE_HELP = ('“平坦地面”使用单一校正地面。“多层级”保留源高度，并将每次站立锁定在其自身的 3D 位置。适用于楼梯、斜坡和攀爬。它会保留推断出的末端旋转，不会重建地形。头顶上方的手部接触需要手动设置时间。')


def supports_finger_smoothing(model, result):
    from .motion_tools import has_handflow

    return result.startswith('corrected_') and (
        model in ('exmr', 'mamma') or (model == 'gvhmr' and has_handflow(result))
    )


def correction_options(options=None, *, model=None, result='corrected_initial'):
    import math
    options = options or {}
    mode=options.get('mode','flat')
    if mode not in MODES:raise ValueError('未知的动作校正模式：'+str(mode))
    preset = options.get('preset', 'normal')
    if preset not in PRESETS:
        raise ValueError('未知的动作校正预设：' + str(preset))
    auto = bool(options.get('auto_floor', True))
    floor = 0. if auto else float(options.get('floor', 0.))
    if not math.isfinite(floor):
        raise ValueError('校正地面必须为有限值')
    pelvis = float(options.get('pelvis_offset', 0.))
    if not math.isfinite(pelvis) or abs(pelvis) > .25:
        raise ValueError('骨盆高度偏移必须在 -0.25 到 +0.25 米之间')
    return {'auto_floor': auto, 'floor': floor, 'preset': preset, 'pelvis_offset': pelvis, 'mode':mode, 'foot_lock':bool(options.get('foot_lock',True)), 'hand_lock':bool(options.get('hand_lock',False)),
            'body_contact':bool(options.get('body_contact',False)),'hand_floor_guard':bool(options.get('hand_floor_guard',False)),
            'knee_pin':bool(options.get('knee_pin',False)),
            'stay_in_place':bool(options.get('stay_in_place',False)),
            'finger_smoothing':bool(options.get('finger_smoothing',False)) and
            (model is None or supports_finger_smoothing(model, result))}


def effective_options(project,state,result=None):
    """Per-actor locking preset, but a people group's floor is authoritative."""
    model = state.get('pipeline', {}).get('model', 'gvhmr') if result is not None else None
    options=correction_options(state.get('correction',{}), model=model, result=result)
    from .scene_floor import scene_root,read_config
    root=scene_root(project,state)
    shared=read_config(root) if root is not None else None
    return {**options,**shared,'mode':shared.get('mode','flat')} if shared is not None else options

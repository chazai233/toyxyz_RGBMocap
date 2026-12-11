"""Lightweight GEM-X settings; safe to import in the editor process."""

DEFAULTS = {'smoothing': 'off'}
SMOOTHING = {'off': '关', 'weak': '弱', 'normal': '普通', 'strong': '强'}
SMOOTHING_HELP = ('减少 GEM-X 身体动作的帧间抖动，主要是腿部和脚部的抖动。腿部、骨盆和水平根位移会紧跟慢速动作、轻跟快速动作；手臂和脊柱使用轻度滤波。根高度保持不变。“关”保留未平滑的结果。下次运行“重建 3D”时生效。')


def options(value=None):
    if value is None:
        return dict(DEFAULTS)
    if not isinstance(value, dict):
        raise ValueError('无效的 GEM-X 设置')
    smoothing = value.get('smoothing', DEFAULTS['smoothing'])
    if not isinstance(smoothing, str) or smoothing not in SMOOTHING:
        raise ValueError('无效的 GEM-X 设置')
    return {'smoothing': smoothing}

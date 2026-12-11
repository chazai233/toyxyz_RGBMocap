"""Read the attributed, bundled UE5 Third Person reference rigs."""
import json

from .paths import ROOT

BUNDLE = ROOT / 'third_party' / 'ue5_mannequin'
TARGETS = ('manny', 'quinn')


def load_profiles():
    from .ue5_retarget import target_rig
    path = BUNDLE / 'reference.json'
    try:
        if path.stat().st_size > 512 * 1024:
            raise ValueError('The mannequin reference is too large.')
        data = json.loads(path.read_text(encoding='utf-8'))
        if data.get('version') != 1 or set(data['profiles']) != set(TARGETS):
            raise ValueError('Invalid mannequin reference.')
        return {target: target_rig(data['profiles'][target]) for target in TARGETS}
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        raise ValueError('内置的 UE5 人体模型参考缺失或无效。请修复 RGB MoCap 安装。') from error


def skin_for(target):
    if target not in TARGETS:
        raise ValueError('请选择 Manny 或 Quinn 作为 FBX 目标。')
    path = BUNDLE / (target + '.npz')
    if not path.is_file():
        raise ValueError('缺少所选的人体模型网格。请修复 RGB MoCap 安装。')
    return path

"""Local execution preference and the config/local.json it shares, independent of motion/project identities."""
import json
import os
from pathlib import Path

ENV = 'RGB_MOCAP_RESOURCE_SAFETY'
MAX_BYTES = 64 * 1024
HELP = ('当内存余量过低时停止，并限制显存分配。禁用则绕过这些限制；实际内存不足可能导致处理失败或系统变慢。自动批处理、低内存和 OOM 恢复仍然启用。')


def enabled():
    # Only an explicit opt-out disables protection, including isolated workers.
    return os.environ.get(ENV) != '0'


def path(root=None):
    if root is None:
        from .paths import HOME
        root = HOME
    return Path(root) / 'config/local.json'


def read_settings(target):
    if not target.exists():return {}
    if target.stat().st_size > MAX_BYTES:raise ValueError('本地设置超出大小限制。')
    value = json.loads(target.read_text(encoding='utf-8'))
    if not isinstance(value, dict):raise ValueError('无效的本地设置。')
    return value


def load(root=None):
    try:
        value = read_settings(path(root)).get('resource_safety', True)
        return value if isinstance(value, bool) else True
    except (OSError, ValueError):return True


def update(values, root=None):
    # Shared by every local preference; an unreadable file is kept, not replaced.
    from .storage import atomic_json
    target = path(root);settings = read_settings(target)
    for key, value in values.items():
        if value is None:settings.pop(key, None)  # None removes a preference
        else:settings[key] = value
    if len(json.dumps(settings, ensure_ascii=False, indent=2).encode('utf-8')) > MAX_BYTES:
        raise ValueError('本地设置超出大小限制。')
    atomic_json(target, settings)


def save(value, root=None):
    if not isinstance(value, bool):raise ValueError('无效的资源安全选项。')
    update({'resource_safety': value}, root)


def message(value):
    return ('资源安全：开。已启用内存余量停止和显存分配上限。' if value else
            '资源安全：关。已禁用内存余量停止和显存分配上限。自动批处理、低内存和实际 OOM 恢复仍然启用。')

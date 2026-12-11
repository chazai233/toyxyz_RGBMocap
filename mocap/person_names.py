"""Display names and portable export filenames; stable tracking IDs never change."""
import re
import unicodedata
from pathlib import Path


def validate_name(value):
    if not isinstance(value,str):raise ValueError('请输入人物名称。')
    value=value.strip()
    if not value:raise ValueError('名称不能为空。')
    if any(unicodedata.category(c)=='Cc' for c in value):
        raise ValueError('名称不能包含控制字符。')
    if len(value.encode('utf-8'))>60:
        raise ValueError('名称过长（最多 60 个 UTF-8 字节）。')
    return value


def export_stem(name):
    name=validate_name(name)
    stem=re.sub(r'[<>:"/\\|?*]', '_', name).strip(' .') or 'Person'
    if stem.split('.')[0].upper() in {'CON','PRN','AUX','NUL',*(f'{p}{n}' for p in ('COM','LPT') for n in range(1,10))}:
        stem='_'+stem
    return stem


def export_path(folder,stem,used,suffix='.fbx'):
    """Reserve names across both this batch and existing files on Windows."""
    if suffix not in {'.fbx', '.bvh', '.blend'}:
        raise ValueError('不支持的源导出格式')
    candidate=Path(folder)/(stem+suffix);number=2
    while candidate.name.casefold() in used or candidate.exists():
        candidate=Path(folder)/(stem+f'_{number}'+suffix);number+=1
    used.add(candidate.name.casefold())
    return candidate

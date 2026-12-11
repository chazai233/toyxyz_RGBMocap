"""Dedicated character I/O runtime; never changes an AI environment."""
import os,shutil
from pathlib import Path
from mocap.paths import ROOT

def blender():
    candidates=[Path(os.environ.get('RGBMOCAP_BLENDER',''))/'blender.exe',ROOT/'runtime_character/blender.exe']
    explicit=os.environ.get('RGBMOCAP_BLENDER')
    if explicit:candidates.insert(0,Path(explicit))
    found=shutil.which('blender')
    if found:candidates.append(Path(found))
    # Development discovery only; packaged applications use the managed runtime.
    if not getattr(__import__('sys'),'frozen',False):
        # 4.5 LTS first (the pinned runtime), then Blender 5.x installs.
        for pattern in ('blender-4.5*','blender-5.*'):
            candidates+=sorted(Path('C:/BlenderLauncher/Blender/stable').glob(pattern+'/blender.exe'))
        for pattern in ('Blender 4.5','Blender 5.*'):
            candidates+=sorted(Path('C:/Program Files/Blender Foundation').glob(pattern+'/blender.exe'))
    for p in candidates:
        if p.is_file():return p.resolve()
    raise RuntimeError('缺少角色运行时。请安装包含角色功能的应用程序包，或将 RGBMOCAP_BLENDER 设置为 Blender 4.5 LTS 或 Blender 5.x（已适配 5.3）的 blender.exe。')

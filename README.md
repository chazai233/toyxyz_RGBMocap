# RGB MoCap

![RGB MoCap 工作区：视频追踪与 3D 动作预览](docs/images/rgbmocap-workspace.png)

一款把视频转换为可编辑人体动画的 Windows 原生应用。AI 处理全部在本地运行，
可在应用内审阅并导出动作。

[用户指南](docs/USER_GUIDE.md) · [模型指南](docs/models/README.md) · [命令行指南](docs/CLI.md)

> 本仓库为简体中文汉化版：软件界面与本 README 已翻译为中文，其余文档仍为英文原文。

[物体追踪与物体 FBX 导出](docs/USER_GUIDE.md#object-tracking)
为实验性功能。追踪精度有限、结果可能不稳定，这些功能可能在未来版本中移除。
视频中显得较小或移动较快的物体很难被追踪。

## 示例视频

### 动作捕捉

https://github.com/user-attachments/assets/b948dd8c-43b9-493a-9d7f-2fae0317695e

[下载原始示例](docs/samples/motion-capture.mp4)

### ViDiHand2 第一人称动作捕捉

https://github.com/user-attachments/assets/df3928a9-fed5-4a81-9100-e1e31747a1a5

[下载原始示例](docs/samples/vidihand2-first-person.mp4)

### 角色重定向

https://github.com/user-attachments/assets/1759f1bf-a0d0-409f-84d8-dde9409cfe6f

[下载原始示例](docs/samples/character-retargeting.mp4)

### 多机位动作捕捉

https://github.com/user-attachments/assets/4c0b290b-4a65-4287-8d22-c63c96b3d080

[下载原始示例](docs/samples/multi-cam-mocap.mp4)

### 实时串流到 Blender

https://github.com/user-attachments/assets/cc0e79bb-ecce-4752-ae14-3b6cea30c810

[下载原始示例](docs/samples/streaming-to-blender.mp4)

### Unreal Engine MetaHuman 实时串流

https://github.com/user-attachments/assets/3353f5ca-6393-40af-822f-210a77f51003

## 安装与运行

以下步骤适用于 Windows。实验性的 x86-64 Linux AppImage 及源码安装，请参阅
[Linux 支持分支指南](https://github.com/toyxyz/toyxyz_RGBMocap/blob/linux_support/docs/LINUX.md)。
AppImage 已在 WSL 2 上测试。实验性的 Apple Silicon 配置及其支持的工作流程，请参阅
[macOS 支持分支指南](https://github.com/toyxyz/toyxyz_RGBMocap/blob/macos_support/docs/MACOS.md)。

> [!IMPORTANT]
> 在 Windows 11 上，处于 **开启** 模式的智能应用控制（Smart App Control）可能会拦截
> RGB MoCap 使用的未签名私有 Python 运行时，导致安装或启动失败。
> 请参阅 [智能应用控制故障排除](docs/USER_GUIDE.md#smart-app-control-on-windows-11)。

1. 安装 [Git for Windows](https://git-scm.com/download/win)。安装时选择让 Git 可供
   命令提示符和第三方程序使用的选项。打开一个新的 **命令提示符**，确认
   `git --version` 可以运行。将仓库克隆到路径较短且可写的文件夹，例如 `C:\RGBMoCap`。

   ```cmd
   git clone https://github.com/toyxyz/toyxyz_RGBMocap.git C:\RGBMoCap
   cd /d C:\RGBMoCap
   ```

2. 准备 ExMR、FlowHMR、GVHMR 及其支持的附加组件、Blender、FFmpeg 和原生动作校正
   所需的运行时。AI 权重和需注册获取的人体模型文件需在模型管理器中单独下载：

   ```cmd
   install.cmd
   ```

3. 启动应用：

   ```cmd
   RGBMoCap.exe
   ```

   安装过程会生成 `RGBMoCap.exe`，这是一个带应用图标、不弹出控制台窗口的启动器，可固定到
   任务栏。`RGBMoCap.cmd` 会以带控制台的方式启动同一个应用；应用运行期间请保持该控制台
   打开。AI 模型文件需在 **模型管理器** 中单独准备，其中部分需要注册账号并手动下载。

如果安装失败并出现 `WinError 3` 或 `WinError 206`，且错误信息中包含很长的路径，请参阅
[Windows 路径长度故障排除](docs/USER_GUIDE.md#windows-path-length-during-installation)。

更新时，请关闭应用，然后在同一文件夹中运行 `update.cmd`。磁盘空间、前置条件与恢复方法请参阅
[安装指南](docs/USER_GUIDE.md#install)。如果你曾在 RGB MoCap 中使用 PEAR，请参阅
[实时追踪与现有安装](docs/USER_GUIDE.md#real-time-tracking)。

更新时会复用最近验证过且未改变的运行时。如果基础安装成功后 MAMMA 相机对齐支持的准备失败，
基础应用仍可正常使用。重新运行 `install.cmd` 即可重试未完成的部分。请参阅
[验证与修复](docs/USER_GUIDE.md#installation-verification-and-repair)。

### 可选模型运行时

`install.cmd` 会准备 ExMR、FlowHMR、GVHMR 以及 MAMMA 的相机对齐支持。
以下组件仅在需要时安装，并且须在基础安装之后进行：

| 模型 | 单独的安装命令 | 安装与使用 |
| --- | --- | --- |
| MAMMA | `Setup_MAMMA.cmd` | [MAMMA 指南](docs/MAMMA.md) |
| PromptHMR | `Setup_PromptHMR.cmd` | [PromptHMR 指南](docs/models/PROMPTHMR.md) |
| PromptHMR 的 FastCam（可选） | `Setup_FastCam.cmd` 或 PromptHMR 安装中的对应选项 | [FastCam 安装与示例](docs/models/PROMPTHMR.md#optional-fastcam-world-correction) |
| GEM-X | `Setup_GEMX.cmd` | [GEM-X 指南](docs/models/GEMX.md) |
| MoSE3 物体追踪（实验性） | `Setup_MoSE3.cmd`（仅源码，复用 ExMR） | [物体追踪安装](docs/USER_GUIDE.md#object-tracking) |
| ViDiHand2（实验性） | `Setup_ViDiHand2.cmd`（需要 Git，复用 FlowHMR） | [ViDiHand2 安装与故障排除](docs/FIRST_PERSON_ARMS.md#local-runtime-setup) |

MAMMA 和 PromptHMR 在本地编译原生模块时需要 **Visual Studio 2022 C++ 生成工具**、Windows SDK 和
**CUDA Toolkit 12.8**。安装前请关闭应用并阅读模型提供方的条款，之后重新打开应用，在
**模型管理器** 中准备所选模型的文件。这些可选运行时彼此独立；
`install.cmd` 和 `update.cmd` 不会安装它们。

GEM-X 使用现有的 ExMR Python 基础环境，并带有自己固定版本的推理依赖包。
请在 `install.cmd` 之后运行它单独的安装命令，然后在 **模型管理器** 中准备其公开文件。
它不需要 C++ 生成工具或 CUDA Toolkit。

如需在 Windows 上使用可选的文本提示与点击引导 **查找人物** 追踪，请在基础安装后运行
`Setup_SAM31.cmd`。然后在 **查找人物** 旁选择 **SAM 3.1**，并在 **模型管理器** 中对其
1.75 GB 检查点所在行使用 **自动下载**。SAM 3.1 比 **默认** 追踪占用更多显存。
**资源模式 > 自动** 可在显存紧张时把追踪状态和遮罩转移到系统内存，并在 CUDA 显存不足后
自动重试一次。请参阅 [SAM 3.1 追踪器指南](docs/models/SAM31.md#vram-use)。

**追踪面部** 为已保存的视频增加基于 CPU 的面部追踪。3D 视口会在 SMPL-X、SMPL-H 和 SOMA
表面上显示面部关键点。**灵敏检测**、**由嘴唇推断下颌** 和 **稳定眨眼** 可帮助处理较难的
面部素材。**设为中性** 会以当前帧校准所选人物。**导出面部** 可将 ARKit 风格系数保存为 TXT
或 Unreal Live Link Face CSV。导出带网格的兼容角色时，选择 **角色形态键 (FBX)** 可将捕捉到
的表情烘焙进 FBX。请参阅 [面部捕捉](docs/USER_GUIDE.md#face-capture)、
[角色重定向](docs/USER_GUIDE.md#character-retargeting) 和
[面部串流](docs/UNREAL_LIVE_LINK.md#optional-metahuman-face-streaming)。

### 使用 AI 编程助手安装

克隆完成后，可在 Codex 等本地编程助手中打开本仓库文件夹。
[助手指南](docs/AGENT_GUIDE.md) 涵盖安装、模型、捕捉、重定向、项目与资源。例如，可以这样提问：

```text
请帮我在这台 Windows 电脑上安装并运行 RGB MoCap。
先阅读 AGENTS.md 和 docs/AGENT_GUIDE.md。检查 GPU 和可用磁盘空间，
运行 install.cmd，并启动 RGBMoCap.cmd。帮我准备 ExMR 模型文件。
保留现有的模型、项目和设置，并保持固定版本的运行时不变。
需要我登录、接受提供方条款或手动下载文件时请告诉我。
```

如需多机位捕捉，再补充：

```text
同时启用 MAMMA。按照 docs/MAMMA_AGENT_SETUP.md 检查 C++/CUDA 工具，
在完成必要的许可审阅后运行 Setup_MAMMA.cmd，并验证原生 CUDA 模块。
帮我准备它的模型，但不要改动其他模型的运行时。
```

如需改用 PromptHMR，则补充：

```text
同时启用 PromptHMR。按照 docs/models/PROMPTHMR.md 和 docs/AGENT_GUIDE.md 操作。
检查 C++/CUDA 工具，在完成必要的许可审阅后运行 Setup_PromptHMR.cmd，
验证其 CUDA 检查，并帮我准备模型管理器中所需的确切文件。
保持其他运行时和现有项目不变。
```

MAMMA 的 [助手安装指南](docs/MAMMA_AGENT_SETUP.md) 和
[PromptHMR 指南](docs/models/PROMPTHMR.md) 包含编译检查与恢复方法。
模型提供方的登录与许可接受需由你本人完成；
请勿在助手对话中填写密码或账号令牌。

脚本化的重建、导出与串流，请参阅 [命令行指南](docs/CLI.md)。

## 功能

- 通过 [动作帧率](docs/USER_GUIDE.md#motion-fps) 选择默认使用 30 fps，或在 ExMR、FlowHMR 和 PromptHMR 中保留源视频的时间轴。
- 对低于 30 fps 的视频，可在离线重建前选用 RIFE 插帧；默认使用标准转换器。[RIFE 安装与使用](docs/USER_GUIDE.md#rife-frame-interpolation)

- 在一个窗口中统一管理各工作流程的模型文件。可查看每个文件被哪些工作流程共用、筛选出专用模型，并在审阅受影响的工作流程后删除已安装文件。[模型管理器指南](docs/USER_GUIDE.md#prepare-models)
- 重建一人或多人，并预览人体网格与动画骨骼。
- 编辑脚、手和身体的接触时机，包括对整条轨道应用或清除。时间轴会显示已启用的校正轨道。“原地不动”和“手部地面保护”均可只作用于选定的帧。请参阅 [动作校正](docs/USER_GUIDE.md#motion-correction)。
- 使用 [手指平滑](docs/USER_GUIDE.md#finger-smoothing)，借助 HandFlow 减少校正后的 ExMR、MAMMA 和 GVHMR 结果中的手指抖动。
- 将动作重定向到 Mixamo FBX、VRM 和 PMX 人形角色。PMX VMD 支持 [实验性的脚部 IK 与センター（Center）根运动](docs/USER_GUIDE.md#character-retargeting)。
- 将源动画导出为 FBX 或 BVH（通用/Blender 或 3ds Max Biped），支持 FBX A/T 参考姿势、可选的前置参考帧、按人物放置原点以及对称静止姿势；可将角色导出为带或不带网格的 FBX，
  也可将 PMX 角色动作导出为供 MMD 使用的 VMD。
- 导出包含源动画、视频和已保存相机的可移植 Blender 项目；MAMMA 还可包含动画人体网格和所有相机。
- 为 UE5 自带的 Manny 或 Quinn 骨架导出动画。若 Unreal 项目中没有人体模型资产，可一并导出附带的蒙皮网格。[UE5 人体模型 FBX 指南](docs/USER_GUIDE.md#ue5-mannequin-fbx)
- 可导出当前片段、所勾选人物的全部片段，或单独的片段。导出对话框会说明每个不可用片段需要如何处理。[导出指南](docs/USER_GUIDE.md#fbx-and-blender)
- 在播放或拖动时间轴时把所选人物的骨骼实时串流到 Blender，然后将完整录制的动作烘焙为 Blender 动作（Action）。[下载 Blender 插件 ZIP](blender_addon/rgbmocap_bone_stream.zip?raw=1) · [安装与操作](docs/USER_GUIDE.md#stream-bones-to-blender)
- 通过 Unreal Live Link 将动作串流到 UE5 Manny、Quinn 或 MetaHuman。RGB MoCap Connect 可将暂停的片段直接烘焙为 Unreal 动画序列，并为启用面部的 MetaHuman 保存同步的表情序列。[预编译 Windows 包](docs/UNREAL_LIVE_LINK.md#prebuilt-downloads) · [烘焙与 Sequencer 设置](docs/UNREAL_LIVE_LINK.md#bake-a-connected-take)
- 预览并校正 GEM-X 原生的 SOMA 动作，重定向到人形角色，并将 Native77 骨架导出为 FBX 或 BVH。Blender 包中包含求值后的表面和输入视频。
- 通过 **文件 > 导出预览...** 将并排的输入视频与当前 3D 视口保存为 MP4（离线模型）。
- **像素化 / 隐藏视频** 可遮挡屏幕上的预览和源视频缩略图。追踪、重建和 **导出预览** 仍使用未遮挡的视频。[预览控制](docs/USER_GUIDE.md#people-preview-and-navigation)
- 在相机预览中检查源视频与骨骼的对齐情况，在 3D 中显示已保存的相机，并可为 FlowHMR/ExMR 选用背景旋转细化。
- 使用 ViDiHand2 从第一人称视频中捕捉双手和由相机驱动的头部运动。预览 MANO 手部，可选用 IK 拟合手臂，并将第一人称骨架导出为 FBX。[ViDiHand2 指南](docs/FIRST_PERSON_ARMS.md)
- 项目会为每个 AI 模型分别保存结果。
- 通过按查询分批的注意力计算和可选的稀疏手部采样降低 FlowHMR 内存占用；可选的 HaMeR 用于细化手指。请参阅 [控制项与取舍](docs/models/FLOWHMR.md#controls) 以及 [实测时间/内存对比](docs/PERFORMANCE.md#flowhmr-query-batches-and-four-frame-hands-2026-11-03)。
- FlowHMR 和 MAMMA 自动标定中默认开启的 **VGGT-Ω OPT** 可降低相机估计的显存占用，在低内存模式下同样有效。[实测相机显存](docs/PERFORMANCE.md#vggt-camera-memory-with-opt)
- 如需对摄像头或视频进行实时追踪，请使用 [RGB MoCap Live](https://github.com/toyxyz/rgbmocap_live)。

## 工作流程

1. 选择一个 AI 模型并在 **模型管理器** 中准备好它的文件，然后使用
   **文件 > 打开视频...**、点击空白的 **视频片段** 面板，或将视频拖入工作区。
   **文件 > 打开最近的项目** 会列出可用的已保存项目。
   使用 MAMMA 时，请先选择该模型，再打开同步拍摄的多机位视频。点击缩略图可切换预览，
   时间轴上的一次裁剪会作用于所有视角。
   在播放头处按 `[` 或 `]` 可设置裁剪起点或（包含该帧的）终点，
   `Alt+[` 和 `Alt+]` 可分别重置两端。[时间轴裁剪](docs/USER_GUIDE.md#trim-the-clip-from-the-timeline)
2. 使用 ExMR、FlowHMR 或 GVHMR 时，可选用 **查找人物** 来选择人物。
   可选择 **默认**，或使用 [SAM 3.1](docs/models/SAM31.md#track-people) 进行
   文本提示和点击选择。
   PromptHMR 会在重建过程中一并追踪所有人物。
   MAMMA 会在重建过程中检测人物；保持 **VGGT-Omega + GeoCalib（自动）** 并
   输入大致的 **参考身高 (m)**，或导入相机标定数据。
   点击 **重建 3D**。
3. 检查动作。对于支持动作校正的模型，可按需编辑接触点，
   然后点击 **应用校正**。
4. 使用 **文件 > 导出...** 选择源模型支持的格式，或者
   导入角色、重定向动作后再导出。

在 Blender 5.0 或更高版本中，可使用 [Toyxyz Blender Retargeter](https://github.com/toyxyz/toyxyz-blender-retargeter)
插件把导出的 RGB MoCap 动画转移到其他人形骨架上。

## 支持的 AI 模型

在我们的主观测试中，**PromptHMR** 能改善 **单个视频** 中多人之间的相对位置和互动，
但整体动作质量低于 **ExMR**。它不支持手指追踪。

| 模型 / 原始项目 | 人体表示 | 手指 | 安装与使用 |
| --- | --- | --- | --- |
| [ExMR](https://github.com/twehrbein/ExMR) | SMPL-X | 包含 | [ExMR 指南](docs/models/EXMR.md) |
| [FlowHMR](https://github.com/flowhmr/flowhmr) | SMPL-H | 包含 | [FlowHMR 指南](docs/models/FLOWHMR.md) |
| [GVHMR](https://github.com/zju3dv/GVHMR) | SMPL-X | 可选 HandFlow 附加组件 | [GVHMR 指南](docs/models/GVHMR.md) |
| [MAMMA](https://mamma.is.tue.mpg.de/) · 多视角动作捕捉 | SMPL-X | 包含 | [MAMMA 指南](docs/MAMMA.md) |
| [PromptHMR](https://github.com/yufu-wang/PromptHMR) | SMPL-X | 不生成 | [PromptHMR 指南](docs/models/PROMPTHMR.md) |
| [GEM-X](https://github.com/NVlabs/GEM-X) · 处理速度快，在我们的测试中动作质量相对较低 | SOMA Native77 | 包含 | [GEM-X 指南](docs/models/GEMX.md) |
| [ViDiHand2](https://github.com/NTUYWANG103/ViDiHand) · 第一人称捕捉 | 双手与相机驱动的头部，可选手臂 | 包含 | [ViDiHand2 指南](docs/FIRST_PERSON_ARMS.md) |

需要 64 位 Windows、兼容的 NVIDIA GPU/驱动以及 OpenGL 4.3。
模型文件需单独获取；部分需要注册并接受许可。

**已安装的模型与运行时：** 在 GEM-X 的 CUDA 文件可共享的情况下，六个全身工作流程
（含支持的附加组件、Blender 和 FFmpeg）约占 **77.8 GB（72.5 GiB）**。该数字基于实测清单，
不含项目、缓存或保留的下载文件；共享文件只计算一次。
ViDiHand2 复用已安装的 FlowHMR 运行时，其源码和检查点不在此清单内。

| 配置 | 运行时 | 模型 | 合计 |
| --- | ---: | ---: | ---: |
| ExMR + FlowHMR + GVHMR 及支持的附加组件 | 12.35 GiB | 28.89 GiB | 41.23 GiB |
| MAMMA 额外文件 | 6.11 GiB | 3.53 GiB | 9.65 GiB |
| PromptHMR 额外文件（固定相机） | 6.22 GiB | 6.13 GiB | 12.34 GiB |
| GEM-X 额外文件（共享 CUDA） | 2.13 GiB | 7.11 GiB | 9.24 GiB |
| **六个全身工作流程** | **26.81 GiB** | **45.66 GiB** | **72.46 GiB** |

如果 GEM-X 无法共享已验证的 CUDA DLL，需额外增加约 **2.95 GiB**。

可选的 PromptHMR 移动相机支持在上述总量之外，还需约 **18.6 MiB** 的原生模块和
**1.55 GiB** 的权重；详见其模型指南。

**MAMMA、PromptHMR 和 GEM-X 需要单独安装运行时。** 如
[上文](#可选模型运行时) 所述，在 `install.cmd` 之后运行 `Setup_MAMMA.cmd`、
`Setup_PromptHMR.cmd` 或 `Setup_GEMX.cmd`。`install.cmd` 和 `update.cmd` 不会安装它们；
权重需在模型管理器中单独获取。

应用源码、C++/CUDA 编译工具、安装临时文件和已保存的工作都需要额外空间。
以上为实测大小，不保证安装时所需的可用空间。
请参阅 [存储与安装详情](docs/USER_GUIDE.md#installed-size)。

[缓存与项目清理：路径及删除影响](docs/USER_GUIDE.md#storage-and-cleanup)。

## 资源与速度

建议先使用 **资源模式 > 自动**。内存允许时它会走受支持的快速路径，必要时回退到
受支持的低内存路径。节省内存的方法因模型而异；**低内存** 会以更慢的加载/传输和
更多系统内存换取更低的显存占用。各模型已实现的选项和限制请参阅对应的模型指南。
位于资源模式下方的 **资源安全** 默认开启。关闭后会跳过低内存停止和显存分配上限；
自动分批和实际分配错误的处理仍然有效。请参阅
[资源安全详情](docs/PERFORMANCE.md#resource-safety)。

短时配对测试中，峰值已分配显存 ExMR 从 **5.68 降至 3.87 GiB**，
FlowHMR 从 **6.10 降至 2.77 GiB**。另一组针对相连处理阶段的短片段测试中，
worker 耗时 **ExMR 减少 44%**、**FlowHMR 减少 24%**，实测峰值显存不变。
这些是不同的测试，并不保证整个任务的速度提升。条件、各模型结果、直接视频预处理和
输出差异请参阅 [资源模式、实测节省与加速](docs/PERFORMANCE.md)。

FlowHMR 的 **自适应批处理** 会根据可用内存选择 1–16 帧 Fast SAM 批量；
低内存模式使用 1 帧。预热后的特征测试中，批量 16 比批量 4 耗时少 16–23%，
峰值已分配显存从 3.84 GiB 升至 5.43 GiB。整个任务的收益可能更小。
批量选择和显存不足重试信息会显示在控制台和 CMD 中。

## 文档（英文）

- [用户指南：安装、操作与设置](docs/USER_GUIDE.md)
- [模型指南：文件、默认值、选项与限制](docs/models/README.md)
- [研究论文与引用](docs/CITATIONS.md)
- [已记录的处理时间、显存与内存](docs/USER_GUIDE.md#recorded-processing-time-and-vram)
- [资源模式与实测优化](docs/PERFORMANCE.md)
- [MAMMA：额外安装、模型文件与多视频工作流程](docs/MAMMA.md)
- [PromptHMR：额外安装、模型文件与相机工作流程](docs/models/PROMPTHMR.md)
- [开发与构建](docs/BUILD.md)
- [助手操作与开发指南](docs/AGENT_GUIDE.md)
- [源码验证](docs/VALIDATION.md)
- [第三方声明与模型条款](THIRD_PARTY_NOTICES.md)

RGB MoCap 的原创代码和文档采用 [MIT 许可证](LICENSE)。
第三方组件和模型文件保留各自的许可证。

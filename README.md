# Screenlife Workshop · 桌面电影工坊

把剧本拆成手机屏幕里能看见、能听见的动作。这里有一套可和 AI 编程助手协作的制作流程、空白项目模板，以及一个能在本地排练的 36 秒短片示例。

![借伞的五个画面，依次为锁屏、输入、群聊、位置共享、带缺图标记的门镜分镜](docs/preview.jpg)

[制作流程](playbook/production-workflow.md) · [项目模板](templates/project/) · [示例时间线](examples/doorbell/004-timeline/timeline.json) · [改编指南](examples/doorbell/README.md)

## 从一句话开始

> 深夜有人在群里借伞。共享位置显示他还在南门，楼上的门却响了。

先确定谁拿着手机、谁在门外、每个人能知道什么。用一条位置共享邀请让主角主动打开地图。再把脚步声放在切换猫眼之前，让观众明白他为什么去看门镜。

把仓库交给能编辑文件和运行命令的助手时，可以这样开始。

> 阅读 AGENTS.md 和 playbook，复制 templates/project 到 projects 下的新目录。根据我的剧本整理人物关系、时间线、机位和素材来源，保留原稿。参考 examples/doorbell 的实现，补写故事需要的新界面。先做关键帧，再混音、导出 MP4 并全片解码验证。人物和场景按真实世界摄影处理，手机文字和控件保持可编辑。

创作记录允许自由扩展。示例渲染器读取自己的 JSON 和 Python 场景代码。新应用、镜头和剧情动作需要编写对应实现。仓库没有内置自动联网调研、文生图服务或通用剧本解析器。

## 本地运行《借伞》

已在 macOS 和 Python 3.12 上测试。需要 Python、带 libx264 和 AAC 的 FFmpeg、ffprobe 和中文字体。macOS 可用 Homebrew 安装 FFmpeg。Linux 提供字体路径，尚未完整验证。运行时无需模型、API 密钥或网络服务。

```sh
git clone https://github.com/konwait12/screenlife-workshop.git
cd screenlife-workshop
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python examples/doorbell/run.py check
python examples/doorbell/run.py preview
python examples/doorbell/run.py rehearse
```

预览图和视频写入 `examples/doorbell/010-export/`。公开示例不附带门镜照片，默认生成带缺图提示的 `doorbell-rehearsal.mp4`。按[改编指南](examples/doorbell/README.md)准备 12 张同机位摄影关键帧后，用 `python examples/doorbell/run.py render` 导出 `doorbell-final.mp4`。两种视频都会检查帧数、时长和音轨，并完整解码。

门镜按动作硬切多张照片，既能停留一秒多，也能在敲门时每秒换五张。手机操作保持每秒 30 帧。写实质感优先，人物和走廊不建模。照片不足时保持排练状态。

## 制作手册

| 需要解决的问题 | 入口 |
| --- | --- |
| 谁在操作设备，线索怎样出现 | [制作流程](playbook/production-workflow.md) |
| 为什么门镜停住时声音还在继续 | [写实摄影关键帧](playbook/photographic-frames.md) |
| 手机时间和录像时间怎么对齐 | [时间线与时钟](playbook/timeline-format.md) |
| 状态栏、输入法和素材如何分层 | [画面合成](playbook/rendering-notes.md) |
| 交付前检查什么 | [交付清单](playbook/delivery-contract.md) |

## 许可与素材

本仓库的代码、文档和原创示例采用 [MIT](LICENSE) 许可。系统字体、工具及依赖遵循各自的许可。示例使用虚构人物和坐标，界面由程序绘制，门镜照片在本地准备，权利归各自权利人。仓库不会读取真实聊天、定位或摄像头。

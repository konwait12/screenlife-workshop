# 借伞 · 36 秒屏幕短片

手机始终在 602 室内。楼下的小夏发来位置，楼上的阿岚发来提醒。两个地点之间的时间差是悬念来源。

| 秒 | 屏幕 | 动作 |
| --- | --- | --- |
| 0–3.5 | 锁屏 | 第一条新消息触发通知 |
| 3.5–12 | 群聊 | 拼音输入、候选词、发送、位置邀请 |
| 12–17 | 地图 | 缩放到南门值班室，两个人的位置相邻 |
| 17–21 | 群聊 | 消息之后传来脚步声 |
| 21–31 | 602 固定门镜 | 向西拍 601，来人由北侧进入，通知覆盖取景框 |
| 31–36 | 群聊、黑屏 | 读完最后一条消息，铃声留在黑屏里 |

## 修改一句话

在 [timeline.json](004-timeline/timeline.json) 搜索“你发个位置”。同时修改 7.4 秒的 R 消息和同一时刻结束的 input.words。每个词写成拼音、汉字组成的一对值。比如要发“你在哪”，可将 words 改成下面的值。

    [["ni", "你"], ["zai", "在"], ["na", "哪"]]

在仓库根目录执行 `python examples/doorbell/run.py check`。输入结果不等于发送消息时，检查会报告对应时刻。再次运行 preview 和 render 就能看到变化。复制示例到独立目录时保留内部相对路径。

## 事件与实现

- scenes 的每项依次为起始秒、类型、备注，结束取下一场的起始秒。支持 lock、chat、gps、live、black。示例首场从 0 开始，结尾留一段黑屏。
- messages 依次为秒、角色、正文。负数表示已有历史，R 是自己，stamp 是时间提示，#gps 为位置邀请。第一条正时间消息用于锁屏通知。
- keyboard 控制键盘出现和收起，input 控制逐字输入，banner 描述实时画面上的通知。effects 写音效时刻、类型和可选音量。ambience 是环境声强度曲线。
- [ui.py](009-edit/ui.py) 绘制控件和键盘，[phone.py](009-edit/phone.py) 组织界面和过渡，[maps.py](009-edit/maps.py) 保存虚构地图、人物标签和缩放动画。改名时一并修改地图与位置邀请文案。
- [hall.py](009-edit/hall.py) 创建门面和地面纹理，[world.py](009-edit/world.py) 固定镜头并计算走位，[coat.cpp](009-edit/coat.cpp) 在本地编译，绘制雨衣、钥匙和阴影。敲门动作采用门镜场景内的相对秒数，声音采用整片秒数。改动镜头开始位置时同步校准。
- [score.py](009-edit/score.py) 合成双声道环境和拟音，[render.py](009-edit/render.py) 通过管道将画面送入 FFmpeg。输出固定为 1080 × 1920、30 fps，门镜模拟 15 fps。示例不含语音配音。

## 本地字体

macOS 默认使用 Hiragino Sans GB 和 Arial。Linux 尝试 Noto Sans CJK 与 DejaVu Sans。可通过环境变量 FILM_CJK、FILM_REGULAR、FILM_BOLD 分别指定中文、拉丁常规和拉丁粗体字体文件。字体不同会改变换行与构图。

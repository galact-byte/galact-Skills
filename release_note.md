## 新增 Skill：`video-analysis`

相对 v0.2.0，Skill 总数从 27 个增加到 28 个，新增本地视频动态诊断 Skill `video-analysis`（含 `SKILL.md`、`reference.md` 与 `scripts/video.py`）：

- **连续扫描**：按展示时间戳（PTS）扫描本地视频，检测重复帧、时间间隔异常、切镜、全局短闪与局部闪烁候选，合并相邻候选并输出 `report.json`。
- **截图定位与版本对照**：支持通过局部截图跨尺度定位对应片段，并在同源同机位的前后版本间进行双向局部追踪与运动补偿差分对比，生成固定区域对照图 `local.png`。
- **依赖与边界**：脚本依赖本机 Python 3.11+、NumPy、OpenCV 及 PATH 上的 FFmpeg / FFprobe（无需 PySceneDetect）。仅处理本地普通视频文件，不修改源视频，不覆盖已有报告目录；二维异常与跟踪结果需结合原分辨率前后帧和工程时间线人工复核，不等同于三维穿模或工程根因结论。

## 分发与使用

继续提供 `galact-skills.zip`，其中包含 `skills/`、`LICENSE`、`NOTICE` 和 `licenses/` 下的许可文本。下载后将所需 Skill 目录复制到目标 Agent 的 Skill 扫描目录即可；也可继续通过 README 中的 `npx skills@latest add galact-byte/galact-Skills` 按需安装（如追加 `--skill video-analysis`）。已有同名且自行修改过的 Skill 时，更新前先保留本地修改。

本版已通过离线结构、语法、交叉引用、分发依赖检查以及 `tests/test_video_analysis.py` 的 12 项合成视频回归测试。静态检查与合成视频测试不代表模型在真实任务中的表现或目标漏洞可利用。渗透测试相关 Skill 仍仅用于明确授权的测试、CTF、教学与研究。

## 许可说明

沿用 v0.2.0 的 `LicenseRef-Galact-Internal-Use-1.0` 自定义源码可用许可：允许合法个人及公司内部免费使用，免费分发须保留署名与许可并标识修改版；对外售卖、集成进收费产品或提供以软件功能为直接收费内容的服务须另行取得书面商业授权。具体条款与第三方例外见分发包中的 `LICENSE`、`NOTICE` 和 `licenses/`。

---
name: video-analysis
description: Use when a local video shows flicker, stutter, blur, drifting textures or odd motion, when locating a screenshot in footage, or comparing two renders, gameplay recordings or UI captures. 视频动态异常排查、截图反查、局部跟踪和版本对比。
---

# 本地视频诊断

先定位变化，再区分屏幕运动、物体运动和画面缺陷。**连续解码不是逐帧视觉审阅，二维异常不是工程根因。**

## 选择入口

从本 Skill 目录运行 [分析脚本](scripts/video.py)。需要 Python 3.11+、NumPy、OpenCV 及 PATH 上的 FFmpeg 和 FFprobe。先核对 `python -c "import cv2,numpy"`、`ffmpeg -version`、`ffprobe -version`；缺工具说明影响，未经授权不安装。无需 PySceneDetect。仅用可信本地普通视频文件，不用播放列表或远端链接。

```bash
python scripts/video.py "after.mp4" --out "review/scan"
python scripts/video.py "after.mp4" --image "detail.png" --peer "before.mp4" --out "review/detail"
```

- 没有时间提示：先扫描；根据 `report.json` 的候选回查前后连续动作。若只有局部截图，用 `--image`，不必指定对照片。
- 同源同机位：确认分辨率、起点、裁剪和速度一致。`--offset 0.5` 表示对照片晚半秒出现同一内容。先核对 `local.png` 上下两行主体；不一致就停止比较，不猜测自动对齐成功。
- 异源参考片：分别扫描，按时长比较切镜候选频率与亮度分布特征。帧率、编码、裁剪不同会影响差分和清晰度，不能直接排优劣。

## 复核及交付

1. 将报告放在仓库外的新目录。相同内容、参数与脚本可复用目录；变更后换新目录，不能覆盖用户输出。局部图包含私人画面，不上传、不入库。
2. 按[指标与局限](reference.md)合并邻近候选。先看最明显的三处及一段正常对照，按需深入。不要把整片图片塞进上下文。
3. 用原分辨率复查前后帧，排除切镜、运动模糊、遮挡和跟踪丢失。需要工程判断时，以工程入点、帧率和时间重映射核对对应姿态。关节和穿模需查骨骼或网格，软件卡顿需对照事件日志。
4. 报告覆盖帧数、时间码、区域、观测证据、尚不能确定的原因和下一项验证。无匹配、歧义或低置信度不能写成未发现缺陷。处理失败说明阻塞，别把半成品当完整报告。

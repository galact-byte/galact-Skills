# galact-Skills

一个通用的 [Agent Skills](https://agentskills.io) 技能库，适用于 Claude Code、Codex、Pi 等支持 `SKILL.md` 的工具。每个 Skill 对应一类任务，可以单独安装。

## 选一个适合你的 Skill

目前共有 105 个 Skill，覆盖三类任务：

- **开发协作** · [agent-workflow](skills/agent-workflow/SKILL.md) 帮助 Agent 判断哪些步骤可以直接执行、哪些决策需要你确认，以及交付前该做哪些验证。
- **视频分析** · [video-analysis](skills/video-analysis/SKILL.md) 用截图在本地视频中定位片段，排查卡顿和闪烁，或对比两个版本的画面变化。
- **安全测试** · [技能目录](skills/) 中有 103 个 Skill，包含 70 个 `hunt-*` 专项，以及攻击面识别、侦察与范围核对、报告写作、证据脱敏、结果复核等配套入口；仅用于明确授权范围内的安全测试、CTF、教学与研究。

## 安装

### 用命令行选择安装

已安装 Node.js 和 Git 的用户，可以运行 [skills CLI](https://github.com/vercel-labs/skills)，按提示选择 Skill 和目标 Agent：

```bash
npx skills@latest add galact-byte/galact-Skills
```

如果只想在当前项目中使用 `agent-workflow`，可以直接指定名称：

```bash
npx skills@latest add galact-byte/galact-Skills --skill agent-workflow
```

默认安装到当前项目。加上 `-g` 可供所有项目使用，`-a` 可指定目标 Agent，例如 `-a pi`。只想查看清单时，使用 `--list`，不会安装 Skill。

### 手动安装

1. 从 [最新版本](https://github.com/galact-byte/galact-Skills/releases/latest) 下载 `galact-skills.zip` 并解压。
2. 打开 `skills/`，把需要的目录整个复制到 Agent 的技能目录，保留其中的脚本和参考资料。
3. 刷新或重开会话，让 Agent 识别新安装的 Skill。

例如，给 Claude Code 安装 `agent-workflow` 后，入口文件应位于 `~/.claude/skills/agent-workflow/SKILL.md`。

> 如果你改过本地同名 Skill，请在安装或更新前备份自己的修改。

## 怎么用

直接描述任务，Agent 会根据 Skill 的描述选择是否使用。也可以在请求里点名，例如：

**开发协作**

> 用 agent-workflow 帮我处理这次改动。能直接验证的部分先做，涉及兼容性取舍时再问我。

**视频分析**

> 用 video-analysis 在录屏里找到这张截图对应的时间，检查前后两秒有没有卡顿。

使用视频分析时，请提供 Agent 能访问的本地文件。依赖和具体用法见 [视频分析说明](skills/video-analysis/SKILL.md)。

**安全测试**

> 用 report-writing 把这条已核实的发现整理成单项报告，缺的字段标成待补材料。

安全测试类 Skill 只处理你已获授权的目标，不代替你提交报告或联系平台。

## Roadmap

- [ ] 扩展非渗透自用 skill（写作 / 工作流 / 数据处理等）。
- [ ] 持续补充和迭代现有渗透测试 skill。

## 维护与测试

<details>
<summary>查看仓库结构、离线检查和视频回归测试</summary>

### 仓库结构

- `skills/`：每个子目录包含 `SKILL.md`，部分还附有脚本和参考资料。完整分发包另含 `_toolbox.md` 工具速查表。
- `licenses/`：随包提供的第三方许可文本与来源通知。
- `tests/`：离线检查和回归测试。
- `h1_data/`：安全测试类 Skill 的数据处理与蒸馏配方。
- `.trellis/`：共享项目工作流与开发规范。

### 离线检查

在仓库根目录运行：

```bash
bash tests/run_tests.sh
```

脚本会检查所有 Skill，不访问外部测试目标：

- **文档**：检查头部元数据、交叉引用和本地链接。
- **脚本**：检查行尾、Shell 语法和 Python 编译结果，并用 `--help` 验证 Python 脚本能否启动。
- **分发**：检查私有依赖、个人机器路径、内部记录及同名目录嵌套导致的重复入口。

### 视频回归测试（可选）

修改 `video-analysis` 后，可以用合成视频做回归测试。需要 Python 3.11+、NumPy、OpenCV、FFmpeg 和 FFprobe。

```bash
python -m unittest discover -s tests -p test_video_analysis.py -v
```

GitHub Actions 会在推送代码、提交拉取请求和发布版本时运行相应检查。

> 静态检查和启动测试不能验证模型在真实任务中的表现，也不能证明漏洞可被利用。

</details>

## 许可

个人与公司可免费用于合法内部工作，免费分发须保留署名与许可并标识修改版；对外售卖、集成进收费产品或提供以软件功能为直接收费内容的服务，须另行取得书面商业授权。渗透相关 Skill 仍仅限授权测试与研究。

完整条款见 [LICENSE](LICENSE)，第三方例外和旧版 MIT 权利见 [NOTICE](NOTICE)。部分安全测试类 Skill 改编自第三方项目，仍按各自的 CC BY 4.0 或 MIT 许可提供，声明与许可文本见 `licenses/` 和对应 Skill 正文。这是自定义源码可用许可，不是 MIT 或 OSI 开源许可；旧版已授予的 MIT 权利不会收回。

`tests/quick_validate.py` 仍适用 Apache-2.0。商业授权请通过本官方仓库联系维护者。

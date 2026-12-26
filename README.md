# skills · 个人自用 Agent Skill 库

一套自用的 [Agent Skill](https://agentskills.io)（`SKILL.md` 标准，跨 Claude Code / Codex 等）集合。

涵盖安全测试、Agent 工作流和本地视频诊断。仓库的主要交付物是 `skills/` 下的可复用 Skill，使用者通常只需要复制所需的 Skill 目录，不需要获取整个维护工程。

> ⚠️ **授权与用途声明**：`skills/` 下的渗透 skill 仅用于**你有明确授权**的安全测试、CTF、
> 教学与研究。每个 skill 内建 scope 确认与“7 问研判”纪律，只在授权范围内取证。
> 请勿用于未授权目标。

## 本地视频诊断

[下载 video-analysis 独立包](https://github.com/galact-byte/galact-Skills/releases/tag/skill-video-analysis-1.0.0) · [使用说明](skills/video-analysis/SKILL.md) · [报告字段](skills/video-analysis/reference.md)

解压后将 `video-analysis/` 复制到 Agent 的 Skill 目录。准备 Python 3.11+、NumPy、OpenCV 和 PATH 中的 FFmpeg、FFprobe。在 `video-analysis/` 内运行：

```bash
python scripts/video.py "after.mp4" --out "review/scan"
python scripts/video.py "after.mp4" --image "detail.png" --peer "before.mp4" --out "review/detail"
```

第一条命令连续扫描重复帧、时间间隔异常和闪烁候选。第二条用局部截图定位目标，对比同机位、同分辨率的前后版本。结果在 `report.json`；定位明确时另有 `local.png`。报告建议保存在仓库外，输入或参数改变后请换新目录。候选需结合连续画面复核，不能直接视为故障。

## 仓库结构

```
skills/            28 个可复用 skill
  video-analysis/  本地视频动态异常诊断
  hunt-*/          25 个“单类漏洞与协议测试” skill（ssrf/xss/sqli/…）
  recognize-attack-surface/   攻击面识别与研判总线（路由到各 hunt skill）
  agent-workflow/  通用 Agent 工作流决策 skill
  _toolbox.md      可选工具速查（随完整分发包提供）
h1_data/           渗透 skill 的数据处理与蒸馏配方（维护者使用）
tests/             skill 校验与本地离线测试
.trellis/          项目工作流与任务记录（维护者使用）
```

`h1_data/` 和 `.trellis/` 主要用于维护和生成，不需要复制到 Agent 的 Skill 目录。对外分发时直接使用 `skills/` 目录或 GitHub Release 中的 `galact-skills.zip`。

### 每个 skill 的结构

```
<skill>/
├── SKILL.md       frontmatter（触发 description）+ 正文（流程与边界）
├── tools/         可选：部分 Skill 附带的确定性脚本
└── reference.md   可选：方法、版本条件与官方依据（也可能使用 references/）
```

## 当前 skill 一览

- **视频诊断**：[video-analysis](skills/video-analysis/SKILL.md) —— 排查卡顿、闪烁、截图对应时间与局部运动差异。使用 Python 3.11+、NumPy、OpenCV、FFmpeg 和 FFprobe，在本地处理视频。

- **单类漏洞猎杀（hunt-\*）**：ssrf、xss、sqli、command-injection、path-traversal、
  xxe、csrf、open-redirect、cache-poisoning、request-smuggling、deserialization、
  prototype-pollution、auth-bypass、nodejs-permission-bypass、idor、file-upload、
  oauth-jwt、logic、race-condition、ssti、subdomain-takeover、source-exposure、jndi、
  graphql、websocket。
- **研判总线**：recognize-attack-surface —— 拿到目标先分诊、路由到对应 hunt skill，
  并处理跨组件攻击链 / 业务逻辑 / 配置错误 / 信息泄露等横切类别。
- **通用工作流**：agent-workflow —— 判断任务何时可以自主执行、何时需要澄清或明确批准，
  并按风险匹配验证强度。

各专项 Skill 可独立复制使用；外部工具按现场已安装能力选择。子域接管区分悬挂线索与实际可接管条件，源码暴露区分元数据与完整源码，JNDI 区分出网查询与代码执行。缺少许可、工具或证据时保留阻塞/未定状态。

## 怎么用

### 通过 npx 安装

已安装 Node.js 和 Git 时，可通过 [skills CLI](https://github.com/vercel-labs/skills) 选择 Skill 和目标 Agent：

```bash
npx skills@latest add galact-byte/galact-Skills
```

常用选项：

```bash
# 只查看可用 Skill，不安装
npx skills@latest add galact-byte/galact-Skills --list

# 只安装 agent-workflow
npx skills@latest add galact-byte/galact-Skills --skill agent-workflow

# 安装 agent-workflow 到全局 Pi 目录
npx skills@latest add galact-byte/galact-Skills --skill agent-workflow -g -a pi
```

默认安装到当前项目；`-g` 表示全局安装，`-a` 指定 Agent（如 `claude-code`、`codex`、`pi`）。已有同名且自行修改过的 Skill 时，安装或更新前先保留本地修改。

### 手动复制或下载 Release

把某个 skill 目录整个拷进你 agent 的 skill 扫描目录，重开/刷新会话即可被识别：

```bash
# Claude Code（个人）
cp -r skills/hunt-ssrf ~/.claude/skills/
# Codex
cp -r skills/hunt-ssrf ~/.codex/skills/
# Pi / .agents
cp -r skills/hunt-ssrf ~/.agents/skills/
```

之后直接描述任务（如“测下这个 URL 抓取有没有 SSRF”）；支持该标准的 Agent 会根据 skill 的
`description` 发现并选择合适的 skill。必要时也可明确要求使用对应 skill。

也可以从 GitHub Release 下载 `galact-skills.zip`，解压后将其中的 `skills/` 内容复制到目标 Agent 的 Skill 目录。GitHub Actions 会在推送 `v*` 版本标签时自动校验并生成该分发包。

## 本地验证

维护者可以运行仓库提供的离线验证 harness：

```bash
bash tests/run_tests.sh
```

它会检查所有 Skill 的 frontmatter、Shell 语法、Python 编译、行尾、交叉引用和 Python `--help` 冒烟导入，并检查本地文档链接、私有依赖和嵌套重复入口，不访问外部测试目标。这些静态与冒烟检查不证明模型在真实任务中的行为或目标漏洞可利用。GitHub Actions 会在 push、pull request 和版本发布时运行相应验证。

## Roadmap

- [ ] 扩展非渗透自用 skill（写作 / 工作流 / 数据处理等）。
- [ ] 持续补充和迭代现有渗透测试 skill。

## 许可

个人与公司可免费用于合法内部工作，免费分发须保留署名与许可并标识修改版；对外售卖、集成进收费产品或提供以软件功能为直接收费内容的服务，须另行取得书面商业授权。渗透相关 skill 仍仅限授权测试与研究（见顶部声明）。

完整条款见 [LICENSE](LICENSE)，第三方例外和旧版 MIT 权利见 [NOTICE](NOTICE)。这是自定义源码可用许可，不是 MIT 或 OSI 开源许可；旧版已授予的 MIT 权利不会收回。`tests/quick_validate.py` 仍适用 Apache-2.0。商业授权请通过本官方仓库联系维护者。

---
name: offensive-osint
description: 已确认组织种子和授权范围，需要按来源索引查阅外部侦察方法、正则、查询语句与评分规则时使用。
license: MIT
---

# 外部侦察资料索引

## 使用边界

仅用于已有明确授权的对象和动作，不接管宿主的任务、审批和验证流程。先确认测试账号、数据、请求量、速率、回调与清理要求；缺少条件时记录阻塞，不把示例作为新增授权。

## 工作流

1. 先读授权与输出约定，明确允许的数据源、隐私边界与停止条件。
2. 按需查阅 references 下的参考文档：子域与 TLS、身份体系、秘密模式、搜索语句、人员与行业说明、评分规则。
3. 只使用被授权且可公开获取的资料；不下载泄露凭据库、不联系个人信息主体、不把推测当归属证明。

## 证据与停止

记录正常对照、唯一标记、原始请求响应或工具审计、对象归属、最终状态与清理结果。扫描标签、模型陈述和单个状态码不能代替影响证据。遇到范围外跳转、非测试对象、意外秘密或服务异常，停止相关方向并保留最小证据。

## 来源资料

按需查阅[来源参考](reference.md)中的技术细节与出处。参考中的命令、工具、其他技能名和宿主目录只是原作者上下文，不是本库运行前提，也不授予安装、联网、写入或扩大测试权限；以现场真实能力及上述边界为准。

## 参考文档

- [breach-and-credentials.md](references/breach-and-credentials.md)
- [dork-corpus.md](references/dork-corpus.md)
- [helpers-and-automation.md](references/helpers-and-automation.md)
- [identity-fabric.md](references/identity-fabric.md)
- [people-osint.md](references/people-osint.md)
- [probes-and-wordlists.md](references/probes-and-wordlists.md)
- [recon-stack.md](references/recon-stack.md)
- [recon-techniques.md](references/recon-techniques.md)
- [saas-public-surfaces.md](references/saas-public-surfaces.md)
- [secret-patterns.md](references/secret-patterns.md)
- [secret-validators.md](references/secret-validators.md)
- [sector-notes.md](references/sector-notes.md)
- [severity-matrix.md](references/severity-matrix.md)
- [specialized-osint.md](references/specialized-osint.md)
- [tooling-install.md](references/tooling-install.md)

本文为中文使用导读，参考正文保留来源语言。参考正文按 MIT 许可提供，见随附参考与许可文件。参考资料中的历史案例、数量、评级与兼容性陈述不代表当前环境的验证结果。

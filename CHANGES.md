# 修改记录 — galact-Skills

## v0.3.0 — 本地视频动态诊断

- 新增 `video-analysis`，按展示时间戳扫描视频，定位重复、间隔异常和短时局部闪烁候选，支持截图定位及同源片段运动补偿对比。
- 脚本依赖 Python 3.11+、NumPy、OpenCV、FFmpeg 和 FFprobe。报告目录可复用，不修改源视频；跟踪不可靠时需人工复查。
- 独立验证：`python -m unittest discover -s tests -p test_video_analysis.py -v`。回退可移除该 Skill 和对应测试，无需迁移数据。

## v0.2.0 — 专项 Skill 与独立分发

- 补充子域接管、源码与版本控制元数据暴露、JNDI、GraphQL、WebSocket 五个专项 Skill；连同追加的 IDOR、文件上传、OAuth/JWT/SAML、业务逻辑、竞态与 SSTI，共 27 个可复用 Skill。
- GraphQL 区分 schema 可发现性、对象/字段授权、alias、HTTP 批处理与业务限流；WebSocket 区分握手、消息授权、真实浏览器跨站条件及会话撤销，不以连接成功直接确认劫持。
- 六个追加 Skill 改用随目录提供的参考文件，移除私有知识库依赖；竞态流程使用现有工具的受控并发，不再引用未提供的脚本。
- 攻击面总线补齐路由并合并重复入口，逆向与扫描器集成改为可选现场能力，工具速查不再依赖私有配置。
- 明确证据不足、缺少许可和已证伪的区别；DNS 回调、HTTP 200、文件可下载或算术反射不自动确认更高影响。
- 离线验证增加分发依赖、本地链接和嵌套入口检查；静态检查不代表真实目标利用或模型行为验证。

## v0.2.0 — 许可与商业授权边界

- 原创且有权授权的部分采用 `LicenseRef-Galact-Internal-Use-1.0`：允许合法个人及公司内部自用、免费分发；对外售卖、集成收费产品或提供直接收费的软件服务须书面授权。
- LICENSE、README、NOTICE 和发布 ZIP 同步；历史 MIT 正文原样保留，旧版权利不撤回。
- `tests/quick_validate.py` 仍适用 Apache-2.0，完整许可随附；第三方数据和其他依赖权利不变。
- 许可文件随 v0.2.0 分发包提供；不影响此前已授予的旧版许可权利。

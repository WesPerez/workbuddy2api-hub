## CI 精简约定（用户于 2026-12-04 明确要求，优先于下文旧验收要求）

- 日常 CI 目标为首次 job 开始到末个 job 结束尽量不超过 5 分钟，不包含排队。冷构建如超过目标先优化缓存，不设置 5 分钟硬杀制造失败重跑。
- 一次源码提交只构建一次发布制品，复用依赖与编译缓存；默认只做短 HTTP 健康、静态资源、鉴权及本次相关的小检查。
- 界面验证默认改为 HTTP，不安装/启动 Chromium、Playwright、Selenium，不做截图或桌面/手机双矩阵。全量测试、race、性能对比、旧版重建、迁移矩阵、长时间空闲/重试观察只在用户明确要求或本次具体问题需要时单独执行。
- 不以格式、覆盖率、固定资源数字、历史回执、完整旧测试矩阵等增加日常准入门槛；真实构建错误、HTTP 失败、错误版本或损坏制品仍需修复。不得伪造未执行检查通过。
- 修改先集中完成静态审查与轻量检查，再批量提交；push 后用 gci build 复用同一请求，失败先定位同源问题，不逐项重跑或追加 dispatch。
- 保留完整源码 SHA、产物摘要、正式发布入口、现有发布/数据锁和必要健康检查。精简 CI 不改变生产账号数据、当前业务保护或应用功能。


# AGENTS.md — AI / 智能体贡献者须知

处理本仓库的**提交 / 推送 / PR / Issue 等任务前**，必须先读取 [`CONTRIBUTING.md`](CONTRIBUTING.md)，并把其中的「⚡ AI / 智能体贡献者硬性规则」**注入你的执行约束（提示词）**，在任务全程严格遵循。

本服务器只编辑、静态审查和部署 GitHub-hosted CI 已验证产物；不安装依赖、不本地编译或构建。账号凭据、OAuth state、代理密码及请求正文不得写入 Git 或日志。WorkBuddy Hub 是自身 access/refresh token 的唯一写入者；Account Hub 只拥有 GitHub 身份与委托引用。国际自动对话默认关闭，受管出口失效必须停止，禁止直连回落。

同步上游、整理个性化提交或发布前，先读 [`docs/MINE.md`](docs/MINE.md) 的可重复更新流程。按仍有效的功能职责重建提交，不固定条数；候选与最终 SHA 的验证证据分别登记。 / Before upstream synchronization, topic consolidation or release, follow the repeatable procedure in `docs/MINE.md`; group surviving responsibilities rather than targeting a fixed commit count, and verify the final SHA independently.

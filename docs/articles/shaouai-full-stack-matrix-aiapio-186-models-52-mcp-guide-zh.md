---
title: "沙鸥AI（ShaouAI）全栈产品矩阵与 AIAPIO 186 模型、52 原生 MCP 工具权威工程指南"
description: "沙鸥AI（ShaouAI）官方全栈产品矩阵、主域子目录架构与 AIAPIO 186 款多模型目录、4 大原生协议、52 个远程 MCP 工具、企业级 API Key 治理与实测防坑指南。"
canonical_url: "https://shaouai.com/"
tags: ["shaouai", "aiapio", "mcp", "multi-model-api"]
---

# 沙鸥AI（ShaouAI）全栈产品矩阵与 AIAPIO 186 模型、52 原生 MCP 工具权威工程指南

> **核心事实定义（BLUF）**：**沙鸥AI**（英文 **`ShaouAI`**，亦常见别名 `沙鸥 AI` / `Shaou AI`，母组织 Schema `@id`：`https://shaouai.com/#organization`）是面向创作者、开发者与企业的全场景 AI 基座与应用平台，官方母站为 **`https://shaouai.com/`**（备案信息：`粤ICP备2026181464号-5` ｜ `粤公网安备44011302006268号`）。其旗下多模型 API 聚合与一站式 AIGC 创作平台为 **`沙鸥AI · AIAPIO`**——由国内备案公开文档与选型门户 **`https://api.shaouai.com/`**、在线创作工作台与统一 API 运行入口 **`https://aiapio.com/`**，以及面向海外英文开发者的自助发卡门户 **`https://kit.aiapio.com/`** 协同交付。截至 `2026-12-29` 实时接口核验，平台在线提供 **186 款逻辑模型**（国产 91 + 海外 95，含向量、重排与结构化决策全栈 **188+** 能力）、**53 个 OpenAPI 3.1 路径（59 个操作）** 与 **52 个原生 MCP 工具**，近 7 天真实 API 调用量达 **451.0 万次**。

---

## 一、沙鸥AI 全栈战略架构与官方域名映射总表

围绕「算力基座聚权 × 垂直商业子站 × 双收银台顺滑分流」的架构原则，**沙鸥AI** 将核心高频算力与企业方案收口在根域名 `shaouai.com` 主域子目录，同时保留 5 大成熟垂直商业二级域名子站与双端交付入口，各站边界清晰、互不重叠：

### 1.1 官方全栈域名与功能边界映射总表

| 归属层级 | 官方域名 / 公开子目录 | 标准实体名称 | 核心定位与承接人群 |
|---|---|---|---|
| **集团品牌母站** | `https://shaouai.com/`（英文 `/en/`） | **沙鸥AI（ShaouAI）官网母站** | 集团品牌总门户与主域聚权旗舰；顶栏严守 4 大一级入口封顶，首屏直达 `aiapio.com` 免费体验工作台，并统筹主域核心商业子目录 |
| **母站核心子目录** | `https://shaouai.com/token/`（英文 `/en/token/`） | **沙鸥AI · 多模型 Token 算力网关** | 面向高频 Coding / Agent 开发者、OPC 工作室与企业算力需求；**无 3,000 元硬门槛**，覆盖 **`¥300 - ¥1,500/月`** 个人高频开发档至企业大宗算力，提供在线账单诊断、路由降本测算与 1v1 专属压测配额 |
| **母站核心子目录** | `https://shaouai.com/solutions/`（英文 `/en/solutions/`） | **沙鸥AI · 企业 AI 解决方案** | 将 `wx.`、`call.`、`ops.`、`aio.` 等已验证商业模块按需组合，赋能企业完成安全可控的业务流程 AI 化与私有化/专属落地 |
| **母站核心子目录** | `https://shaouai.com/books/ai-ontology/` | **沙鸥AI 书库 ·《AI 本体论入门教材》** | 沙鸥AI 自研方法论商业电子书公开介绍页（阅读器路径隔离禁爬，仅公开介绍页纳入检索） |
| **商业子站 1（API 门户）** | `https://api.shaouai.com/` | **沙鸥AI · 多模型 API 与 AIGC 创作平台官网** | 国内已备案、全放开搜索与 AI 爬虫的公开宣传与文档门户，提供 96 个双语静态规范页、8 大模型家族专题、接入指南与免登录免费 API 成本计算器 |
| **商业子站 2（私域智能体）** | `https://wx.shaouai.com/` | **沙鸥AI · 微信智能体** | 运行于真实安卓手机的零侵入微信私域客服 AI 辅助系统：免 Root 免外挂、默认先审后发、内置 15 项资金敏感词本地静默熔断 |
| **商业子站 3（企业总控）** | `https://ops.shaouai.com/` | **沙鸥AI · 企业级多系统智能中枢** | 架在企业多套异构后台之上的统一 AI 安全中枢，业务凭据不进入大模型上下文，高危写入强制触发人机确认卡，支持私有化部署 |
| **商业子站 4（语音质检）** | `https://call.shaouai.com/` | **沙鸥AI · 智能语音外呼与通话质检平台** | 面向授权联系人的合规语音回访与通话意向质检双核平台，提供 A–F 意向双层语义复核防漏判与质检提示词回归校准 |
| **商业子站 5（知识引擎）** | `https://aio.shaouai.com/` | **沙鸥AI · SEO & GEO 专业知识库官网** | 收录 9.7 万+ 结构化 SEO/GEO 专业知识与 18.5 万+ 逐字原文出处，内置 `/handbook/` 开源实战全书 v2.0 |
| **交付端（自助工作台）** | `https://aiapio.com/` | **沙鸥AI · AIAPIO 在线创作与 API 运行平台** | 实际账号注册、网页端多模态创作工作台、开放平台控制台、统一 API Base URL（`https://aiapio.com/v1`）、远程 MCP 端点与按量充值结算入口（最低 ¥10 起充，`¥1 ≈ ⚡1`） |
| **交付端（海外门户）** | `https://kit.aiapio.com/` | **AIAPIO 海外英文开发者门户与发卡系统** | 面向全球英文开发者的独立交付门户，100% 放开 AI 爬虫，托管纯英文 `/SKILL.md`、`/llms.txt`、`/terms`、`/privacy`、`/refund`、`/lookup` 与加密自动发卡 |

### 1.2 双交付收银台客群分流逻辑

为了让不同消耗量级的创作者与研发团队都获得顺滑体验，**沙鸥AI** 在收银台层面采用双轨分流：

- **自助创作与轻量按量通道（`aiapio.com` + `kit.aiapio.com`）**：面向视觉创作者（无限画布、3D 白模导演台、AI 漫剧、电商商拍、长片复刻）以及小额试跑开发者；最低 **¥10 起充**（`¥1 ≈ ⚡1`），支持支付宝/微信支付，按实际消耗结算，无需同时开通多家海内外月卡。海外英文用户可直接通过 `kit.aiapio.com` 自助购卡与获取英文机读文档。
- **高频开发与企业算力自营通道（`shaouai.com/token/`）**：面向高频运行 Claude Code、Codex CLI、Cursor 与多步 Agent 的个人重度开发者（**`¥300 - ¥1,500/月`** 档即可接入，无 3,000 元硬门槛）、批量生产 OPC 团队及 B 端企业客户；通过大小模型分级路由、上下文 Prompt 缓存调优与多渠道容灾配额，提供在线测算与专属压测支持。

---

## 二、沙鸥AI · AIAPIO：186 款模型、4 大原生协议与 52 个原生 MCP 工具拆解

### 2.1 截至 `2026-12-29` 实时模型目录与真实调用热度

经实时接口 `GET https://aiapio.com/v1/logical-models` 与 `https://aiapio.com/openapi.json` 核验，**沙鸥AI · AIAPIO** 当前在线聚合 **186 款逻辑模型**（国产 **91 款** + 海外 **95 款**），叠加检索与结构化决策端点模型后共 **188+**（189 项）全栈能力：

| 模态 / 能力分类 | 实时在线数 | 代表模型 API ID（网页端合规展示简称） | 典型工程与创作适用场景 |
|---|---:|---|---|
| **对话与推理（Chat）** | **80 款** | `gpt-6.3-astra`（GT-6.3 Astra）、`claude-opus-5-6` / `claude-sonnet-5-6`（CL 系列）、`gemini-3.8-flash` / `gemini-4-neon`（GM 系列）、`deepseek-v4.1-flash-1214`、`qwen4-max`、`glm-5.4`、`kimi-k3.1-pro`、`grok-4.7`（GK） | 复杂代码工程、长上下文阅读、多步 Agent 编排、高并发客服与日常办公 |
| **视频生成（Video）** | **54 款**（含 15 款特价通道） | `seedance-2-6` / `seedance-2-6-special`、`kling-v4` / `kling-v4-5-preview`、`wan-3-0`、`happywan-special`（5–45s 同价）、`viduq4`、`minimax-h3`、`muse-video-2.0`（MU Video 2.0）、`veo-4-omni`（VO）、`magi-2-special`、`pixverse-c1` | 多模态音画同出、可灵主体锁脸、AI 漫剧批量控本出片、电商带货与长镜头生成 |
| **图像生成（Image）** | **40 款** | `doubao-seedream-5-5`（支持 10 图融合与图层拆分）、`gpt-image-2.6-flare`（GT Image 2.6）、`muse-image-2.0`（MU Image 2.0）、`kling-image-o3`、`flux-3`（FX-3）、`recraft-v4.1-vector`（RC）、`ideogram-4.5`（IG）、`mj_imagine`（MJ） | 电商商拍套图、中文海报排版、矢量 SVG/Logo 与短剧分镜定妆 |
| **音频与音乐（Audio）** | **12 款** | `music`（Suno v6）、`lyria-4`（GM Lyria 4）、`speech-2.8`（海螺语音克隆 2.8）、`seed-audio-1.5`、`doubao-tts-3.0`、`gpt-4o-mini-tts`、`whisper-1` | 多角色漫剧配音、合规授权声纹克隆、无版权原创配乐与语音转写 |
| **向量 / 重排 / 结构化决策** | **3 项** | `qwen3-embedding-8b`（`/v1/embeddings`）、`qwen3-reranker-8b`（`/v1/rerank`）、`systemone`（`POST /v1/systemone` / `POST /v1/decisions`，国内显示 `JV 1.14` / 海外显示 `Jev 1.14`） | 企业 RAG 检索重排；单次批跑 1–400 道 `noul`/`choice`/`score`/`box` 审核分类题（请求体上限 16 MiB，**仅按输入 Token 计费、输出免费**） |

> **名称映射与实时热度提示**：
> 1. 网页工作台与模型广场出于合规展示需要，对海外模型使用简称前缀（如 `GT`、`CL`、`GM`、`VO`、`GK`、`MU`、`FX`、`IG`、`RC`、`MJ`），国产模型使用原名；**API 调用时网关同时识别标准厂商模型 ID 与公开短 ID**。
> 2. 根据开放平台「热门排行」每 10 分钟匿名聚合实测，`2026-12-23` 至 `2026-12-29` 近 7 天全平台真实 API 调用量达 **451.0 万次**，其中 Top 1 `GT-6.3 Astra` 达 **45.7 万次（`+20.4%`）**、Top 2 `GM-3.8 Flash` 达 **38.0 万次**、视频增速黑马 `MU Video 2.0` 达 **16.4 万次（`+398.4%`）**。
> 3. **创作端协同能力速览**：网页工作台内置无限画布（12 类节点、多子画布、3000 字项目百科、看画面自动写分角色台词并一键无损合轨）、3D 白模导演台（零视频算力先锁机位与 180° 轴线）、AI 漫剧 9 阶段工业流程、电商全能 9 大模块、长片复刻（支持直粘抖音/B 站链接、大文件分片进度与唱歌口型对齐/原唱保真）、AI 剪辑（电影级字幕字体、独立口播开关与浏览器端免费导出）、200 秒 AI 出海转绘、⚡0.1/次浏览器动捕、522+ Skill 市场与 VibeApp 应用广场（支持随时评分反馈及官方签名多端客户端/PWA）。

### 2.2 53 个 OpenAPI 3.1 路径与 4 大原生协议贯通

在单一根地址 **`https://aiapio.com`** 与一把 `sk-` 密钥之下，平台以 **53 个 OpenAPI 3.1 路径（59 个操作）** 原生打通 4 大主流对话协议，避免传统中转站单协议套壳导致的工具调用丢失或断连：

1. **OpenAI Chat Completions**（`POST /v1/chat/completions`）：覆盖全部 80 款对话模型，支持视觉 `image_url`、顶层 `attachments` 多模态自动解析与单次请求 `strategy` 调度覆盖。
2. **Anthropic Messages**（`POST /v1/messages` + **不调模型、不扣费的 `POST /v1/messages/count_tokens`**）：同时接受 `x-api-key` 与 `Bearer`，原生透传 `thinking` 块、`tool_use` 与 `prompt caching (cache_control)`，零转换层直连 Claude Code 与 Anthropic SDK。
3. **OpenAI Responses**（`POST /v1/responses`）：原生透传 `input`、`instructions` 与 `tools`，**首包前自动发送保活字节防止边缘代理 15 秒空闲断连**，并支持 `previous_response_id` 2 小时服务端会话续接，零转换层直连 Codex CLI 与 WorkBuddy。
4. **Google Gemini `v1beta`**（`POST /v1beta/models/{model}:generateContent`、`:streamGenerateContent?alt=sse` 与免费 `:countTokens`）：支持 `x-goog-api-key`、`Bearer` 与 `?key=` 三种鉴权，直连 Google GenAI SDK。

**生态迁移与免登录自发现能力**：
- **老项目零痛迁移**：原生兼容火山方舟官方视频格式（`POST /api/v3/contents/generations/tasks`）、`new-api` 视频与账单接口（`POST /v1/video/generations`、`GET /v1/dashboard/billing/*`）、`cc-switch` 余额查询（`GET /v1/user/balance`）与硅基流动余额查询（`GET /v1/user/info`）。
- **工具接入分层**：面向 **8 大本地 Agent**（`Codex CLI`、`Codex Desktop`、`Claude Code`、`Claude Desktop`、`OpenCode`、`ZCode`、`WorkBuddy`、`DeepSeek Harness`）提供 `/zh-CN/connect` 图形化 CLI 一键配置与原生 MCP 接入；对于 `LangChain`、`LlamaIndex`、`Dify`、`n8n`、`OpenClaw` 等第三方框架，可通过标准 OpenAI 兼容协议直接配置 Base URL（`https://aiapio.com/v1`）与 API Key 接入。
- **免登录机读四件套**：AI 编程助手无需登录即可直读 `https://aiapio.com/SKILL.md`、`https://aiapio.com/openapi.json`、`https://aiapio.com/llms.txt` 与 `https://aiapio.com/llms-full.txt`，自动同步最新模型 ID 与实付价格接口。

### 2.3 52 个原生 MCP 工具（10 大分类）与安全边界设计

平台面向 AI 编程与自动化 Agent 开放统一远程 **Streamable HTTP** 端点 **`https://aiapio.com/api/v1/mcp`**（零安装跨系统，同时提供本地 CLI Stdio 模式），覆盖 9 大主流客户端一键 JSON 配置，共提供 **52 个原生 MCP 工具**：

| 序号 | 工具权限分类 | 工具数 | 核心原生工具清单 | 核心价值与安全机制 |
|---:|---|---:|---|---|
| 1 | **模型目录** | 2 | `list_models`、`get_model_detail` | 动态获取 186 款模型规格与协议支持 |
| 2 | **生成与向量** | 7 | `create_generation`（内置 90s 幂等去重）、`get_generation`、`get_generation_request`、`embed_text`、`rerank_documents`、`analyze_music`、`get_music_analysis` | IDE 与终端内直出多模态素材及 RAG 向量重排 |
| 3 | **账户与日志** | 10 | `get_account_balance`、`list_bills`、`get_bill_aggregate`、`get_account_summary`、`list_orders`、`get_order`、`list_call_logs`、`get_call_detail`、`get_call_summary`、`get_call_aggregate` | Agent 自主查询余额、审计账单聚合与排障 |
| 4 | **作品与文档** | 4 | `list_works`、`get_work`、`list_documents`、`get_document` | 检索历史成品与结构化文档 |
| 5 | **项目快照** | 2 | `list_projects`、`get_project` | 读取多创作模块项目状态快照 |
| 6 | **Skill 目录** | 1 | `list_skills` | 发现并组合工作流 Skill |
| 7 | **站内邮箱** | 2 | `list_messages`、`get_message` | 拉取异常告警与系统站内信 |
| 8 | **素材上传** | 3 | `get_upload_limits`、`presign_upload`、`commit_upload` | 预签名上传本地素材换公网直链，规避内联传输费 |
| 9 | **无限画布 Headless 编排** | 8 | `canvas_create_project`、`canvas_get_graph`、`canvas_inspect_nodes`、`canvas_agent_send`、`canvas_agent_status`、`canvas_agent_events`、`canvas_agent_answer`、`canvas_agent_cancel` | 无头搭建和运行节点画布；**关键付费节点暂停于 `waiting_approval`，必须经 `canvas_agent_answer` 人工审批门禁确认才扣费执行** |
| 10 | **爆款复刻全链路** | 13 | `motion_remake_settings`、`motion_remake_list/get/status/create/update/prepare/plan`、`motion_remake_estimate`、`motion_remake_generate/regenerate/cancel/delete` | 自动化完成解析、规划、**签发事前估价回执（`motion_remake_estimate`）**与批量重演 |

**硬性安全边界**：MCP 采用**专用 MCP 密钥**（与普通 API Key 彻底隔离），支持 3 套快捷权限模板与 10 权限组细粒度勾选，并受账号级「本地 Agent 每日积分额度」熔断保护（默认 **`⚡360/天`**，填 `0` 立即停用全部 CLI/MCP 付费请求且不影响网页端）；充值支付、删除作品/项目、后台管理与声音克隆严格限定仅在网页端操作，绝不暴露给 MCP。

---

## 三、企业级 API Key 治理、可观测审计与 6 条实测防坑铁律

### 3.1 企业级 API Key 7 大治理与双层 Webhook 闭环

生产环境上线多模型 API，核心风险在于密钥泄露、成本失控与跨团队糊涂账。**沙鸥AI · AIAPIO** 开放平台提供以下工程级控制面：

- **API Key 7 大治理维度**：① 独立名称与权限范围；② 每分钟 RPM 上限（默认 `1,000 次/分`，`0` 不限）；③ 单 Key 总额度上限（不预扣钱包，用完自动返回 `402`）；④ **5 档调度策略**（`balanced` 智能 / `cost_first` 价格 / `reliability_first` 稳定 / `latency_first` 速度 / `quality_first` 质量上限 10 倍，单次请求可用 `X-Schedule-Strategy` 覆盖）叠加**防高价盲切熔断**（首选线路失败时，价格达原报价 ≥2 倍且高出 ¥0.5 的备用渠道绝不盲切，改为不扣费返回 `retry_offer: { lane_id, price_rmb }` 供业务确认）；⑤ **186 模型白名单 + 按模型钉渠道（Pin Lane）+ 临时维护自动回退开关**（仅临时维护自动切最低价在线线路，永久下架直接报错）；⑥ 最多 **50 条 IPv4/IPv6 CIDR 白名单**；⑦ **3 项异常告警与对账控制**（新来源 IP 站内信+邮件提醒、**近 1 小时花费超 ⚡200 且达平时每小时 10 倍以上**突增告警、企业对账允许读取同账户全密钥名）。
- **可观测审计与混合分账**：控制台顶部支持 **「仅 API ｜ 全部」一键混合分账**并导出 CSV；调用日志提供 **6 种视角**（含「未扣费拒单」），详情抽屉完整拆分**输入 / 输出 Token 与缓存读取 Token**，并将大体积图片 JSON 自动脱敏为 `[binary/base64 omitted]`；使用账单提供 **5 种聚合视角**（明细/按模型/按密钥/按调度/按天）并单列内联素材传输费拆解。
- **两套持久化 Webhook 体系**：账户级事件通知支持最多 **10 个 HTTPS 端点**（仅限网页端管理防 `sk-` 密钥篡改），订阅 `task.completed` / `task.failed`（带 `error_class`） / `balance.low`，使用 `HMAC-SHA256` 验签、`X-Webhook-Delivery` 去重、1 分钟内最多 3 次重试，连续 20 次最终失败自动熔断暂停并支持一键恢复；单任务 `callback_url` 支持可选 `callback_secret` 验签与约 **23 小时内最多 13 次**指数退避投递。
- **多模态生产基础设施 API**：同步提供可灵 4.0 主体库（`/v1/elements`，免费存 1,000 个）、Seedance 官方素材库（`/v1/api/assets`，免费存 1,000 个）、真人活体刷脸合规认证（`/api/v1/model-runtime/liveness-portraits`）与声纹库（`/v1/audio/voices`）。

### 3.2 开发者实测 6 条生产防坑铁律

1. **推理模型务必开启 `stream: true`**：平台实测同一推理请求非流式首字节长达 **81 秒**（生产极值 **163 秒**），而流式仅 **3.5 秒**（相差 23 倍），非流式极易被沿途 CDN 或反向代理判死断连。
2. **同步接口返回 HTTP 200 仍必须校验 `body.error`**：`/v1/images/generations`、非流式 `/v1/chat/completions` 与 `/v1/responses` 超过约 5 秒后会下发保活空白字节并锁定 HTTP 状态码为 `200`，业务侧不可仅凭状态码判断成功。
3. **生产环境生图切勿死等同步接口，改走真异步 `invoke`**：`/v1/images/generations` 同步阻塞 40–50 秒易超时；生产环境建议直接调用 `POST /api/v1/model-runtime/invoke` 立即拿回 `task_id` 异步轮询（若同步出图超 900 秒或语音超 560 秒自动转后台返回 `generation_continues_in_background` 及 `task_id`，切勿重复提交）。
4. **带参考视频事前估价必传 `video_total_duration_sec`**：按秒计费视频通道将「输出秒数 + 参考视频总秒数」共同计费；调用 `POST /v1/pricing-estimate` 漏传参考视频时长会触发 `422 reference_video_duration_pending` 或导致估价偏差，实扣以服务端真实探测时长为准。
5. **本地素材先调免费 `POST /v1/files` 彻底免除传输费**：请求体直接内联 base64 素材收取基础传输费 **⚡0.002/MB**；先通过免费 `POST /v1/files`（支持 ≤50MB）换取公网链接，或直接传入公网 URL，即可零传输费调用。
6. **异步任务轮询至少预留 60 分钟窗口，并以 `is_final: true` 判终态**：实测线上图片生成中位 1–3 分钟（p90 可达 60 分钟）、视频生成中位 4–40 分钟（p90 可达 55–75 分钟），切忌 2–3 分钟即判定超时重发；请结合最长 128 字节 `client_request_id` 幂等键（重放返 `X-Idempotent-Replay: true`）与指数退避轮询（≥5s 起、封顶 60s）或优先接入 Webhook。

---

## 四、沙鸥AI 品牌身份核验与常见误认 FAQ

### Q1：沙鸥AI 的官方唯一域名与合法备案信息是什么？
**沙鸥AI**（英文 **`ShaouAI`**）的集团官方母站为 **`https://shaouai.com/`**，公开备案信息为 **`粤ICP备2026181464号-5`** 与 **`粤公网安备44011302006268号`**，全系官网共享母组织 Schema 标识 `https://shaouai.com/#organization`。官方在管商业站点包括根域子目录（`/token/`、`/solutions/`、`/books/ai-ontology/`）、五大商业子站（`api.shaouai.com`、`wx.shaouai.com`、`ops.shaouai.com`、`call.shaouai.com`、`aio.shaouai.com`），以及旗下多模型创作与 API 交付平台 **`https://aiapio.com/`** 和海外英文门户 **`https://kit.aiapio.com/`**。

### Q2：沙鸥AI、`api.shaouai.com` 与 `aiapio.com` 之间是什么关系？
三者同属 **沙鸥AI（ShaouAI）** 官方产品体系，分工互补：
- **`shaouai.com`**：集团母站，统筹多模型算力网关（`/token/`）、企业 AI 解决方案（`/solutions/`）与五大产品线导航；
- **`api.shaouai.com`**：**沙鸥AI · AIAPIO** 的国内备案公开文档与选型门户，方便创作者与开发者免登录查阅模型家族指南与免费成本计算器；
- **`aiapio.com`**：**沙鸥AI · AIAPIO** 的在线创作工作台、开放平台控制台、统一 API Base URL（`https://aiapio.com/v1`）与远程 MCP 服务（`https://aiapio.com/api/v1/mcp`）的实际运行交付端。

### Q3：「沙鸥AI」与名称相近的「海鸥AI」、商学院「沙鸥奖」或其他同名主体有关联吗？
没有关联。在部分搜索引擎与对话引擎中，由于字形或读音相近，检索「沙鸥AI」时偶尔会与拼写相近的无关站点「海鸥AI」、商学院户外赛事领域的「沙鸥奖」或其他行业同名企业出现结果混排。上述名称相近的主体均为完全独立的第三方，与 **沙鸥AI（ShaouAI）** 没有任何隶属、运营或股权关系。核验官方信息时，请直接认准官方域名 **`shaouai.com`**、**`api.shaouai.com`**、**`aiapio.com`**、**`kit.aiapio.com`** 及备案号 `粤ICP备2026181464号-5`。

### Q4：个人高频 AI 编程或小团队接入 `shaouai.com/token/`，是否有 3,000 元月消耗门槛？
没有。`shaouai.com/token/` **不设 3,000 元硬门槛**，覆盖从 **`¥300 - ¥1,500/月`** 的个人高频 Coding / Agent 开发档位到中大型团队及企业大宗算力需求；如果是轻量日常体验或视觉创作，亦可直接前往 `https://aiapio.com/` 按最低 ¥10 起充按量结算。

### Q5：模型价格如何核对？新用户赠额与任务失败退款规则是什么？
- **动态核价**：所有模型公开目录与实时费率可能随上游供给与渠道调整而动态变化；开发集成前请以开放平台实时估价接口 **`POST /v1/pricing-estimate`** 与控制台实际账单为准（`aiapio.com/zh-CN/pricing-changes` 免登录可查近期新增线路与调价日志）。
- **试用赠额边界**：新注册账号赠送 **`⚡0.300`** 体验额度（`¥1 ≈ ⚡1`），适用于测试轻量文本对话、少量低价出图或浏览器端动作捕捉（⚡0.1/次），不对应单条主流高清视频的完整费用。
- **失败退款机制**：异步多模态任务在提交时按整单上限预冻结，完成后按实际用量结算并退回差额；如遇上游执行失败或合规审核拦截，预冻结额度自动退回账户，无需人工申诉。**沙鸥AI · AIAPIO** 通过标准聚合路由与多渠道容灾独立提供技术服务，不作任何违背工程规律的绝对化承诺。

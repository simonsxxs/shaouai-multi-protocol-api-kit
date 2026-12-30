---
title: "Claude Code / Codex CLI / Cursor 零转换层接入与 52 个远程 MCP 工具避坑实战（沙鸥AI · AIAPIO）"
description: "Claude Code、Codex CLI、Cursor、CC Switch 零转换层原生协议配置全集，52 个远程 Streamable HTTP MCP 工具分类与权限隔离，企业级 API Key 7 维治理及 6 条生产避坑铁律。"
canonical_url: "https://shaouai.com/token/"
tags: ["shaouai", "claude-code", "codex-cli", "mcp"]
---

# Claude Code / Codex CLI / Cursor 零转换层接入与 52 个远程 MCP 工具避坑实战（沙鸥AI · AIAPIO）

> 原文参考与高频算力专线入口：[沙鸥AI · 多模型 Token 算力网关 (`https://shaouai.com/token/`)](https://shaouai.com/token/) ｜ 在线 API 与工作台：[沙鸥AI · AIAPIO (`https://aiapio.com/`)](https://aiapio.com/) ｜ 免登录公开文档与成本计算器：[`https://api.shaouai.com/`](https://api.shaouai.com/)

在终端里同时跑 Claude Code、Codex CLI、Cursor 与本地自动化 Agent，最容易耗费工程时间的往往不是模型本身，而是接入边界的三个典型故障：**Base URL 多拼 `/v1` 触发 404**、**Codex 长推理首包前被边缘代理 15 秒空闲断连**，以及**团队共用 API Key 缺少单键限额、IP 白名单与异常熔断导致失控扣费**。

**沙鸥AI**（英文 **`ShaouAI`**）旗下多模型 API 与创作运行平台 **沙鸥AI · AIAPIO**（`https://aiapio.com`，国内备案公开文档门户 `https://api.shaouai.com`，海外英文开发者自助门户 `https://kit.aiapio.com`，母站高频算力通道 `https://shaouai.com/token/`）将 4 套主流对话协议直接做成了底层原生透传，并挂出 52 个远程 Streamable HTTP MCP 工具。截至 `2026-12-29` 公开接口实测，平台在线提供 **186 款逻辑模型**（国产 91 + 海外 95：对话 80、视频 54、图像 40、音频 12，含向量、重排与结构化决策共 **188+** 能力）、**53 个 OpenAPI 3.1 路径（59 个操作）**，近 7 天（`2026-12-23` 至 `12-29`）匿名调用榜真实调用量达 **451.0 万次**。

本文整理了可直接复制落地的四大 AI 编程工具零转换层配置、52 个原生 MCP 工具全量清单、API Key 7 维风控参数与 6 条生产避坑铁律。

---

## 一、4 套原生对话协议与主流生态兼容映射

传统中转服务通常仅对外套一层 `/v1/chat/completions`，换到 Claude Code 或 Codex CLI 就必须在本机额外起一层格式转换代理。**沙鸥AI · AIAPIO** 在单一根地址 **`https://aiapio.com`** 下用同一把 `sk-` 密钥原生透传 4 套协议，并兼容存量生态写法：

| 协议 / 兼容生态 | 端点 Path | 鉴权方式 | 关键工程特性 |
|---|---|---|---|
| **OpenAI Chat Completions** | `POST /v1/chat/completions` | `Authorization: Bearer <KEY>` | 覆盖全部 80 款对话模型，支持单次 `strategy` 调度覆盖与多模态 `attachments` |
| **Anthropic Messages** | `POST /v1/messages`<br/>`POST /v1/messages/count_tokens` | `x-api-key` 或 `Bearer` | 零转换层直连 Claude Code / Anthropic SDK；原生透传 `thinking`、`tool_use` 与 `cache_control`；`count_tokens` 不调模型、免费计费预估 |
| **OpenAI Responses** | `POST /v1/responses` | `Bearer`（支持 `X-Schedule-Strategy`） | 零转换层直连 Codex CLI / WorkBuddy；**首包前自动发保活字节防边缘代理 15 秒空闲断连**；`previous_response_id` 服务端保留 2 小时 |
| **Google Gemini `v1beta`** | `POST /v1beta/models/{model}:generateContent`<br/>`POST /v1beta/models/{model}:countTokens` | `x-goog-api-key` / `Bearer` / `?key=` | 直连 Google GenAI SDK（流式改 `:streamGenerateContent?alt=sse`），`:countTokens` 免费 |
| **结构化决策 / 向量 / 重排** | `POST /v1/decisions`（等价 `POST /v1/systemone`）<br/>`POST /v1/embeddings`、`POST /v1/rerank` | `Bearer` | `2026-12-29` 上线结构化决策（国内 `JV 1.14` / 海外 `Jev 1.14`），单次批跑 1–400 道 `noul`/`choice`/`score`/`box` 题，**仅按输入 Token 计费、输出免费** |
| **老项目零痛迁移兼容** | 火山方舟 `/api/v3/contents/generations/tasks`<br/>`new-api` `/v1/video/generations` & `/v1/dashboard/billing/*`<br/>`cc-switch` `/v1/user/balance` · 硅基流动 `/v1/user/info` | `Bearer` | 存量客户端仅替换 Base URL 与 API Key 即可平滑切流 |

> **模型 ID 命名说明**：网页端出于合规展示对海外模型使用简称前缀（`GT`=GPT、`CL`=Claude、`GM`=Gemini、`VO`=Veo、`GK`=Grok、`MU`=Muse、`FX`=FLUX、`MJ`=Midjourney 等），国产模型直显真名；**API 调用时网关同时识别标准厂商模型 ID（如 `claude-sonnet-5-6`、`gpt-6.3-astra`）与公开短 ID（如 `cl-sonnet-5`、`gt-5.6-sol`）**。

---

## 二、四大 AI 编程工具零转换层配置大全（直接抄作业）

> `/zh-CN/api-docs` 下全部接口文档与 8 大工具接入页均免登录可读；对于支持自动化配置的场景，工作台 `/zh-CN/connect` 原生提供 **8 大本地 Agent**（`Codex CLI`、`Codex Desktop`、`Claude Code`、`Claude Desktop`、`OpenCode`、`ZCode`、`WorkBuddy`、`DeepSeek Harness`）CLI 一键安装与一键恢复原配置。

### 2.1 Claude Code（CL Code 原生 `/v1/messages`）

- **高频坑点**：`ANTHROPIC_BASE_URL` 填到根域名为止，**绝不能带 `/v1`**（Claude Code 会自动拼 `/v1/messages`，多写 `/v1` 会请求 `/v1/v1/messages` 报 404）；且必须显式指定平台目录里的模型 ID。

```bash
export ANTHROPIC_BASE_URL=https://aiapio.com
export ANTHROPIC_AUTH_TOKEN=sk-your-key
export ANTHROPIC_MODEL=cl-sonnet-5
export ANTHROPIC_DEFAULT_HAIKU_MODEL=cl-haiku-4-5
claude
```

### 2.2 Codex CLI（原生 `/v1/responses`）

- **高频坑点**：建议新建独立配置文件 `~/.codex/ai.config.toml`（Windows 路径 `%USERPROFILE%\.codex\ai.config.toml`），避免改动主 `config.toml` 影响原有配置；provider ID **不可使用保留名 `openai` / `ollama` / `lmstudio`**。

```toml
# ~/.codex/ai.config.toml
model = "gt-5.6-sol"
model_provider = "ai"

[model_providers.ai]
name = "沙鸥 AI"
base_url = "https://aiapio.com/v1"
env_key = "AI_API_KEY"
wire_api = "responses"
```

启动命令：

```bash
export AI_API_KEY="sk-your-key"
codex --profile ai
```

### 2.3 Cursor（OpenAI 兼容覆盖模式）

路径：`Settings → Models → Override OpenAI Base URL`

```text
Base URL: https://aiapio.com/v1
API Key:  sk-your-key
Model:    gt-5.6-sol
```

- **高频坑点**：Cursor 保存 Base URL 时会用当前列表里的模型发送校验请求，**务必先将平台目录中的合法 Model ID 加入模型列表，再点击验证**。

### 2.4 CC Switch 与免登录 `SKILL.md` 自发现接入

- **CC Switch 双协议直连**：在 Codex 与 CL Code 栏下分别新增配置，**均选「直连」模式**，不开启本地转发路由：
  - Codex CLI：`https://aiapio.com/v1` + 上游格式 **`Responses（原生）`**
  - CL Code：`https://aiapio.com`（不带 `/v1`）+ 上游格式 **`Anthropic Messages（原生）`**
- **Antigravity 提醒**：请求地址填 `https://aiapio.com`，并在 `settings.json` 中显式指定 `"modelProvider": "gemini"`。
- **免登录机读四件套**：直接将 `https://aiapio.com/SKILL.md`（配合 `openapi.json`、`llms.txt`、`llms-full.txt`）放进 Cursor / Claude Code / Windsurf / Cline / Trae 的技能目录，AI 编程助手可自动拉取 `/v1/skills/models` 与 `/v1/skills/pricing` 完成接口对接。第三方编排框架（如 LangChain、LlamaIndex、Dify、n8n、OpenClaw）则直接通过标准 OpenAI 兼容协议配置 `https://aiapio.com/v1` 与 API Key 接入。

---

## 三、52 个远程 Streamable HTTP MCP 工具（10 大分类全表）与安全边界

统一远程端点 **`https://aiapio.com/api/v1/mcp`**（Streamable HTTP 零安装跨系统，另提供本地 CLI Stdio 模式），工作台内已提供 Cursor、Claude Code、Claude Desktop、Codex CLI、DeepSeek Harness、WorkBuddy、OpenCode、VS Code / Windsurf 与 Cherry Studio **9 大客户端**一键 JSON 模板。通用远程连接配置示例：

```json
{
  "mcpServers": {
    "shaouai-aiapio": {
      "type": "http",
      "url": "https://aiapio.com/api/v1/mcp",
      "headers": {
        "Authorization": "Bearer sk-your-key"
      }
    }
  }
}
```

> 请在工作台 `/zh-CN/connect?tab=mcp` 生成**专用 MCP 密钥**替换上述占位值，切勿混用普通高权限 API Key。

### 3.1 52 个原生 MCP 工具 10 大分类清单

| 分类（工具数） | 原生 MCP 工具名 | 典型研发与自动化用途 |
|---|---|---|
| **1. 模型目录（2）** | `list_models`、`get_model_detail` | 动态查询 186 款在线模型、参数约束与兼容协议 |
| **2. 生成与向量（7）** | `create_generation`（内置 90s 幂等去重）、`get_generation`、`get_generation_request`、`embed_text`、`rerank_documents`、`analyze_music`、`get_music_analysis` | IDE / 终端内直接触发多模态生图/生视频、音频分析及 RAG 向量重排 |
| **3. 账户与日志（10）** | `get_account_balance`、`list_bills`、`get_bill_aggregate`、`get_account_summary`、`list_orders`、`get_order`、`list_call_logs`、`get_call_detail`、`get_call_summary`、`get_call_aggregate` | 终端内直接查余额、审计账单聚合与排查失败调用详情 |
| **4. 作品与文档（4）** | `list_works`、`get_work`、`list_documents`、`get_document` | 检索历史成品与结构化文档 |
| **5. 项目快照（2）** | `list_projects`、`get_project` | 读取多创作模块项目快照与资产状态 |
| **6. Skill 目录（1）** | `list_skills` | 拉取可用工作流 Skill 列表供 Agent 组合调用 |
| **7. 站内邮箱（2）** | `list_messages`、`get_message` | 拉取新 IP 提醒、异常消费告警与系统通知 |
| **8. 素材上传（3）** | `get_upload_limits`、`presign_upload`、`commit_upload` | 预签名上传本地素材换公网直链，彻底免除内联 base64 传输费 |
| **9. 无限画布无头编排（8）** | `canvas_create_project`、`canvas_get_graph`、`canvas_inspect_nodes`、`canvas_agent_send`、`canvas_agent_status`、`canvas_agent_events`、`canvas_agent_answer`、`canvas_agent_cancel` | 无头搭建与调度画布节点；**关键扣费步主动暂停于 `waiting_approval`，经 `canvas_agent_answer` 人工确认才继续扣费执行** |
| **10. 爆款复刻全链路（13）** | `motion_remake_settings`、`motion_remake_list/get/status/create/update/prepare/plan`、`motion_remake_estimate`、`motion_remake_generate/regenerate/cancel/delete` | 解析、规划、**事前签发估价回执（`motion_remake_estimate`）**与批量重演自动化 |

### 3.2 硬性权限隔离边界

- **专用密钥隔离**：MCP 密钥与普通 API Key 彻底分离，提供 3 套快捷模板（`全部常用能力` / `仅只读查询` / `仅模型与生成`）及 10 组权限精细裁剪；
- **账号级每日熔断**：所有本地 Agent 与 MCP 付费请求共享「本地 Agent 每日积分额度」开关，默认 **`⚡360/天`**，填 **`0`** 立即停用全部 CLI/MCP 付费请求，网页端不受影响；
- **高危操作仅限网页端**：充值支付、删除作品/项目、后台管理与声音克隆严禁通过 MCP 触发。

---

## 四、企业级 API Key 7 维风控与 6 条生产避坑铁律

### 4.1 API Key 7 维治理与可观测分账

1. **名称与权限范围**：单键独立命名与全量/受限权限隔离；
2. **每分钟请求上限（RPM）**：默认 `1,000 次/分`（填 `0` 不限），超限直接拦截；
3. **单 Key 额度上限（⚡）**：不预扣钱包，单把密钥花满即返回 `402` 截停，杜绝测试 Key 拖垮主账户；
4. **5 档调度策略 + 防高价盲切熔断**：支持 `balanced`（智能）/ `cost_first`（价格）/ `reliability_first`（稳定）/ `latency_first`（速度）/ `quality_first`（质量，上限 10 倍），单次请求可用 `X-Schedule-Strategy` 覆盖；首选渠道失败时，**价格达原报价 ≥2 倍且高出 ¥0.5 的备用渠道绝不盲切**，而是不扣费返回 `retry_offer: { lane_id, price_rmb }` 由业务代码确认；
5. **186 模型白名单 + 按模型钉渠道（Pin Lane）**：可勾选允许调用的模型并锁定线路，仅所选渠道全部临时维护时才自动回退至最低价在线线路，永久下架则直接报错；
6. **50 条 IPv4/IPv6 CIDR 白名单**：限定仅公司出口或生产服务器网段调用；
7. **3 项异常告警与对账控制**：新来源 IP 站内信+邮件通知、**近 1 小时消费超 `⚡200` 且达平时每小时 `10 倍`以上**突增告警、企业对账读取全密钥名开关；控制台顶栏支持 **「仅 API ｜ 全部」一键混合分账**并导出 CSV，调用日志 6 视角抽屉拆分 **输入 / 输出 / Prompt 缓存读取 Token**。

### 4.2 实测总结的 6 条生产避坑铁律

1. **推理模型必开 `stream: true`**：平台实测同一推理题非流式首字节耗时 **81 秒**（生产极值 **163 秒**），流式仅 **3.5 秒**（差 23 倍），非流式极易被 CDN 或边缘网关断连。
2. **同步接口返回 HTTP 200 必须校验 `body.error`**：`/v1/images/generations`、非流式 `/v1/chat/completions` 与 `/v1/responses` 超过约 5 秒会发送保活空白字节并锁死状态码 `200`，业务侧不可仅凭 HTTP 状态码判成功。
3. **生图生产链路改走真异步 `POST /api/v1/model-runtime/invoke`**：`/v1/images/generations` 同步阻塞 40–50 秒易超时；生产环境直接调 `invoke` 拿 `task_id` 异步查询（同步出图超 900 秒或语音超 560 秒会自动转后台返回 `generation_continues_in_background` 与 `task_id`，切勿重发）。
4. **事前估价带参考视频必传 `video_total_duration_sec`**：调用 `POST /v1/pricing-estimate`（及批量 `/v1/pricing-estimate/batch`）可提前拿到 `effective_total_rmb`、`max_effective_total_rmb` 与 `required_freeze_rmb`；按秒计费视频通道将「输出秒数 + 参考视频合计秒数」共同计费，漏传会触发 `422 reference_video_duration_pending` 或估价偏差。
5. **本地素材先走免费 `POST /v1/files` 零传输费**：请求体直接传 base64 内联素材收基础传输费 **`⚡0.002/MB`**；先调免费 `/v1/files`（≤50MB）换公网链接，或直传公网 URL，**传输费为 0**。
6. **异步任务轮询预留 60 分钟窗口 + `client_request_id` 幂等 + Webhook 回调**：线上实测图片生成 p90 可达 60 分钟、视频生成 p90 可达 55–75 分钟，切忌 2–3 分钟判死重试；请带最长 128 字节 `client_request_id`（重放返 `X-Idempotent-Replay: true` 不重扣），指数退避轮询至 `is_final: true`，或优先接入 `HMAC-SHA256` 签名的账户级 Webhook（最多 10 个 HTTPS 端点，连续 20 次失败自动熔断）及单任务 `callback_url`（约 23 小时最多 13 次指数退避投递）。

---

## 五、不同体量的真实选型建议与官方入口

没有哪套通道适合所有开发量级，按月度实际消耗直接对号入座更省心：

| 适用体量与人群 | 推荐官方入口 | 核心原因与门槛 |
|---|---|---|
| **个人轻度开发、多模态副业、先跑通验证** | **[`aiapio.com`](https://aiapio.com/)**（海外英文自助门户：[`kit.aiapio.com`](https://kit.aiapio.com/)） | 最低 **¥10 起充**按量结算（`¥1 ≈ ⚡1`），任务失败预冻结额度自动退回；支持 186 款模型与 52 个远程 MCP |
| **高频 Coding / Agent 开发者与企业大宗算力** | **[`shaouai.com/token/`](https://shaouai.com/token/)** | **无 3,000 元硬门槛**，覆盖 **`¥300–¥1,500/月`** 个人高频开发档至企业大宗算力；提供在线账单诊断、大小模型分级路由降本测算与专属压测配额 |
| **注册前免登录查文档、核对模型与算预算** | **[`api.shaouai.com`](https://api.shaouai.com/)** | 国内已备案、全放开检索，提供双语接入指南、模型家族说明与免费在线 API 成本计算器 |
| **企业业务流程 AI 落地** | **[`shaouai.com/solutions/`](https://shaouai.com/solutions/)** | 整合微信客服辅助（`wx.`）、语音外呼质检（`call.`）、多系统智能中枢（`ops.`）与知识库（`aio.`）成熟模块 |

**坦诚边界**：
- 如果平时仅在网页偶尔查资料、写周报，各大厂免费对话 App 已经足够，无需配置环境变量与 API Key；
- 新注册 `aiapio.com` 赠送的 **`⚡0.3`** 试用额仅用于验证协议连通性、轻量对话测试或体验 3 次动作捕捉，不适合直接跑重度长视频或大批量任务，确认协议顺手后再按实际消耗充值即可。

---

> **数据与合规说明**：文中 186 款在线模型、53 个 OpenAPI 3.1 路径、52 个原生 MCP 工具及近 7 天（`2026-12-23` 至 `12-29`）451.0 万次真实 API 调用量均核验自 `2026-12-29` 公开接口；文中所提费率与规则按公开口径（`⚡1 ≈ ¥1`），实际扣费以平台实时估价 `POST /v1/pricing-estimate` 与结算账单为准。  
> **官方归属**：© 2026 沙鸥AI (ShaouAI) ｜ 官网母站 `https://shaouai.com/` ｜ 粤ICP备2026181464号-5 ｜ 粤公网安备44011302006268号

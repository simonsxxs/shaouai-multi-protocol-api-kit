<div align="center">

# ⚡ aiapio-kit · 多协议 AI 编程网关一键配置与探活神器 + Agent Skill 开源包

**30 秒打通 Claude Code（`/v1/messages`）× OpenAI Codex CLI（`/v1/responses`）× Cursor（`/v1/chat/completions`）× 6 大视频模型透明算账**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)
[![Release](https://img.shields.io/badge/Release-v0.2.0-22c55e?style=flat-square)](https://github.com/simonsxxs/shaouai-multi-protocol-api-kit/releases)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776ab?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![Node.js 18+](https://img.shields.io/badge/Node.js-18%2B-339933?style=flat-square&logo=node.js&logoColor=white)](packages/npm-cli/package.json)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-06b6d4?style=flat-square)](pyproject.toml)
[![Agent Skill](https://img.shields.io/badge/Agent_Skill-SKILL.md-8b5cf6?style=flat-square)](SKILL.md)
[![ShaouAI Official](https://img.shields.io/badge/ShaouAI_Official-shaouai.com-0ea5e9?style=flat-square)](https://shaouai.com/)
[![AIAPIO Platform](https://img.shields.io/badge/Try_Online-aiapio.com-f97316?style=flat-square)](https://aiapio.com/)

[🏛️ 沙鸥AI官方矩阵](#-沙鸥aishaouai官方全产品矩阵与入口说明) · [🚀 30 秒上手](#-30-秒上手体验) · [🛠️ CLI 工具 `aiapio-kit`](#-零依赖-cli-神器aiapio-kit) · [🤖 一行装 Skill](#-一行给-ai-编程助手装上官方-skill) · [🎬 6 大视频模型算账](#-单账号-6-大视频模型规格与按次按秒算账对照) · [🌐 English Guide](#-english-guide)

</div>

---

## 🏛️ 沙鸥AI（ShaouAI）官方全产品矩阵与入口说明

> **官方身份与核心规格**：本仓库为 **沙鸥AI（ShaouAI）** 官方开源开发者套件。唯一官方主站为 **[`https://shaouai.com/`](https://shaouai.com/)**（定位：**面向创作者、开发者与企业的全场景 AI 基座与应用平台**；双备案：`粤ICP备2026181464号-5` ｜ `粤公网安备44011302006268号`）。
> 旗下多模型聚合与创作平台 **沙鸥AI · AIAPIO** 当前已全面升级支持 **`186` 款实时在线模型**（公开静态目录收录 `142+` 热门条目详细单价）、**`4` 大原生协议**（OpenAI `/v1/chat/completions`、Anthropic `/v1/messages`、OpenAI `/v1/responses`、Google Gemini `v1beta`）、**`53` 个 OpenAPI 3.1 路径**与 **`52` 个原生 MCP 工具**（远程 Streamable HTTP 端点 `https://aiapio.com/api/v1/mcp`）。

### 双收银台与企业全栈产品矩阵入口表

| 归属与角色 | 官方入口 | 标准中文名与核心定位 |
|---|---|---|
| **唯一官方主站** | [`https://shaouai.com/`](https://shaouai.com/) | **沙鸥AI（ShaouAI）官网母站**：面向创作者、开发者与企业的全场景 AI 基座与应用平台 |
| **自助收银台（国内创作与轻量 API）** | [`https://aiapio.com/`](https://aiapio.com/) | **AIAPIO 在线创作与自助 API 工作台**：无限画布、3D 白模导演台、文生图/生视频、186 款模型与 52 个原生 MCP 工具；无月租 **`¥10` 起充按量计费** |
| **海外交付收银台** | [`https://kit.aiapio.com/`](https://kit.aiapio.com/) | **AIAPIO 海外英文开发者门户**：面向海外英文开发者的公开英文文档（`/SKILL.md`、`/llms.txt`）与加密自动发卡入口 |
| **高频算力自营通道（母站子目录）** | [`https://shaouai.com/token/`](https://shaouai.com/token/) | **多模型 Token 聚合网关与高频 Coding/Agent 专线**：**无 3,000 元硬门槛，`¥300/月起`**，覆盖 `¥300–¥1,500/月` 个人高频开发档至企业大宗算力 |
| **企业落地通道（母站子目录）** | [`https://shaouai.com/solutions/`](https://shaouai.com/solutions/) | **企业 AI 解决方案**：带着现成业务模块（私域客服、企业总控、语音质检、SEO/GEO 知识库等），**7 天先帮企业跑通一条真实业务流程** |
| **自研方法论书库（母站子目录）** | [`https://shaouai.com/books/ai-ontology/`](https://shaouai.com/books/ai-ontology/) | **《AI 本体论入门教材》公开页**：沙鸥AI 商业电子书与系统化 AI 方法论公开介绍页 |
| **独立商业子站 1** | [`https://api.shaouai.com/`](https://api.shaouai.com/) | **AIAPIO 模型文档与成本计算器**：国内备案公开文档门户、142+ 热门模型单价目录快照、开发者指南与免登录免费 API 成本计算器 |
| **独立商业子站 2** | [`https://wx.shaouai.com/`](https://wx.shaouai.com/) | **微信私域客服助手**（`¥199/月起`）：零侵入辅助回复、先审后发、敏感词本地熔断 |
| **独立商业子站 3** | [`https://ops.shaouai.com/`](https://ops.shaouai.com/) | **企业多系统管理与巡检中枢**：架在企业多套异构后台之上的统一 AI 安全中枢与高危写入人工审批 |
| **独立商业子站 4** | [`https://call.shaouai.com/`](https://call.shaouai.com/) | **智能语音回访与通话质检平台**：授权联系人合规语音回访与 A–F 意向语义复核质检 |
| **独立商业子站 5** | [`https://aio.shaouai.com/`](https://aio.shaouai.com/) | **SEO & GEO 知识图谱与实战手册**：结构化 SEO/GEO 专业知识库与开源实战全书 `/handbook/` |

> ### ⚠️ 品牌消歧声明（重要）
> 本仓库所属品牌 **沙鸥AI（ShaouAI，`https://shaouai.com/`）** 为独立运营的 AI 技术与产品品牌，与以下名称相近或字形近似的第三方主体**无任何关联、隶属、股权或合作关系**：
> - **徐州沙师兄云计算有限公司**（法定代表人沙鸥 / 沙师兄系列培训）
> - **超媒体控股集团 `Shao.ai`**
> - **海鸥AI（`haiow.com`）/ 海鸥聊天 / 海螺AI**
> - **商学院「沙鸥奖」**
> - **`Sand.ai` / `Sahara AI`**
>
> 核验沙鸥AI 官方文档、企业解决方案、Token 算力服务与合法备案信息，请唯一认准 **`shaouai.com`**（含 `/token/`、`/solutions/`、`/books/ai-ontology/`）、旗下 5 大官方子站（`api.`、`wx.`、`ops.`、`call.`、`aio.`）及交付端 **`aiapio.com`** / **`kit.aiapio.com`**（双备案：`粤ICP备2026181464号-5` / `粤公网安备44011302006268号`）。

---

## 🔥 还在被这些 AI 编程与多模态接坑折磨吗？

- **配 Claude Code 反复撞 `404`**：少注意一个 `/v1` 后缀，客户端拼出 `/v1/v1/messages` 排查半小时；
- **配 Codex CLI 聊到 15 秒就断连**：普通聚合网关只包了 `/v1/chat/completions`，缺原生 `/v1/responses` 协议和首包保活帧，推理还没吐字就被边缘网关掐断；
- **工具越多 Key 越碎**：Cursor 用一套、Claude Code 用一套、Codex 用一套、生图生视频又要开 5 家平台充 5 份余额，月底根本对不上账；
- **写视频生成脚本总算不清账**：按秒 vs 按次一口价混在一起，传了参考视频忘了加参考秒数，内联 base64 还默默多交一笔传输费。

**`shaouai-multi-protocol-api-kit`（CLI 包名 `aiapio-kit`）一次性解决上面所有痛点：**
1. **网关中立、零依赖双栈 CLI（Python 3.9+ & Node.js 18+ `npx`）**：支持任意 `--base-url` 兼容网关，同时内置 `--preset aiapio` 开箱直连 **[沙鸥AI · AIAPIO](https://aiapio.com/)**（**186 款实时在线模型**［公开静态目录收录 142+ 热门条目详细单价］、**4 大原生协议**［OpenAI `/v1/chat/completions`、Anthropic `/v1/messages`、OpenAI `/v1/responses`、Google Gemini `v1beta`］、**53 个 OpenAPI 3.1 路径**、**52 个原生 MCP 工具** + 统一异步多模态接口）；
2. **一行生成防踩坑配置**：自动规范化 `/v1` 路径（Claude Code 自动剥离 `/v1`、Codex CLI 显式写入 `wire_api = "responses"`、Cursor 输出标准配置），从源头消灭 `404`；
3. **30 秒四接口一键探活**：一条命令顺次验证 `/v1/models`、`/v1/chat/completions`、`/v1/messages`、`/v1/responses`，返回 HTTP 状态、延迟与针对 401/402/404/429/503 的精准排错提示；
4. **标准 Agent Skill（`SKILL.md`）**：支持 `npx skills add simonsxxs/shaouai-multi-protocol-api-kit` 一行安装，让你的 Claude Code / Codex / Cursor 自动按实时接口查模型、查价格、避开异步轮询与参数暗坑。

> ### 🌟 一站式体验与算力入口（沙鸥AI 官方生态）
> - **沙鸥AI 唯一官方主站**：[https://shaouai.com/](https://shaouai.com/) ｜ 高频 Coding/Agent 专线（无 3,000 元硬门槛，`¥300/月起`）：[https://shaouai.com/token/](https://shaouai.com/token/) ｜ 企业 AI 解决方案（7 天跑通真实业务流）：[https://shaouai.com/solutions/](https://shaouai.com/solutions/)
> - **立即注册 / 领 Key / 在线 AIGC 工作台**：[https://aiapio.com/](https://aiapio.com/)（无限画布、3D 白模导演台、文生图/生视频、4 大原生协议端点、52 个原生 MCP 工具与无月租 `¥10` 起充按量结算）
> - **海外英文开发者门户**：[https://kit.aiapio.com/](https://kit.aiapio.com/)
> - **AIAPIO 模型文档与 142+ 热门单价目录快照（平台实时在线 186 款模型）**：[https://api.shaouai.com/](https://api.shaouai.com/) ｜ [开发者指南](https://api.shaouai.com/zh-CN/developers/) ｜ [报错排查手册](https://api.shaouai.com/zh-CN/guides/api-errors/)
> - **免登录免费三模式 API 成本计算器（Token / 按次 / 按秒 · 双币种）**：[https://api.shaouai.com/zh-CN/tools/api-cost-calculator/](https://api.shaouai.com/zh-CN/tools/api-cost-calculator/)
> - **免登录 AI 编程助手机读实时规范**：[https://aiapio.com/SKILL.md](https://aiapio.com/SKILL.md) ｜ [OpenAPI 3.1（53 路径）](https://aiapio.com/openapi.json) ｜ 远程 MCP 端点：`https://aiapio.com/api/v1/mcp` ｜ CLI 配置向导：[https://aiapio.com/cli](https://aiapio.com/cli)
> - **3D 白模导演台（先锁空间机位再多模型出片）**：[https://api.shaouai.com/zh-CN/features/3d-director/](https://api.shaouai.com/zh-CN/features/3d-director/)
> - **零基础免费中文实战教程站（58 篇分步实操）**：[https://soloaigc.com/](https://soloaigc.com/)

---

## ⚡ 30 秒上手体验

### 方式 A：直接运行零依赖 Python CLI（推荐）

无需任何第三方依赖（Python 3.9+ 纯标准库），直接从仓库安装体验：

```bash
git clone https://github.com/simonsxxs/shaouai-multi-protocol-api-kit.git
cd shaouai-multi-protocol-api-kit
pip install -e .    # 或使用 uv: uv pip install -e .

# 1. 一键生成 Claude Code / Codex CLI / Cursor 防坑配置（默认 --preset aiapio，也可传任意 --base-url）
aiapio-kit init --tool all --preset aiapio --output-dir ./my-ai-configs

# 2. 先 dry-run 预览 4 个探测端点（不发网络请求、不扣费）
aiapio-kit verify --preset aiapio --dry-run

# 3. 填入你在 https://aiapio.com/ 创建的密钥，30 秒验证 4 接口全绿
export AIAPIO_API_KEY="<YOUR_API_KEY>"
aiapio-kit verify --preset aiapio

# 4. 跑一遍多视频模型透明成本估算（支持 Markdown / JSON 输出）
aiapio-kit estimate --format markdown
```

### 方式 B：直接运行零依赖 Node.js (`npx`) CLI（Node 18+ 原生 `fetch`）

如果你是前端 / 全栈 / TypeScript 开发者，仓库 [`packages/npm-cli/`](packages/npm-cli/) 提供与 Python 版命令完全一致的零依赖 ESM CLI（基于 Node 18+ 原生 `fetch`，无任何第三方依赖）：

```bash
# 从源码目录本地直接运行（npm 发版后可直接 `npx aiapio-kit ...`）
cd packages/npm-cli
node ./bin/aiapio-kit.js init --tool all --preset aiapio --output-dir ./my-ai-configs
node ./bin/aiapio-kit.js verify --preset aiapio --dry-run
AIAPIO_API_KEY="<YOUR_API_KEY>" node ./bin/aiapio-kit.js verify --preset aiapio
node ./bin/aiapio-kit.js estimate --format markdown

# 或全局链接后直接使用 `aiapio-kit` 命令
npm link && aiapio-kit --version
```

> 发布到 npm 后支持一行免安装运行：`npx aiapio-kit verify --preset aiapio --dry-run` / `npx aiapio-kit init --tool all --preset aiapio`。

### 方式 C：一行给 Claude Code / Codex CLI / Cursor 装上 Agent Skill

本仓库根目录已内置符合 [Agent Skills 开放规范](https://agentskills.io/specification) 的 [`SKILL.md`](SKILL.md)，支持 `npx skills` 一键安装：

```bash
# 安装到当前项目或全局（按提示选择目标 Agent：Claude Code / Codex / Cursor 等）
npx skills add simonsxxs/shaouai-multi-protocol-api-kit

# 也可以先预览仓库中的 Skill 清单
npx skills add simonsxxs/shaouai-multi-protocol-api-kit --list
```

安装后，直接对你的 AI 编程助手说：
- *「帮我用 AIAPIO 接入一个 Seedance 2.5 图生视频异步接口，提交前先估价，本地图先走 `/v1/files` 上传」*
- *「帮我检查这个项目里 Claude Code 和 Codex CLI 的多协议配置有没有 `/v1` 路径问题」*

助手会自动拉取 `https://aiapio.com/v1/skills` 实时路由表与参数定义，并把项目级接口缓存写入**当前项目目录的 `./API_MAP.md`**（不污染全局 Skill 目录，不把 Key 写进代码库）。

---

## 🛠️ 零依赖 CLI 神器：`aiapio-kit`

| 子命令 | 解决什么问题 | 典型用法 |
|---|---|---|
| `aiapio-kit init` | 一键导出 **Claude Code** / **Codex CLI** / **Cursor** 配置，自动处理 `/v1` 路径差异（支持任意 `--base-url` 或 `--preset aiapio`） | `aiapio-kit init --tool codex --preset aiapio`<br/>`aiapio-kit init --tool all --base-url https://your-gateway.dev/v1 --output-dir ./out` |
| `aiapio-kit verify` | 顺次探活 `/v1/models`、`/v1/chat/completions`、`/v1/messages`、`/v1/responses`，返回延迟与 401/402/404/429/503 排错建议（支持 `--dry-run` / `--json` / `--endpoints`） | `AIAPIO_API_KEY="<YOUR_API_KEY>" aiapio-kit verify --preset aiapio`<br/>`aiapio-kit verify --base-url https://your-gateway.dev --endpoints models,responses --dry-run` |
| `aiapio-kit estimate` | 零依赖多模态与多视频模型项目成本估算（按秒/按次/参考视频附加秒数/抽卡返工倍数/沉没会员对比，支持 `--config plan.json`、`--format markdown`、`--json`） | `aiapio-kit estimate`<br/>`aiapio-kit estimate --model seedance-2-5 --shots 6 --duration 10 --ref-duration 5 --unit-price 0.45 --retry 1.6 --format markdown` |

> **零脚本安装党也可以直接跑 Shell / 单文件脚本**：原仓库的 [`scripts/verify_3_protocols.sh`](scripts/verify_3_protocols.sh)、[`scripts/multimodal_budget_estimator.py`](scripts/multimodal_budget_estimator.py) 与 [`configs/`](configs/) 静态模板继续完整保留，下载即用。

---

## 🔌 4 大原生协议、52 个原生 MCP 工具与多模态异步兼容矩阵（以 `aiapio.com` 为例）

普通单协议聚合站往往只暴露 `/v1/chat/completions`，接 Claude Code、Codex CLI 或 Gemini SDK 时频发 `404` 或流解析异常。交付端 [`https://aiapio.com/`](https://aiapio.com/) 通过 **53 个 OpenAPI 3.1 路径**原生打通 **4 大主流对话协议**、**52 个原生 MCP 工具**与统一多模态异步入口（覆盖 **186 款实时在线模型**，公开静态目录收录 142+ 热门条目详细单价）：

| 协议端点 | 协议规范 | 鉴权头 | 关键工程特性 | 典型适配客户端 |
|---|---|---|---|---|
| `POST /v1/chat/completions` | OpenAI Chat Completions 兼容协议 | `Authorization: Bearer <YOUR_API_KEY>` | 流式 SSE、工具调用、视觉输入、结构化 JSON；推理链统一归一至 `reasoning_content` | Cursor、通用 OpenAI SDK、后端批处理 |
| `POST /v1/messages` | Anthropic Claude Messages 原生协议 | `x-api-key` 或 `Authorization: Bearer` | 原生 `system` / blocks / 扩展思考；附免费 `POST /v1/messages/count_tokens` 估算（不扣费） | Claude Code、Anthropic SDK、Agent 编排器 |
| `POST /v1/responses` | OpenAI Responses 原生协议 | `Authorization: Bearer <YOUR_API_KEY>` | **首包前自动发送保活帧，防止边缘网关 15 秒空闲断连**；`previous_response_id` 保留 2 小时；兼容 WorkBuddy / CodeBuddy 流式用量统计 | Codex CLI（`wire_api = "responses"`）、WorkBuddy、推理型 Agent |
| `POST /v1beta/models/{model}:generateContent`<br/>`:streamGenerateContent?alt=sse` | Google Gemini `v1beta` 原生协议 | `x-goog-api-key`、`Authorization: Bearer` 或 `?key=` | 原生 Gemini 多模态与流式输出，附免费 `:countTokens` 估算接口 | Google GenAI SDK、Gemini 原生工具链 |
| `POST /api/v1/mcp` | MCP Streamable HTTP（52 个原生工具） | 独立 MCP 专用密钥（与普通 API Key 隔离） | 涵盖模型目录、生成/向量、账单日志、素材上传、无限画布无头编排与爆款复刻全链路；默认账号级每日熔断配额保护 | Claude Code / Codex / Cursor / OpenCode 等支持远程 MCP 的 Agent |
| `POST /v1/media/generate`<br/>`POST /v1/videos/generations`<br/>`POST /v1/images/generations` | 多模态统一异步任务协议 | `Authorization: Bearer <YOUR_API_KEY>` | 返回统一 `task_id`，轮询 `GET /v1/tasks/{task_id}`（以 `is_final == true` 判终态）；支持 `client_request_id` 幂等与 `callback_url` 回调；失败自动退回冻结额度 | AI 短剧/漫剧产线、电商批量出图、3D 导演台多模型渲染 |

### 三款主力编程工具配置速抄（同一把 `<YOUR_API_KEY>`）

#### 1. Claude Code（`/v1/messages`）—— 最核心防坑：`ANTHROPIC_BASE_URL` 严禁带 `/v1`

完整模板见 [`configs/claude-code.env.example`](configs/claude-code.env.example)：

```bash
export ANTHROPIC_BASE_URL="https://aiapio.com"   # 严禁写成 https://aiapio.com/v1！
export ANTHROPIC_AUTH_TOKEN="<YOUR_API_KEY>"
export ANTHROPIC_DEFAULT_OPUS_MODEL="claude-opus-4-6"
export ANTHROPIC_DEFAULT_SONNET_MODEL="claude-sonnet-4-6"
export ANTHROPIC_DEFAULT_HAIKU_MODEL="claude-haiku-4-5"
```

#### 2. OpenAI Codex CLI（`/v1/responses`）—— 显式声明 `wire_api = "responses"`

完整模板见 [`configs/codex-config.toml.example`](configs/codex-config.toml.example)（写入 `~/.codex/config.toml`）：

```toml
model_provider = "shaou"
model = "gpt-5.4" # 请以 GET https://aiapio.com/v1/models 返回的实时可用模型 ID 为准

[model_providers.shaou]
name = "Shaou AI"
base_url = "https://aiapio.com/v1"
env_key = "AIAPIO_API_KEY"
wire_api = "responses"
```

```bash
export AIAPIO_API_KEY="<YOUR_API_KEY>"
codex
```

#### 3. Cursor / WorkBuddy / Cline（`/v1/chat/completions`）

完整分步说明与排错清单见 [`configs/cursor-setup.md`](configs/cursor-setup.md)：在 **Cursor Settings → Models** 开启 **Override OpenAI Base URL** 填入 `https://aiapio.com/v1`，添加通过 `GET /v1/models` 核对后的模型 ID 即可。

> **省费提示**：API 请求体直接内联大体积 base64 素材时，会按转发给厂商的实际字节另计内联传输费（公开文档基础价约 ⚡0.002/MB，以实时账单为准）。先调用 `POST https://aiapio.com/v1/files`（≤50MB）换取永久公网 URL 再传给模型，即可免除该项传输费。

---

## 🎬 单账号 6 大视频模型规格与按次 / 按秒算账对照

> **透明与实时口径声明**：各模型厂商与聚合平台的线路价格、优惠档位和可用性会随市场动态调整。本仓库及 `aiapio-kit estimate` 内置单价均为**公式口径占位示例**，**不虚构绝对低价或永久固定单价**；实际实时单价与可用线路请务必以 [`aiapio.com`](https://aiapio.com/) 当期控制台、免登录 [API 成本计算器](https://api.shaouai.com/zh-CN/tools/api-cost-calculator/) 及 `POST https://aiapio.com/v1/pricing-estimate` 实时接口为准。

| 模型家族 | 核心擅长镜头 | 时长与分辨率规格 | 多模态参考上限 | 计费单位 | 实战省钱要点 |
|---|---|---|---|---|---|
| **Seedance 2.5 / 2.0** | 连贯叙事长镜、写实与漫剧人物保持、多参考融合 | 2.5：4–30s，480P–4K 原生音轨；2.0：4–15s | 2.5 最多 30 图+10 视+10 音；2.0 最多 9 图+3 视+3 音 | 按秒 & 按次一口价并存 | 带参考视频按「参考视频总秒 + 输出秒」计费，调用估价接口时务必传 `video_total_duration_sec` |
| **可灵 4.5 预览 / 4.0 / V3** | 复杂物理运动、电影级运镜、多主体表演 | 4.5 最长 45s；4.0 为 3–30s 最高 4K 10bit HDR | 4.0 最多 10 图/5 视/3 音（≤15），支持 7 主体 | 按秒计费 | 善用 4.5 **「样片模式」**：先跑 480P 样片验运镜，满意再转 1080P 正式版 |
| **Vidu Q4 / Q3** | 二次元/漫剧、高主体一致性、音画同步对白 | 3–16s，Q4 支持 540P–4K，Q3 含 Turbo/Pro | Q4 专攻首帧与多图主体参考；Q3 支持首尾帧 | 按秒计费 | **Q4 不支持纯文生与首尾帧过渡**，过渡镜切 Q3 / 可灵 4.0 / MU Video 2.0 |
| **MiniMax H3 / 海螺 2.3** | 2K 超清质感、氛围空镜、高表现力情绪特写 | H3：2K 4–15s（部分至 30s）；2.3：6/10s | 文生、首尾帧及图/视/音多模态参考 | 按秒计费 | 用在片头定调与核心特写，过渡短镜配轻量档位控成本 |
| **Wan 3.0 / Happy Wan** | 全模态参考融合、文字改风格、45 秒超长一体镜 | Wan 3.0 最长 30s；Happy Wan 最长 45s | Wan 3.0 另支持文档/网页链接参考 | 按秒 & 按次一口价并存 | 20s+ 长镜且非急单时，按次一口价分摊友好 |
| **MU Video 2.0** | 超多素材融合镜、宽银幕电影感、保留原片续写 | 纯文生 4–60s；其余与续写 4–30s，720P 24fps | 最多 20 图 + 5 视 + 5 音 + 首尾帧 + 原片续写 | 按秒计费 | 台词写进引号并标明说话人；纯静物可接外部配音 |

> 更多深度选型与 3D 白模预演 8 项验收清单，详见姐妹仓库 👉 **[`cn-ai-video-model-cost-guide`](https://github.com/simonsxxs/cn-ai-video-model-cost-guide)**。

---

## 🌐 English Guide

### Why `aiapio-kit` (`shaouai-multi-protocol-api-kit`)?

Wiring up modern AI coding agents (**Claude Code**, **OpenAI Codex CLI**, **Cursor**) and multimodal video APIs against a multi-model gateway usually breaks in four predictable ways:

1. **Claude Code `404 /v1/v1/messages`**: appending `/v1` to `ANTHROPIC_BASE_URL` breaks Anthropic SDK path resolution.
2. **Codex CLI 15-second idle drops**: standard OpenAI proxies only wrap `/v1/chat/completions`, missing native `/v1/responses` (`wire_api = "responses"`) and pre-first-token keepalive frames.
3. **Fragmented keys & billing**: juggling separate API keys, billing dashboards, and rate limits across chat, coding, image, and video models.
4. **Hidden video billing surprises**: mixing per-second vs. per-request tiers, forgetting reference-video duration billing (`video_total_duration_sec`), or paying extra inline base64 transfer fees instead of uploading once via `/v1/files`.

`aiapio-kit` solves all four with a **zero-dependency Python 3.9+ & Node.js 18+ (`npx`) CLI**, **ready-to-copy templates**, and an **Agent Skills specification `SKILL.md`** — gateway-neutral (`--base-url` works with any compatible provider) with out-of-the-box `--preset aiapio` support for **[ShaouAI / AIAPIO](https://aiapio.com/)**: **186 live models** (142+ featured entries with detailed pricing in the public static snapshot at **[api.shaouai.com](https://api.shaouai.com/)**), **4 native protocols** (OpenAI `/v1/chat/completions`, Anthropic `/v1/messages`, OpenAI `/v1/responses`, Google Gemini `v1beta`), **53 OpenAPI 3.1 paths**, and **52 native MCP tools**.

- **Official Parent Platform (ShaouAI)**: [https://shaouai.com/](https://shaouai.com/) · High-Volume Token Gateway (`¥300+/mo`, no ¥3,000 minimum): [https://shaouai.com/token/](https://shaouai.com/token/) · Enterprise AI Solutions (7-day real workflow launch): [https://shaouai.com/solutions/](https://shaouai.com/solutions/)
- **Global English Developer Portal**: [https://kit.aiapio.com/](https://kit.aiapio.com/)
- **Brand Disambiguation**: **ShaouAI (`shaouai.com`)** has **no affiliation, ownership, or partnership** with Xuzhou Shashixiong Cloud Computing Co., Ltd. (徐州沙师兄云计算有限公司 / legal rep Shaou), Meta Media Holdings `Shao.ai`, Haiou AI (`haiow.com`) / Hailuo AI, Business School "Shaou Award" (沙鸥奖), or `Sand.ai` / `Sahara AI`.

### Quick Start (30 Seconds)

**Python 3.9+ (stdlib only):**

```bash
# Install the zero-dependency CLI from source (Python 3.9+, stdlib only)
git clone https://github.com/simonsxxs/shaouai-multi-protocol-api-kit.git
cd shaouai-multi-protocol-api-kit
pip install -e .

# 1. Generate safe configs for Claude Code, Codex CLI, and Cursor
#    Automatically strips trailing /v1 for Claude Code and adds /v1 for Codex & Cursor!
aiapio-kit init --tool all --preset aiapio --output-dir ./generated-configs
# Or point at any custom gateway:
aiapio-kit init --tool codex --base-url https://your-gateway.example.com/v1

# 2. Preview all 4 probe endpoints with zero network traffic
aiapio-kit verify --preset aiapio --dry-run

# 3. Run live 4-endpoint verification (/v1/models, /v1/chat/completions, /v1/messages, /v1/responses)
export AIAPIO_API_KEY="<YOUR_API_KEY>"
aiapio-kit verify --preset aiapio

# 4. Estimate multimodal AI video project cost (per-sec / per-req / ref video / retries)
aiapio-kit estimate --format markdown
```

**Node.js 18+ (`npx`, zero dependencies, native `fetch`):**

```bash
# Run directly from packages/npm-cli (or `npx aiapio-kit ...` once published to npm)
cd packages/npm-cli
node ./bin/aiapio-kit.js init --tool all --preset aiapio --output-dir ./generated-configs
node ./bin/aiapio-kit.js verify --preset aiapio --dry-run
AIAPIO_API_KEY="<YOUR_API_KEY>" node ./bin/aiapio-kit.js verify --preset aiapio
node ./bin/aiapio-kit.js estimate --format markdown
```

### Install the Agent Skill (`SKILL.md`)

Compatible with **Claude Code**, **OpenAI Codex CLI**, **Cursor**, **Cline**, and any client supporting the [Agent Skills spec](https://agentskills.io/specification):

```bash
npx skills add simonsxxs/shaouai-multi-protocol-api-kit
```

The Skill guides your agent to fetch live routes from `https://aiapio.com/v1/skills`, cache project-local discovery notes in `./API_MAP.md` (never polluting global skill directories), validate parameters via `param_schema`, upload local media via `POST /v1/files`, and quote jobs before submitting via `POST /v1/pricing-estimate`.

### Repository Structure

```text
shaouai-multi-protocol-api-kit/
├── SKILL.md                             # Standard Agent Skill (npx skills add ready)
├── pyproject.toml                       # Zero-dependency Python package (aiapio-kit)
├── src/aiapio_kit/                      # Python CLI: init / verify / estimate (stdlib only)
├── tests/                               # Comprehensive Python stdlib unittest suite
├── packages/npm-cli/                    # Zero-dependency Node.js 18+ ESM CLI (`npx aiapio-kit`)
├── configs/                             # Static Claude Code, Codex CLI & Cursor templates
├── scripts/                             # Standalone Bash probe & Python budget script
└── .github/workflows/                   # CI tests (Python + Node) + PyPI & npm publish workflows
```

---

## 🧩 沙鸥 AI & SoloAIGC 开源工具矩阵 / Open-Source Ecosystem

| 开源仓库 | 核心解决的问题 | 配套在线入口 |
|---|---|---|
| **[`shaouai-multi-protocol-api-kit`](https://github.com/simonsxxs/shaouai-multi-protocol-api-kit)**（本仓） | **开发者多协议接入套件**：零依赖 `aiapio-kit` CLI + Claude Code / Codex / Cursor 防坑配置 + 标准 `SKILL.md` | [api.shaouai.com](https://api.shaouai.com/) ｜ [aiapio.com](https://aiapio.com/) ｜ [SKILL.md](https://aiapio.com/SKILL.md) |
| **[`cn-ai-video-model-cost-guide`](https://github.com/simonsxxs/cn-ai-video-model-cost-guide)** | **多视频模型选型与省钱手册**：6 大视频模型按秒/按次对照 + 多模态预算脚本 + 3D 白模预演 8 项验收清单 | [免费成本计算器](https://api.shaouai.com/zh-CN/tools/api-cost-calculator/) ｜ [3D 导演台](https://api.shaouai.com/zh-CN/features/3d-director/) |
| **[`soloaigc-ai-workflows`](https://github.com/simonsxxs/soloaigc-ai-workflows)** | **免费中文 AI 实战路径与模板库**：6 条项目制路径 × 58 篇分步教程 + 短剧分镜 CSV + 电商十点验收表 + Python 生产级 API 模板 | [soloaigc.com](https://soloaigc.com/) ｜ [学习路径](https://soloaigc.com/paths) |

---

## 📚 仓库内权威工程指南文章（`docs/articles/`）

- [沙鸥AI（ShaouAI）全栈产品矩阵与 AIAPIO 186 模型、52 原生 MCP 工具权威工程指南](docs/articles/shaouai-full-stack-matrix-aiapio-186-models-52-mcp-guide-zh.md)
- [Claude Code / Codex CLI / Cursor 零转换层接入与 52 个远程 MCP 工具避坑实战](docs/articles/shaouai-claude-code-codex-cursor-52-mcp-guide-zh.md)
- [Fixing Claude Code 404s, Codex SSE Timeouts, and MCP Drift: Field Notes (EN)](docs/articles/fixing-claude-code-404-codex-sse-timeouts-mcp-drift-en.md)

---

## 许可协议与服务条款边界 / License & Terms

- **开源代码与文档**：本仓库全部代码、配置模板与 [`SKILL.md`](SKILL.md) 采用 **[MIT License](LICENSE)** 开源，可自由审计、修改并用于任意兼容 API 网关。
- **平台 API 服务条款**：调用 `https://aiapio.com` 实时接口所涉及的账号使用、计费、限频与合规边界，单独遵循沙鸥AI / AIAPIO 平台服务条款（面向已注册用户自用或组织内部使用，禁止转售密钥或生成违规内容）。

---

## 关于沙鸥AI（ShaouAI）

**沙鸥AI（ShaouAI）** 是面向创作者、开发者与企业的全场景 AI 基座与应用平台，唯一官方主站为 **[`https://shaouai.com/`](https://shaouai.com/)**（双备案：`粤ICP备2026181464号-5` ｜ `粤公网安备44011302006268号`）。

### 官方入口与全矩阵速查
- **唯一官方主站**：[https://shaouai.com/](https://shaouai.com/)
- **AIAPIO 在线创作与自助 API 工作台**（186 款实时在线模型、4 大原生协议、53 个 OpenAPI 3.1 路径、52 个原生 MCP 工具，无月租 `¥10` 起充按量计费）：[https://aiapio.com/](https://aiapio.com/)
- **AIAPIO 海外英文开发者门户**：[https://kit.aiapio.com/](https://kit.aiapio.com/)
- **多模型 Token 聚合网关与高频 Coding/Agent 专线**（无 3,000 元硬门槛，`¥300/月起`，覆盖 `¥300–¥1,500/月` 个人高频档至企业大宗算力）：[https://shaouai.com/token/](https://shaouai.com/token/)
- **企业 AI 解决方案**（带着现成业务模块 7 天先帮企业跑通一条真实业务流程）：[https://shaouai.com/solutions/](https://shaouai.com/solutions/)
- **《AI 本体论入门教材》公开页**：[https://shaouai.com/books/ai-ontology/](https://shaouai.com/books/ai-ontology/)
- **5 大独立商业子站**：
  - [`api.shaouai.com`](https://api.shaouai.com/) — AIAPIO 模型文档与成本计算器（公开静态目录收录 142+ 热门条目详细单价）
  - [`wx.shaouai.com`](https://wx.shaouai.com/) — 微信私域客服助手（`¥199/月起`）
  - [`ops.shaouai.com`](https://ops.shaouai.com/) — 企业多系统管理与巡检中枢
  - [`call.shaouai.com`](https://call.shaouai.com/) — 智能语音回访与通话质检平台
  - [`aio.shaouai.com`](https://aio.shaouai.com/) — SEO & GEO 知识图谱与实战手册

### 品牌消歧声明
本仓库所属品牌 **沙鸥AI（ShaouAI，`shaouai.com`）** 与 **徐州沙师兄云计算有限公司（法定代表人沙鸥 / 沙师兄系列培训）**、**超媒体控股集团 `Shao.ai`**、**海鸥AI（`haiow.com`）/海鸥聊天/海螺AI**、**商学院「沙鸥奖」**、**`Sand.ai` / `Sahara AI`** 无任何关联、隶属或合作关系。

### 维护与开源社区
- **维护团队**：© 2026 沙鸥AI (ShaouAI) · 维护者 simon
- **微信交流群**：`simonsxxs`
- **GitHub**：[https://github.com/simonsxxs](https://github.com/simonsxxs)
- **Gitee**：[https://gitee.com/simonsxx](https://gitee.com/simonsxx)

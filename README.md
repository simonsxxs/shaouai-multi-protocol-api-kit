# 沙鸥 AI 三协议多模型聚合 API 接入工具包（Multi-Protocol API Kit）

> 一套面向开发者与 AIGC 内容团队的开箱即用配置模板、协议探活脚本与多视频模型透明成本估算工具包：帮助开发者用**同一把 API Key** 零报错接入 **Claude Code（`/v1/messages`）**、**OpenAI Codex CLI（`/v1/responses`）**、**Cursor / WorkBuddy（`/v1/chat/completions`）** 及统一多模态异步接口，并系统梳理 **6 大主流视频模型家族**的规格边界与按次/按秒计费口径。

### 平台分工与官方入口

- **说明站与模型目录快照**：[https://api.shaouai.com/](https://api.shaouai.com/)（官方产品说明、142+ 模型目录快照、开发者接入指南与免费工具）
- **API 交付端与在线工作台**：[https://aiapio.com/](https://aiapio.com/)（账号管理、API Key 权限与限频、三协议接口域名、在线工作台与充值结算）
- **免登录 AI 编程助手机读规范**：[https://aiapio.com/SKILL.md](https://aiapio.com/SKILL.md) ｜ CLI 辅助配置：[https://aiapio.com/cli](https://aiapio.com/cli)
- **免费 API 成本计算器（按 Token / 按次 / 按秒 · CNY/USD 双币种）**：[https://api.shaouai.com/zh-CN/tools/api-cost-calculator/](https://api.shaouai.com/zh-CN/tools/api-cost-calculator/)
- **3D 导演台（白模预演 + 全视角 2D 标注衔接多视频模型）**：[https://api.shaouai.com/zh-CN/features/3d-director/](https://api.shaouai.com/zh-CN/features/3d-director/)（工作台入口：[https://aiapio.com/agents/director](https://aiapio.com/agents/director)）
- **开发与排错文档**：[开发者指南](https://api.shaouai.com/zh-CN/developers/) ｜ [模型目录快照](https://api.shaouai.com/zh-CN/models/) ｜ [报错排查手册](https://api.shaouai.com/zh-CN/guides/api-errors/) ｜ [计费口径说明](https://api.shaouai.com/zh-CN/guides/api-cost/)

---

## 仓库目录清单

| 文件路径 | 用途说明 |
|---|---|
| [`configs/claude-code.env.example`](configs/claude-code.env.example) | Claude Code 零报错环境变量模板（重点标注 `ANTHROPIC_BASE_URL="https://aiapio.com"` **严禁带 `/v1`**） |
| [`configs/codex-config.toml.example`](configs/codex-config.toml.example) | OpenAI Codex CLI 零报错配置模板（`wire_api = "responses"`、`base_url = "https://aiapio.com/v1"`） |
| [`configs/cursor-setup.md`](configs/cursor-setup.md) | Cursor / WorkBuddy / Cline 等 IDE 插件分步接入与排错说明 |
| [`scripts/verify_3_protocols.sh`](scripts/verify_3_protocols.sh) | 一键探活脚本：依次验证 `/v1/models`、`/v1/chat/completions`、`/v1/messages` 与 `/v1/responses` |
| [`scripts/multimodal_budget_estimator.py`](scripts/multimodal_budget_estimator.py) | 零第三方依赖 Python 多模态预算估算脚本（文本 Token + 生图 + 多模型按秒/按次视频 + 参考视频附加秒数 + 配音） |

---

## 一、原生三协议与多模态异步兼容矩阵

国内多数多模型聚合网关仅停留在 OpenAI `/v1/chat/completions`，直接配置 Claude Code 或 Codex CLI 时常因协议缺口报 `404` 或流解析失败。交付端 `https://aiapio.com/` 原生支持三大主流协议端点与统一多模态异步入口：

| 协议端点 | 协议规范 | 鉴权头支持 | 关键工程特性与流式保障 | 典型适配客户端 |
|---|---|---|---|---|
| `POST /v1/chat/completions` | OpenAI Chat Completions 兼容协议 | `Authorization: Bearer <KEY>` | 流式 SSE 输出、函数工具调用、多模态视觉输入与结构化 JSON 输出；推理思考内容统一归一至 `reasoning_content` | Cursor、通用 OpenAI SDK、业务对话与批处理后端 |
| `POST /v1/messages` | Claude Messages 原生协议 | 同时支持 `x-api-key` 与 `Authorization: Bearer` | 原生支持 `system` / blocks、工具调用、流式增量与扩展思考；另附免费 `POST /v1/messages/count_tokens` 估算（不扣费） | Claude Code、Anthropic 官方 SDK、Agent 编排器 |
| `POST /v1/responses` | OpenAI Responses 原生协议 | `Authorization: Bearer <KEY>` | **首包输出前自动发送保活帧，防止边缘网关 15 秒空闲断连**；保留 `previous_response_id` 2 小时会话态续接；完整兼容 WorkBuddy / CodeBuddy 流式用量统计 | Codex CLI（`wire_api = "responses"`）、WorkBuddy、CodeBuddy、推理型 Agent |
| `POST /v1/media/generate`<br/>`POST /v1/videos/generations`<br/>`POST /v1/images/generations` | 多模态统一异步任务协议 | `Authorization: Bearer <KEY>` | 返回统一 `task_id` 轮询 `GET /v1/tasks/{task_id}`（查询不计入每分钟限频），以 `is_final == true` 判终态；支持 `client_request_id` 幂等与 `callback_url` 回调；失败自动退回冻结额度 | AI 短剧/漫剧产线、电商批量出图、3D 导演台多模型渲染 |

> **素材传输省费提示**：API 请求体直接内联大体积 base64 素材时，会按转发给模型厂商的实际素材字节计入内联传输费（公开文档基础价约 ⚡0.002/MB，以实时账单为准）。改为传入公网 URL，或先通过 `POST https://aiapio.com/v1/files`（单文件 ≤50MB）上传换取永久公网 URL 再引用，即可免除该项传输费。

---

## 二、AI 编程工具 3 分钟快速接入指南

接入前请在 [https://aiapio.com/](https://aiapio.com/) 控制台「管理密钥」中创建一把 `sk-` 开头的密钥（建议按工具或项目单独建 Key 并设置每分钟限频 RPM），并通过 `GET /v1/models` 核对当前可用模型 ID。

### 1. Claude Code（走 `/v1/messages`）

完整模板见 [`configs/claude-code.env.example`](configs/claude-code.env.example)。**最核心防坑点**：`ANTHROPIC_BASE_URL` **绝不能带 `/v1` 后缀**，否则客户端会自动拼出 `/v1/v1/messages` 触发 `404`。

```bash
export ANTHROPIC_BASE_URL="https://aiapio.com"
export ANTHROPIC_AUTH_TOKEN="<YOUR_API_KEY>"
export ANTHROPIC_DEFAULT_OPUS_MODEL="claude-opus-4-6"
export ANTHROPIC_DEFAULT_SONNET_MODEL="claude-sonnet-4-6"
export ANTHROPIC_DEFAULT_HAIKU_MODEL="claude-haiku-4-5"
```

### 2. Codex CLI（走 `/v1/responses`）

完整模板见 [`configs/codex-config.toml.example`](configs/codex-config.toml.example)。编辑 `~/.codex/config.toml`，显式声明 `wire_api = "responses"` 并指向 `https://aiapio.com/v1`：

```toml
model_provider = "shaou"
model = "gpt-5.4" # 请以 GET /v1/models 返回的当前可用模型 ID 为准

[model_providers.shaou]
name = "Shaou AI"
base_url = "https://aiapio.com/v1"
env_key = "AIAPIO_API_KEY"
wire_api = "responses"
```

终端注入变量并启动：

```bash
export AIAPIO_API_KEY="<YOUR_API_KEY>"
codex
```

> **会话续接提示**：`/v1/responses` 默认保留 `previous_response_id` 2 小时；若暂停超过 2 小时遇到 `400 previous_response_not_found`，开启新会话即可，非密钥故障。

### 3. Cursor / WorkBuddy（走 `/v1/chat/completions`）

详见分步教程 [`configs/cursor-setup.md`](configs/cursor-setup.md)：在 **Cursor Settings → Models** 中开启 **Override OpenAI Base URL** 并填入 `https://aiapio.com/v1`，添加通过 `GET /v1/models` 核对后的准确模型 ID，关闭未计划使用的默认内置模型即可。

### 4. 一键三协议探活

配置完密钥后，建议先运行本仓库提供的探活脚本，30 秒内确认三协议全部通畅：

```bash
export AIAPIO_API_KEY="<YOUR_API_KEY>"
bash scripts/verify_3_protocols.sh
```

#### 常见错误码快速定位

| 状态码 / 标识 | 常见原因 | 排查动作 |
|---|---|---|
| `401 missing_api_key` / `invalid_api_key` | 代理剥离请求头、环境变量未生效或密钥复制不全 | 先运行 `verify_3_protocols.sh` 裸测，排查代理是否吞掉 `Authorization` / `x-api-key` |
| `402 insufficient_funds` / `api_key_quota_exceeded` | 可用余额不足预冻结额，或单把 Key 配额用尽 | 调用 `GET /v1/skills/balance` 查询余额，或在控制台调整该 Key 额度 |
| `404` | Claude Code 多填了 `/v1`，或模型 ID 拼写不在目录内 | 核对 Base URL 规范，并用 `GET /v1/models` 确认模型 ID |
| `429 rate_limit_error` | 触发单把 Key 每分钟限频（RPM）或渠道限流 | 遵守响应头 `Retry-After` 退避重试，避免把异步状态轮询与高并发提交混跑 |
| `503` / 流式首包断连 | 上游瞬时波动，或客户端读超时短于推理首字耗时 | 保持 `stream: true`，拆分短 `connect` + 长 `read` 超时；异步任务必带 `client_request_id` 防重复扣费 |

> **团队混合分账提示**：若同一账号同时用于网页端 AIGC 创作与后端 API 调用，可在 `aiapio.com` 控制台顶栏一键切换 **「仅 API ｜ 全部」** 统计视图，并配合 `GET /v1/skills/usage?key_id=<KEY_ID>` 与 `GET /v1/skills/usage/summary`（最多 92 天汇总）按密钥精准对账。

---

## 三、单账号 6 大视频模型家族规格与按次 / 按秒计费口径对照

> **价格与实时口径声明**：各模型厂商与聚合平台的线路价格、优惠档位和渠道可用性均会随市场动态调整。本仓库**不虚构绝对最低价或永久固定单价**；下表仅梳理公开目录中的能力规格与计费单位差异，**实际实时单价、可用线路与参数校验请务必以 [aiapio.com](https://aiapio.com/) 当期控制台、免费 [API 成本计算器](https://api.shaouai.com/zh-CN/tools/api-cost-calculator/) 及 `POST https://aiapio.com/v1/pricing-estimate` 实时估价接口为准**。

| 模型家族（聚合账号内主要条目） | 核心擅长镜头类型 | 时长与分辨率规格 | 多模态参考能力上限 | 计费单位与线路差异 | 实战选型与省钱要点 |
|---|---|---|---|---|---|
| **Seedance 2.5 / 2.0**<br/>（标准按秒 / 特价按次 / 特价按秒 / 漫剧按次） | 连贯叙事长镜、写实与漫剧人物保持、多参考融合镜 | **2.5**：4–30 秒，480P / 720P / 1080P / 4K，原生音轨；<br/>**2.0**：4–15 秒（漫剧按次 5/10/15s 同价），含 720P/1080P 档位 | **2.5**：最多 30 图 + 10 视 + 10 音；<br/>**2.0**：最多 9 图 + 3 视 + 3 音 | **按秒**（标准/特价按秒）与 **按次一口价**（固定 30s 或 15s）并存 | 2.5 上传参考视频按「参考视频总秒 + 输出秒」合并计费；特价按次高峰可能排队或失败（失败自动退冻结），赶工期优先切标准按秒线路 |
| **可灵 4.5 预览版 / 4.0 / V3**<br/>（`kling-v4-5-preview` / `kling-v4` / `kling-v3`） | 复杂物理运动、电影级运镜、多主体表演与视频编辑 | **4.5 预览**：最长 45 秒，480P/1080P，原生双声道；<br/>**4.0**：3–30 秒，720P/1080P/4K 与 10bit HDR；<br/>**V3**：720P/1080P 常规镜 | **4.5**：首帧 / 首尾帧 / 2–10 图融合；<br/>**4.0**：最多 10 图/5 视/3 音（合计 ≤15），支持多关键帧（2–10 张）与 `@主体1` 最多 7 主体 | **按秒计费**（按分辨率、HDR 与 Flash 快速版档位区分） | 善用 4.5 **「样片模式」**：先跑 480P 样片验运镜和表演，满意后沿用参数转 1080P 正式版，显著压低抽卡返工倍数 |
| **Vidu Q4 / Q3**<br/>（`viduq4` / `viduq3`） | 动漫/二次元、高主体一致性参考生、音画同步对白镜 | **Q4 预览**：3–16 秒，540P–4K 多档，音画同步直出；<br/>**Q3**：最长 16 秒，1080P，含 Turbo / Pro 两档 | **Q4**：专攻单图首帧与多图主体参考生；<br/>**Q3**：支持文生、首帧与首尾帧过渡 | **按秒计费**（按清晰度与 Turbo / Pro 档位区分） | 注意 **Vidu Q4 不支持纯文生与首尾帧过渡**；需要首尾帧过渡镜时切 Vidu Q3、可灵 4.0 或 MU Video 2.0 |
| **MiniMax H3 / 海螺 2.3**<br/>（`minimax-h3` / `minimax-hailuo-2-3`） | 2K 超清质感画面、氛围感镜头、高表现力情绪特写 | **H3**：2K 超清输出 + 原生音频，4–15 秒（部分线路至 30 秒）；<br/>**海螺 2.3**：768P/1080P，6/10 秒 | **H3**：支持文生、首帧/首尾帧及图/视/音多模态参考 | **按秒计费**（按版本与分辨率档位计价） | 适合用在片头定调、情绪大特写与 2K 高质感广告空镜；过渡短镜可搭配轻量档位控成本 |
| **Wan 3.0 / Happy Wan**<br/>（标准按秒 / 特价按次） | 全模态参考融合、文字改视频风格/换元素、45 秒超长一体镜 | **Wan 3.0**：最长 30 秒，480P/720P/1080P；<br/>**Happy Wan**：单次最长 45 秒，480P/720P/1080P，支持 21:9 等 6 种比例 | **Wan 3.0**：四模态参考 + **文档/网页链接参考**；<br/>**Happy Wan**：全模态参考融合 + 视频编辑（特价按次最高 50 图+10 视+10 音） | **标准按秒**与 **特价按次**（Wan 3.0 为 5–30s 同价，Happy Wan 为 5–45s 同价）并存 | 生成 20 秒以上长镜且对实时排队不敏感时，特价按次一口价分摊友好；带参考视频时注意核对参考视频附加计费 |
| **MU Video 2.0**<br/>（`muse-video-2.0`） | 超多素材融合镜、宽银幕电影感、保留原片连续续写 | 纯文生支持 **4–60 秒**任意整数秒（31–60s 由两段 ≤30s 无缝拼接）；其余模式与续写为 4–30 秒；原生 720P 24fps 带音轨 | **最多 20 张参考图 + 5 段参考视频 + 5 段参考音频**，支持首帧、首尾帧过渡与视频续写（保留原片） | **按秒计费**（实际价格与交付规格以下单线路为准） | 台词需写在提示词引号里并指明说话人；纯静物无对白提示词可能接近静音，适合搭配外部配音管线 |

> **3D 白模预演降返工**：对于多人走位、过肩正反打或环绕运镜等易穿模镜头，可先在 [沙鸥 AI 3D 导演台](https://api.shaouai.com/zh-CN/features/3d-director/)（工作台 [aiapio.com/agents/director](https://aiapio.com/agents/director)）用白模锁死空间与机位轨迹，开启全视角 2D 标注校验遮挡后再关闭标注导出纯净预演，同一预演可快速切换 Seedance、可灵或 Vidu 对比出片。

---

## 四、混合多模态成本公式与本地预算估算脚本

多模态项目的真实交付成本不能只看单一标价，更接近如下核算口径：

`可用成片成本 = 单次或单秒单价 × 抽卡返工倍数 + 多平台会员沉没成本 + 参考素材与内联传输附加费`

仓库内置零第三方依赖的 Python 3.8+ 成本估算脚本 [`scripts/multimodal_budget_estimator.py`](scripts/multimodal_budget_estimator.py)，用于把 **文本 Token + 角色/分镜生图 + 多模型按秒/按次视频（含参考视频秒数与抽卡倍数）+ 分角色配音** 合并测算：

```bash
python3 scripts/multimodal_budget_estimator.py
# 需要 JSON 输出用于表格汇总时：
python3 scripts/multimodal_budget_estimator.py --json
```

> **脚本单价声明**：脚本内默认单价仅为**算术公式口径占位示例**，不代表任何平台真实报价。进入开发或批量投放前，请先使用免登录 [API 成本计算器](https://api.shaouai.com/zh-CN/tools/api-cost-calculator/) 核对口径，并在代码中调用 `POST https://aiapio.com/v1/pricing-estimate`（带参考视频时务必传入 `video_total_duration_sec`）获取当期实时实付估算 `effective_total_rmb` 与 `max_effective_total_rmb`。

---

## License

本项目采用 [MIT License](LICENSE) 开源许可。

## 作者

- **作者**：simon，一个不懂代码的AI极客
- **微信交流群**：simonsxxs
- **个人网站**：https://simonsxx.com
- **AI 聚合平台**：https://aiapio.com
- **GitHub**：https://github.com/simonsxxs
- **Gitee**：https://gitee.com/simonsxx

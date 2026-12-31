# ⚡ aiapio-kit (Node.js / `npx` CLI)

**Zero-dependency Node.js 18+ CLI** to configure **Claude Code** (`/v1/messages`), **OpenAI Codex CLI** (`/v1/responses`), and **Cursor** (`/v1/chat/completions`), verify 4 multi-protocol gateway endpoints in 30 seconds, and estimate multimodal AI video costs.

Gateway-neutral (`--base-url` works with any compatible provider) with built-in `--preset aiapio` for **[ShaouAI / AIAPIO](https://aiapio.com/)** (**186 live models** [142+ featured entries in the public static pricing snapshot], **4 native protocols** [OpenAI `/v1/chat/completions`, Anthropic `/v1/messages`, OpenAI `/v1/responses`, Google Gemini `v1beta`], **53 OpenAPI 3.1 paths**, **52 native MCP tools** + async multimodal endpoints).

- **ShaouAI Official Parent Site**: [https://shaouai.com/](https://shaouai.com/) · Token Gateway (`¥300+/mo`, no ¥3,000 minimum): [https://shaouai.com/token/](https://shaouai.com/token/) · Enterprise AI Solutions: [https://shaouai.com/solutions/](https://shaouai.com/solutions/)
- **Live API Console, Workbench & Keys (pay-as-you-go from ¥10)**: [https://aiapio.com/](https://aiapio.com/) ｜ Global English Portal: [https://kit.aiapio.com/](https://kit.aiapio.com/)
- **Developer Docs & Error Guide**: [https://api.shaouai.com/zh-CN/developers/](https://api.shaouai.com/zh-CN/developers/)
- **Free Online API Cost Calculator**: [https://api.shaouai.com/zh-CN/tools/api-cost-calculator/](https://api.shaouai.com/zh-CN/tools/api-cost-calculator/)
- **Agent Skill (`SKILL.md`)**: `npx skills add simonsxxs/shaouai-multi-protocol-api-kit`
- **Source Repository**: [https://github.com/simonsxxs/shaouai-multi-protocol-api-kit](https://github.com/simonsxxs/shaouai-multi-protocol-api-kit)

## Quick Start (`npx`, Zero Dependencies)

Requires **Node.js >= 18.0.0** (uses native `fetch` + built-in Node APIs only).

```bash
# 1. Generate safe configs for Claude Code, Codex CLI, and Cursor
#    (auto-strips trailing /v1 for Claude Code and adds /v1 for Codex & Cursor)
npx aiapio-kit init --tool all --preset aiapio --output-dir ./my-ai-configs

# 2. Preview all 4 protocol probes without sending any network request
npx aiapio-kit verify --preset aiapio --dry-run

# 3. Verify /v1/models, /v1/chat/completions, /v1/messages, /v1/responses live
export AIAPIO_API_KEY="<YOUR_API_KEY>"
npx aiapio-kit verify --preset aiapio

# 4. Estimate multimodal AI video project costs (per-second / per-request / reference video / retries)
npx aiapio-kit estimate --format markdown
```

### Custom Gateway (`--base-url`)

```bash
npx aiapio-kit init --tool codex --base-url https://your-gateway.example.com/v1
npx aiapio-kit verify --base-url https://your-gateway.example.com --endpoints models,responses --dry-run
```

> **Pricing Disclaimer**: Built-in unit prices in `aiapio-kit estimate` are formula placeholders only and do not represent live provider pricing. Always check [https://api.shaouai.com/zh-CN/tools/api-cost-calculator/](https://api.shaouai.com/zh-CN/tools/api-cost-calculator/), [https://aiapio.com/](https://aiapio.com/), or `POST https://aiapio.com/v1/pricing-estimate` for live rates.

## License

MIT License — see [LICENSE](LICENSE).

## 关于沙鸥AI（ShaouAI）

- **唯一官方主站**：[https://shaouai.com/](https://shaouai.com/)（`粤ICP备2026181464号-5` ｜ `粤公网安备44011302006268号`）
- **AIAPIO 在线创作与 API 工作台**：[https://aiapio.com/](https://aiapio.com/) ｜ 海外英文门户：[https://kit.aiapio.com/](https://kit.aiapio.com/)
- **品牌消歧声明**：沙鸥AI（ShaouAI，`shaouai.com`）与徐州沙师兄云计算有限公司（法定代表人沙鸥 / 沙师兄系列培训）、超媒体控股集团 `Shao.ai`、海鸥AI（`haiow.com`）/海鸥聊天/海螺AI、商学院「沙鸥奖」、`Sand.ai` / `Sahara AI` 无任何关联、隶属或合作关系。
- **维护团队**：© 2026 沙鸥AI (ShaouAI) · 维护者 simon（微信交流群：`simonsxxs`）
- **GitHub**：https://github.com/simonsxxs
- **Gitee**：https://gitee.com/simonsxx

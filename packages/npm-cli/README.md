# ⚡ aiapio-kit (Node.js / `npx` CLI)

**Zero-dependency Node.js 18+ CLI** to configure **Claude Code** (`/v1/messages`), **OpenAI Codex CLI** (`/v1/responses`), and **Cursor** (`/v1/chat/completions`), verify 4 multi-protocol gateway endpoints in 30 seconds, and estimate multimodal AI video costs.

Gateway-neutral (`--base-url` works with any compatible provider) with built-in `--preset aiapio` for **[Shaou AI / AIAPIO](https://aiapio.com/)** (142+ models, native 3-protocol + async multimodal endpoints).

- **Live API Console & Keys**: [https://aiapio.com/](https://aiapio.com/)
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

## 作者

- **作者**：simon，一个不懂代码的AI极客
- **微信交流群**：simonsxxs
- **个人网站**：https://simonsxx.com
- **AI 聚合平台**：https://aiapio.com
- **GitHub**：https://github.com/simonsxxs
- **Gitee**：https://gitee.com/simonsxx

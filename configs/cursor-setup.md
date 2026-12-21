# Cursor / WorkBuddy 等 AI 编程工具接入指南（`/v1/chat/completions`）

本文档说明如何在 **Cursor** 以及 **WorkBuddy、Cline、Roo Code、Continue** 等主流 AI 编程客户端中，用同一把 `https://aiapio.com/` API Key 完成零报错配置。

---

## 一、接入前准备（1 分钟）

1. 登录 [https://aiapio.com/](https://aiapio.com/)，进入 **管理密钥** 创建一把 `sk-` 开头的独立密钥（建议命名为 `cursor-dev` 并配置合理的每分钟限频 RPM，便于后续按 `key_id` 单独核算 IDE 费用）。
2. 在终端查询当前账号实时可用的模型 ID（模型内部 `id` 与公开别名 `public_id` 均可识别，以实时接口返回为准）：

```bash
export AIAPIO_API_KEY="<YOUR_API_KEY>"
curl -sS "https://aiapio.com/v1/models" \
  -H "Authorization: Bearer ${AIAPIO_API_KEY}" | head -c 1000
```

> 免登录浏览模型目录快照：可访问 [https://api.shaouai.com/zh-CN/models/](https://api.shaouai.com/zh-CN/models/) 或请求 `GET https://aiapio.com/v1/logical-models`。

---

## 二、Cursor 配置步骤（走 OpenAI Chat Completions 兼容协议）

1. 打开 **Cursor Settings → Models**；
2. 展开 **OpenAI API Key** 折叠区，粘贴你的 `<YOUR_API_KEY>`；
3. 开启 **Override OpenAI Base URL** 开关，填入：
   ```text
   https://aiapio.com/v1
   ```
4. 在模型列表中点击 **+ Add Custom Model**，填入刚通过 `GET /v1/models` 核对过的准确模型 ID（例如 `gpt-5.4`、`deepseek-v4-pro`、`qwen4-max` 等，具体以控制台当期列表为准）；
5. 勾选启用你新增的自定义模型，并**关闭未计划使用的默认内置模型开关**，防止客户端把请求路由到不匹配的默认模型名；
6. 点击 **Verify** 验证通过后，即可在 Chat / Composer 中按需切换不同厂商模型。

---

## 三、WorkBuddy / Cline / Roo Code / Continue 通用填法

| 插件 / 工具 | 推荐协议模式 | Base URL 填法 | 备注 |
|---|---|---|---|
| **WorkBuddy / CodeBuddy** | OpenAI Responses 或 OpenAI Compatible | `https://aiapio.com/v1` | 原生 `/v1/responses` 完整兼容流式用量统计与首包保活防 15 秒断连 |
| **Cline / Roo Code（OpenAI Compatible 模式）** | OpenAI Compatible | `https://aiapio.com/v1` | 填入真实核对过的模型 ID，开启流式输出 |
| **Cline / Roo Code（Anthropic 模式）** | Anthropic Messages | `https://aiapio.com` | **注意不带 `/v1` 后缀**，避免拼出 `/v1/v1/messages` |
| **Continue** | OpenAI Compatible | `https://aiapio.com/v1` | 在 `config.yaml` / `config.json` 中通过环境变量注入密钥，勿明文提交 |

### 让 AI 编程助手自动掌握多模态与异步接口规范

如果你希望编程助手在写代码时自动了解生图、视频生成、音频合成、文件上传（`POST /v1/files`）与实时估价（`POST /v1/pricing-estimate`）的准确端点和字段，可直接将免登录机读说明喂给助手：

- 机读 Skill 入口：`https://aiapio.com/SKILL.md`
- 命令行辅助配置说明：`https://aiapio.com/cli`

---

## 四、Cursor 常见报错 30 秒排查

1. **点击 Verify 报 404**：
   - 检查 Base URL 是否多写了 `/chat/completions`（Cursor 会自动拼接，只需填 `https://aiapio.com/v1`）；
   - 检查模型列表是否勾选了控制台目录中不存在的默认模型名，关闭多余默认项后重试。
2. **报 401 `missing_api_key` / `invalid_api_key`**：
   - 核对密钥前后是否误带空格；
   - 排查本地网络代理软件是否剥离了 `Authorization` 头，可先运行仓库内的 `bash scripts/verify_3_protocols.sh` 交叉验证。
3. **长思考模型在 15 秒左右中断**：
   - 确保客户端未强制关闭流式输出（`stream: true`），必要时调大客户端或本地代理的读取超时。
4. **更多错误码排查**：参见 [https://api.shaouai.com/zh-CN/guides/api-errors/](https://api.shaouai.com/zh-CN/guides/api-errors/)。

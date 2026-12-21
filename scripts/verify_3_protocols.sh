#!/usr/bin/env bash
# ==============================================================================
# 沙鸥 AI (https://aiapio.com) 原生三协议一键探活脚本
# 依次校验：
#   1. GET  /v1/models           （密钥与实时可用模型目录）
#   2. POST /v1/chat/completions （OpenAI Chat Completions 流式通道）
#   3. POST /v1/messages         （Claude Messages 原生流式通道）
#   4. POST /v1/responses        （OpenAI Responses 原生流式通道，含首包保活）
#
# 使用前请先通过环境变量注入密钥（严禁硬编码密钥）：
#   export AIAPIO_API_KEY="<YOUR_API_KEY>"
#   bash scripts/verify_3_protocols.sh
#
# 可选覆盖变量：
#   AIAPIO_BASE_HOST   默认 https://aiapio.com（注意不要带 /v1）
#   CHAT_MODEL         默认 gpt-5.4
#   CLAUDE_MODEL       默认 claude-sonnet-4-6
#   RESPONSES_MODEL    默认 gpt-5.4
# ==============================================================================

set -euo pipefail

BASE_HOST="${AIAPIO_BASE_HOST:-https://aiapio.com}"
BASE_HOST="${BASE_HOST%/}"
API_KEY="${AIAPIO_API_KEY:-}"

CHAT_MODEL="${CHAT_MODEL:-gpt-5.4}"
CLAUDE_MODEL="${CLAUDE_MODEL:-claude-sonnet-4-6}"
RESPONSES_MODEL="${RESPONSES_MODEL:-gpt-5.4}"

if [[ -z "${API_KEY}" || "${API_KEY}" == "<YOUR_API_KEY>" ]]; then
  echo "[ERROR] 未检测到有效环境变量 AIAPIO_API_KEY。" >&2
  echo "请先在当前终端执行：export AIAPIO_API_KEY=\"<YOUR_API_KEY>\"" >&2
  exit 1
fi

if ! command -v curl >/dev/null 2>&1; then
  echo "[ERROR] 当前环境缺少 curl 命令，请先安装 curl。" >&2
  exit 1
fi

mask_key() {
  local key="$1"
  local len="${#key}"
  if (( len <= 10 )); then
    printf '%s' "****"
  else
    printf '%s...%s' "${key:0:6}" "${key:len-4:4}"
  fi
}

check_endpoint() {
  local title="$1"
  local url="$2"
  shift 2

  echo "----------------------------------------------------------------------"
  echo "[CHECK] ${title}"
  echo "        URL: ${url}"

  local tmp_body
  tmp_body="$(mktemp)"

  local http_code
  http_code="$(curl -sS -N --connect-timeout 10 --max-time 60 \
    -o "${tmp_body}" \
    -w "%{http_code}" \
    "$@" \
    "${url}")"

  echo "        HTTP Status: ${http_code}"
  echo "        Response Preview (前 400 字节):"
  head -c 400 "${tmp_body}" || true
  echo ""

  rm -f "${tmp_body}"

  if [[ "${http_code}" != "200" ]]; then
    echo "[FAIL] ${title} 返回非 200 状态码 (${http_code})。" >&2
    return 1
  fi

  echo "[PASS] ${title} 校验通过。"
}

echo "======================================================================"
echo "沙鸥 AI 三协议探活开始"
echo "Host : ${BASE_HOST}"
echo "Key  : $(mask_key "${API_KEY}")"
echo "======================================================================"

# 1) 验证 Key 与实时模型目录
check_endpoint \
  "1/4 GET /v1/models（模型目录与密钥有效性）" \
  "${BASE_HOST}/v1/models" \
  -H "Authorization: Bearer ${API_KEY}"

# 2) 验证 OpenAI Chat Completions 流式通道
check_endpoint \
  "2/4 POST /v1/chat/completions（OpenAI Chat Completions 流式）" \
  "${BASE_HOST}/v1/chat/completions" \
  -H "Authorization: Bearer ${API_KEY}" \
  -H "Content-Type: application/json" \
  -d "{\"model\":\"${CHAT_MODEL}\",\"messages\":[{\"role\":\"user\",\"content\":\"只回复 OK 两个字母\"}],\"stream\":true}"

# 3) 验证 Claude Messages 原生流式通道
check_endpoint \
  "3/4 POST /v1/messages（Claude Messages 原生流式）" \
  "${BASE_HOST}/v1/messages" \
  -H "x-api-key: ${API_KEY}" \
  -H "anthropic-version: 2023-06-01" \
  -H "Content-Type: application/json" \
  -d "{\"model\":\"${CLAUDE_MODEL}\",\"max_tokens\":64,\"messages\":[{\"role\":\"user\",\"content\":\"只回复 OK 两个字母\"}],\"stream\":true}"

# 4) 验证 OpenAI Responses 原生流式通道
check_endpoint \
  "4/4 POST /v1/responses（OpenAI Responses 原生流式）" \
  "${BASE_HOST}/v1/responses" \
  -H "Authorization: Bearer ${API_KEY}" \
  -H "Content-Type: application/json" \
  -d "{\"model\":\"${RESPONSES_MODEL}\",\"input\":\"只回复 OK 两个字母\",\"stream\":true}"

echo "======================================================================"
echo "[OK] 全部 4 项接口探活均返回 HTTP 200，可放心接入 IDE 与生产脚本。"
echo "提示：如需排查报错，请查阅 https://api.shaouai.com/zh-CN/guides/api-errors/"
echo "======================================================================"

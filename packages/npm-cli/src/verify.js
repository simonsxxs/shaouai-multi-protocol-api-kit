/**
 * Four-endpoint multi-protocol API verifier (Node.js 18+ native fetch, zero dependencies).
 */

export const ALL_ENDPOINTS = Object.freeze(['models', 'chat', 'messages', 'responses']);

export function maskApiKey(key) {
  if (!key) return '<NOT_SET>';
  if (key === '<YOUR_API_KEY>') return '<YOUR_API_KEY>';
  if (key.length <= 10) return '****';
  return `${key.slice(0, 6)}...${key.slice(-4)}`;
}

export function resolveApiKey(explicitKey = null, envKey = 'AIAPIO_API_KEY', env = process.env) {
  const candidates = [
    explicitKey,
    env?.[envKey],
    env?.AIAPIO_API_KEY,
    env?.OPENAI_API_KEY,
    env?.ANTHROPIC_AUTH_TOKEN,
    env?.ANTHROPIC_API_KEY,
  ];
  for (const candidate of candidates) {
    if (typeof candidate === 'string') {
      const trimmed = candidate.trim();
      if (trimmed && trimmed !== '<YOUR_API_KEY>') {
        return trimmed;
      }
    }
  }
  return '';
}

export function diagnoseHttpStatus(endpointName, statusCode, preview = '') {
  if (statusCode === 200) return '';
  if (statusCode === 401) {
    return (
      'Auth rejected (401): check key formatting and whether a local proxy ' +
      'stripped Authorization / x-api-key headers.'
    );
  }
  if (statusCode === 402) {
    return (
      'Insufficient funds or key quota exceeded (402): check account balance ' +
      '(GET /v1/skills/balance) or per-key spend limits.'
    );
  }
  if (statusCode === 404) {
    if (endpointName === 'messages') {
      return (
        'Endpoint or model not found (404): for Claude Code ensure ANTHROPIC_BASE_URL ' +
        'does NOT end with /v1 (otherwise clients request /v1/v1/messages), and verify model ID via GET /v1/models.'
      );
    }
    return (
      'Endpoint or model not found (404): verify the gateway supports this protocol ' +
      'and confirm the exact model ID via GET /v1/models.'
    );
  }
  if (statusCode === 429) {
    return 'Rate limited (429): respect Retry-After header and check per-key RPM limits.';
  }
  if (statusCode === 502 || statusCode === 503 || statusCode === 504) {
    return (
      `Upstream/gateway error (${statusCode}): keep stream=true enabled and increase ` +
      'client read timeout; retry with exponential backoff.'
    );
  }
  if (statusCode === 0) {
    return (
      'Network/connection error: verify DNS, HTTPS reachability, proxy env vars, ' +
      'or try increasing --timeout.'
    );
  }
  if (String(preview).includes('previous_response_not_found')) {
    return 'Session expired (>2h on /v1/responses): start a fresh session; API key is still valid.';
  }
  return `Unexpected HTTP ${statusCode}: inspect response preview and gateway error guide.`;
}

export function buildEndpointSpecs({
  baseHost,
  apiKey,
  chatModel,
  claudeModel,
  responsesModel,
  selected = ALL_ENDPOINTS,
}) {
  const host = String(baseHost).replace(/\/+$/, '');
  const catalog = {
    models: {
      name: 'models',
      title: 'GET /v1/models (Key & Live Model Catalog)',
      method: 'GET',
      url: `${host}/v1/models`,
      headers: {
        Authorization: `Bearer ${apiKey}`,
        Accept: 'application/json',
      },
      payload: null,
    },
    chat: {
      name: 'chat',
      title: 'POST /v1/chat/completions (OpenAI Chat Completions SSE)',
      method: 'POST',
      url: `${host}/v1/chat/completions`,
      headers: {
        Authorization: `Bearer ${apiKey}`,
        'Content-Type': 'application/json',
      },
      payload: {
        model: chatModel,
        messages: [{ role: 'user', content: 'Reply OK only.' }],
        max_tokens: 16,
        stream: true,
      },
    },
    messages: {
      name: 'messages',
      title: 'POST /v1/messages (Claude Messages Native SSE)',
      method: 'POST',
      url: `${host}/v1/messages`,
      headers: {
        'x-api-key': apiKey,
        'anthropic-version': '2023-06-01',
        'Content-Type': 'application/json',
      },
      payload: {
        model: claudeModel,
        max_tokens: 32,
        messages: [{ role: 'user', content: 'Reply OK only.' }],
        stream: true,
      },
    },
    responses: {
      name: 'responses',
      title: 'POST /v1/responses (OpenAI Responses Native SSE)',
      method: 'POST',
      url: `${host}/v1/responses`,
      headers: {
        Authorization: `Bearer ${apiKey}`,
        'Content-Type': 'application/json',
      },
      payload: {
        model: responsesModel,
        input: 'Reply OK only.',
        stream: true,
      },
    },
  };

  const specs = [];
  for (const ep of selected) {
    const key = String(ep).trim().toLowerCase();
    if (!Object.prototype.hasOwnProperty.call(catalog, key)) {
      throw new Error(`Unknown endpoint ${JSON.stringify(ep)}. Choose from: ${ALL_ENDPOINTS.join(', ')}`);
    }
    specs.push(catalog[key]);
  }
  return specs;
}

async function readPreviewBytes(response, maxBytes = 512) {
  if (response?.body && typeof response.body.getReader === 'function') {
    const reader = response.body.getReader();
    const decoder = new TextDecoder('utf-8', { fatal: false });
    let collected = '';
    let bytesRead = 0;
    try {
      while (bytesRead < maxBytes) {
        const { done, value } = await reader.read();
        if (done) break;
        const remaining = maxBytes - bytesRead;
        const slice = value.byteLength > remaining ? value.subarray(0, remaining) : value;
        bytesRead += slice.byteLength;
        collected += decoder.decode(slice, { stream: true });
        if (bytesRead >= maxBytes) break;
      }
      collected += decoder.decode();
    } finally {
      try {
        await reader.cancel();
      } catch {
        // Ignore cancel errors on already-closed streams.
      }
    }
    return collected;
  }
  if (typeof response?.text === 'function') {
    const text = await response.text();
    return text.slice(0, maxBytes);
  }
  return '';
}

export async function defaultTransport(method, url, headers, body, timeoutSeconds) {
  const controller = new AbortController();
  const timeoutMs = Math.max(1, Math.round(Number(timeoutSeconds) * 1000));
  const timer = setTimeout(() => controller.abort(new Error(`Timeout after ${timeoutSeconds}s`)), timeoutMs);
  try {
    const resp = await fetch(url, {
      method,
      headers,
      body: body ?? undefined,
      signal: controller.signal,
    });
    const preview = await readPreviewBytes(resp, 512);
    return { statusCode: Number(resp.status), preview };
  } catch (err) {
    const name = err?.name || 'Error';
    const message = err?.message || String(err);
    return { statusCode: 0, preview: `${name}: ${message}` };
  } finally {
    clearTimeout(timer);
  }
}

export async function runVerify({
  baseHost,
  apiKey,
  chatModel,
  claudeModel,
  responsesModel,
  endpoints = ALL_ENDPOINTS,
  timeout = 30.0,
  dryRun = false,
  transport = null,
}) {
  const selected = Array.from(endpoints);
  const effectiveKey = apiKey || (dryRun ? '<YOUR_API_KEY>' : '');
  const specs = buildEndpointSpecs({
    baseHost,
    apiKey: effectiveKey,
    chatModel,
    claudeModel,
    responsesModel,
    selected,
  });

  const send = transport || defaultTransport;
  const results = [];

  for (const spec of specs) {
    if (dryRun) {
      const sanitizedHeaders = {};
      for (const [k, v] of Object.entries(spec.headers)) {
        const lower = k.toLowerCase();
        if (lower === 'authorization' || lower === 'x-api-key') {
          sanitizedHeaders[k] = maskApiKey(v.replace(/^Bearer\s+/, ''));
        } else {
          sanitizedHeaders[k] = v;
        }
      }
      results.push({
        name: spec.name,
        title: spec.title,
        method: spec.method,
        url: spec.url,
        ok: true,
        status_code: 0,
        latency_ms: 0,
        preview: JSON.stringify({ headers: sanitizedHeaders, payload: spec.payload }),
        hint: 'Dry-run mode: no network request sent.',
        dry_run: true,
      });
      continue;
    }

    const bodyText = spec.payload !== null ? JSON.stringify(spec.payload) : null;
    const t0 = performance.now();
    const { statusCode, preview } = await send(spec.method, spec.url, spec.headers, bodyText, timeout);
    const elapsedMs = Math.round(performance.now() - t0);
    const ok = statusCode === 200;
    const hint = diagnoseHttpStatus(spec.name, statusCode, preview);

    results.push({
      name: spec.name,
      title: spec.title,
      method: spec.method,
      url: spec.url,
      ok,
      status_code: statusCode,
      latency_ms: elapsedMs,
      preview: String(preview || '').slice(0, 400),
      hint,
      dry_run: false,
    });
  }

  const passed = results.filter((r) => r.ok).length;
  const allOk = passed === results.length;

  return {
    base_host: baseHost,
    api_key_masked: maskApiKey(effectiveKey),
    dry_run: dryRun,
    all_ok: allOk,
    passed,
    total: results.length,
    results,
  };
}

export function formatVerifyReport(summary, hadV1Stripped = false) {
  const lines = [
    '======================================================================',
    'aiapio-kit Multi-Protocol Gateway Verification',
    `Host : ${summary.base_host}`,
    `Key  : ${summary.api_key_masked}`,
    `Mode : ${summary.dry_run ? 'DRY-RUN (no network calls)' : 'LIVE PROBE'}`,
    '======================================================================',
  ];

  if (hadV1Stripped) {
    lines.push(
      "[NOTE] Stripped trailing '/v1' from --base-url so /v1/messages will NOT hit /v1/v1/messages."
    );
  }

  summary.results.forEach((item, idx) => {
    const tag = item.dry_run ? 'DRY ' : item.ok ? 'PASS' : 'FAIL';
    const statusStr = item.dry_run
      ? 'DRY-RUN'
      : `HTTP ${item.status_code} (${item.latency_ms}ms)`;
    lines.push(`[${tag}] ${idx + 1}/${summary.total} ${item.title}`);
    lines.push(`       ${item.method} ${item.url} -> ${statusStr}`);
    if (item.preview) {
      const compact = String(item.preview).replace(/\n/g, ' ').slice(0, 240);
      lines.push(`       Preview: ${compact}`);
    }
    if (item.hint) {
      lines.push(`       Hint   : ${item.hint}`);
    }
  });

  lines.push('----------------------------------------------------------------------');
  if (summary.dry_run) {
    lines.push(
      `[OK] Planned ${summary.total} protocol check(s). Re-run without --dry-run and with AIAPIO_API_KEY set to test live.`
    );
  } else if (summary.all_ok) {
    lines.push(
      `[OK] All ${summary.passed}/${summary.total} protocol checks returned HTTP 200.`
    );
  } else {
    lines.push(
      `[FAIL] ${summary.passed}/${summary.total} checks passed. ` +
        'Troubleshooting guide: https://api.shaouai.com/zh-CN/guides/api-errors/'
    );
  }
  lines.push('======================================================================');
  return lines.join('\n');
}

import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

import {
  VERSION,
  buildDefaultDemo,
  buildEndpointSpecs,
  buildSingleBatchEstimate,
  diagnoseHttpStatus,
  formatEstimateMarkdown,
  formatEstimateText,
  formatVerifyReport,
  generateConfigs,
  loadEstimateFromJson,
  main,
  maskApiKey,
  normalizeBaseHost,
  resolveApiKey,
  resolveHost,
  runVerify,
  writeConfigs,
} from '../src/index.js';

const __dirname = dirname(fileURLToPath(import.meta.url));
const BIN_PATH = resolve(__dirname, '../bin/aiapio-kit.js');

function captureRun(argv, extra = {}) {
  let out = '';
  let err = '';
  return main(argv, {
    stdout: (s) => {
      out += s;
    },
    stderr: (s) => {
      err += s;
    },
    env: extra.env ?? {},
    transport: extra.transport ?? null,
  }).then((code) => ({ code, out, err }));
}

test('normalizeBaseHost strips trailing slashes and /v1', () => {
  assert.deepEqual(normalizeBaseHost('https://aiapio.com/v1/'), {
    host: 'https://aiapio.com',
    hadV1: true,
  });
  assert.deepEqual(normalizeBaseHost('https://api.example.com/'), {
    host: 'https://api.example.com',
    hadV1: false,
  });
  assert.throws(() => normalizeBaseHost(''), /cannot be empty/);
  assert.throws(() => normalizeBaseHost('aiapio.com'), /http:\/\/ or https:\/\//);
});

test('resolveHost uses preset or custom base URL', () => {
  const fromPreset = resolveHost(null, 'aiapio');
  assert.equal(fromPreset.host, 'https://aiapio.com');
  assert.equal(fromPreset.hadV1, false);

  const custom = resolveHost('https://my-gw.dev/v1', 'aiapio');
  assert.equal(custom.host, 'https://my-gw.dev');
  assert.equal(custom.hadV1, true);
});

test('generateConfigs strips /v1 for Claude Code and keeps /v1 for Codex/Cursor', () => {
  const files = generateConfigs({
    tool: 'all',
    baseHost: 'https://aiapio.com',
  });
  assert.deepEqual(Object.keys(files).sort(), [
    'claude-code.env',
    'codex-config.toml',
    'cursor-setup.md',
  ]);
  assert.match(files['claude-code.env'], /ANTHROPIC_BASE_URL="https:\/\/aiapio\.com"/);
  assert.doesNotMatch(files['claude-code.env'], /ANTHROPIC_BASE_URL="https:\/\/aiapio\.com\/v1"/);
  assert.match(files['codex-config.toml'], /base_url = "https:\/\/aiapio\.com\/v1"/);
  assert.match(files['codex-config.toml'], /wire_api = "responses"/);
  assert.match(files['cursor-setup.md'], /https:\/\/aiapio\.com\/v1/);
});

test('writeConfigs creates directory and writes files cleanly', () => {
  const dir = mkdtempSync(join(tmpdir(), 'aiapio-kit-init-'));
  try {
    const outDir = join(dir, 'nested');
    const files = generateConfigs({ tool: 'codex', baseHost: 'https://gw.test' });
    const written = writeConfigs(files, outDir);
    assert.equal(written.length, 1);
    assert.match(readFileSync(written[0], 'utf8'), /https:\/\/gw\.test\/v1/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test('maskApiKey and resolveApiKey behave safely', () => {
  assert.equal(maskApiKey(''), '<NOT_SET>');
  assert.equal(maskApiKey('<YOUR_API_KEY>'), '<YOUR_API_KEY>');
  assert.equal(maskApiKey('short'), '****');
  assert.equal(maskApiKey('sk-1234567890abcdef'), 'sk-123...cdef');

  assert.equal(resolveApiKey(null, 'AIAPIO_API_KEY', { AIAPIO_API_KEY: 'sk-test-key' }), 'sk-test-key');
  assert.equal(resolveApiKey(null, 'AIAPIO_API_KEY', { AIAPIO_API_KEY: '<YOUR_API_KEY>' }), '');
  assert.equal(resolveApiKey('sk-explicit', 'AIAPIO_API_KEY', { AIAPIO_API_KEY: 'sk-env' }), 'sk-explicit');
});

test('diagnoseHttpStatus gives actionable hints for 401/402/404/429/503/0', () => {
  assert.equal(diagnoseHttpStatus('chat', 200), '');
  assert.match(diagnoseHttpStatus('chat', 401), /401/);
  assert.match(diagnoseHttpStatus('chat', 402), /balance/);
  assert.match(diagnoseHttpStatus('messages', 404), /ANTHROPIC_BASE_URL/);
  assert.match(diagnoseHttpStatus('responses', 404), /GET \/v1\/models/);
  assert.match(diagnoseHttpStatus('chat', 429), /Retry-After/);
  assert.match(diagnoseHttpStatus('responses', 503), /stream=true/);
  assert.match(diagnoseHttpStatus('models', 0), /Network/);
});

test('runVerify dry-run masks key and builds all 4 specs without network calls', async () => {
  const summary = await runVerify({
    baseHost: 'https://aiapio.com',
    apiKey: 'sk-secret1234567890',
    chatModel: 'gpt-5.4',
    claudeModel: 'claude-sonnet-4-6',
    responsesModel: 'gpt-5.4',
    dryRun: true,
  });
  assert.equal(summary.all_ok, true);
  assert.equal(summary.total, 4);
  assert.equal(summary.api_key_masked, 'sk-sec...7890');
  assert.doesNotMatch(JSON.stringify(summary), /sk-secret1234567890/);
  const report = formatVerifyReport(summary, true);
  assert.match(report, /DRY-RUN/);
  assert.match(report, /Stripped trailing '\/v1'/);
});

test('runVerify live mode handles mixed HTTP statuses with mocked transport', async () => {
  const mockTransport = async (method, url) => {
    if (url.endsWith('/v1/models')) return { statusCode: 200, preview: '{"data":[]}' };
    if (url.endsWith('/v1/messages')) return { statusCode: 404, preview: 'not found' };
    return { statusCode: 200, preview: 'data: {"ok":true}\n\n' };
  };

  const summary = await runVerify({
    baseHost: 'https://aiapio.com',
    apiKey: 'sk-live1234567890',
    chatModel: 'gpt-5.4',
    claudeModel: 'claude-sonnet-4-6',
    responsesModel: 'gpt-5.4',
    transport: mockTransport,
  });

  assert.equal(summary.all_ok, false);
  assert.equal(summary.passed, 3);
  assert.equal(summary.total, 4);
  const msgResult = summary.results.find((r) => r.name === 'messages');
  assert.equal(msgResult.ok, false);
  assert.match(msgResult.hint, /ANTHROPIC_BASE_URL/);
});

test('buildEndpointSpecs rejects unknown endpoint names', () => {
  assert.throws(
    () =>
      buildEndpointSpecs({
        baseHost: 'https://aiapio.com',
        apiKey: 'sk-test',
        chatModel: 'm',
        claudeModel: 'm',
        responsesModel: 'm',
        selected: ['bogus'],
      }),
    /Unknown endpoint/
  );
});

test('estimate math matches Python reference for demo, single-batch, and JSON config', () => {
  const demo = buildDefaultDemo();
  assert.equal(demo.text_cost_demo, 0.48);
  assert.equal(demo.image_cost_demo, 10.0);
  assert.equal(demo.tts_cost_demo, 2.25);
  assert.equal(demo.video_base_total_demo, 58.0);
  assert.equal(demo.video_effective_total_demo, 97.7);
  assert.equal(demo.single_account_payg_total_demo, 110.43);
  assert.equal(demo.with_sunk_subscription_total_demo, 308.43);

  const md = formatEstimateMarkdown(demo);
  assert.match(md, /Single-Account PAYG Total/);
  assert.match(md, /¥110\.43/);
  const txt = formatEstimateText(demo);
  assert.match(txt, /api-cost-calculator/);

  const single = buildSingleBatchEstimate({
    model: 'seedance-2-5',
    billingUnit: 'per_second',
    unitPrice: 0.45,
    shots: 6,
    duration: 10,
    refDuration: 5,
    retry: 1.6,
    sunkSub: 100,
    currency: 'USD',
  });
  // (10 + 5) * 0.45 * 6 = 40.5; * 1.6 = 64.8
  assert.equal(single.video_base_total_demo, 40.5);
  assert.equal(single.video_effective_total_demo, 64.8);
  assert.equal(single.with_sunk_subscription_total_demo, 164.8);

  const dir = mkdtempSync(join(tmpdir(), 'aiapio-kit-est-'));
  try {
    const cfgPath = join(dir, 'plan.json');
    writeFileSync(
      cfgPath,
      JSON.stringify({
        currency: 'CNY',
        video_batches: [
          {
            label: 'Test',
            model_hint: 'wan-3-0-special',
            billing_unit: 'per_request',
            unit_price_demo: 2.0,
            shot_count: 5,
            output_sec_per_shot: 8,
            retry_multiplier: 1.5,
          },
        ],
      }),
      'utf8'
    );
    const loaded = loadEstimateFromJson(cfgPath);
    assert.equal(loaded.video_base_total_demo, 10.0);
    assert.equal(loaded.video_effective_total_demo, 15.0);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test('CLI handles --version, init, verify dry-run, missing API key, and estimate', async () => {
  const ver = await captureRun(['--version']);
  assert.equal(ver.code, 0);
  assert.equal(ver.out.trim(), `aiapio-kit ${VERSION}`);

  const initRes = await captureRun(['init', '--tool', 'claude-code', '--base-url', 'https://gw.example.com/v1', '--json']);
  assert.equal(initRes.code, 0);
  const initJson = JSON.parse(initRes.out);
  assert.equal(initJson.base_host, 'https://gw.example.com');
  assert.equal(initJson.had_v1_stripped, true);
  assert.match(initJson.files['claude-code.env'], /https:\/\/gw\.example\.com/);

  const verifyDry = await captureRun(['verify', '--preset', 'aiapio', '--dry-run', '--json']);
  assert.equal(verifyDry.code, 0);
  const verifyJson = JSON.parse(verifyDry.out);
  assert.equal(verifyJson.total, 4);
  assert.equal(verifyJson.all_ok, true);

  const verifyNoKey = await captureRun(['verify', '--preset', 'aiapio'], { env: {} });
  assert.equal(verifyNoKey.code, 2);
  assert.match(verifyNoKey.err, /No API key detected/);

  const estRes = await captureRun(['estimate', '--model', 'seedance-2-5', '--shots', '4', '--duration', '10', '--ref-duration', '5', '--unit-price', '0.45', '--retry', '1.6', '--json']);
  assert.equal(estRes.code, 0);
  const estJson = JSON.parse(estRes.out);
  assert.equal(estJson.video_effective_total_demo, 43.2);
});

test('bin/aiapio-kit.js runs cleanly as a subprocess', () => {
  const output = execFileSync(process.execPath, [BIN_PATH, '--version'], { encoding: 'utf8' });
  assert.equal(output.trim(), `aiapio-kit ${VERSION}`);

  const dryJson = execFileSync(
    process.execPath,
    [BIN_PATH, 'verify', '--preset', 'aiapio', '--endpoints', 'models,responses', '--dry-run', '--json'],
    { encoding: 'utf8' }
  );
  const parsed = JSON.parse(dryJson);
  assert.equal(parsed.total, 2);
  assert.equal(parsed.results[1].url, 'https://aiapio.com/v1/responses');
});

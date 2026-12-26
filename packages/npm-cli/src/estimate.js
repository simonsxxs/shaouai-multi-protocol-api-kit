/**
 * Zero-dependency multimodal & multi-video-model cost estimator.
 */

import { readFileSync } from 'node:fs';

export const DISCLAIMER_ZH_EN =
  '默认单价均为公式口径占位演示值，不代表任何平台真实实时报价；' +
  '上线前请以 https://api.shaouai.com/zh-CN/tools/api-cost-calculator/ ' +
  '或 POST https://aiapio.com/v1/pricing-estimate 实时返回为准。' +
  ' (Default unit prices are formula placeholders only; verify live rates before production.)';

function round2(n) {
  return Math.round((Number(n) + Number.EPSILON) * 100) / 100;
}

export function calculateProjectBudget({
  inputTokensK,
  outputTokensK,
  demoInPricePer1m,
  demoOutPricePer1m,
  imageCount,
  imageRetry,
  demoImagePrice,
  videoBatches,
  ttsLines,
  demoTtsPricePerLine,
  multiPlatformMonthlySubDemo,
  currency = 'CNY',
}) {
  const textCost =
    (inputTokensK / 1000.0) * demoInPricePer1m +
    (outputTokensK / 1000.0) * demoOutPricePer1m;
  const imageCost = imageCount * imageRetry * demoImagePrice;
  const ttsCost = ttsLines * demoTtsPricePerLine;

  let videoBaseTotal = 0.0;
  let videoEffectiveTotal = 0.0;
  const batchDetails = [];

  for (const batch of videoBatches) {
    const shotCount = Number(batch.shot_count);
    const outputSec = Number(batch.output_sec_per_shot);
    const refSec = Number(batch.ref_video_sec_per_shot ?? 0.0);
    const retryMultiplier = Number(batch.retry_multiplier ?? 1.8);
    const unitPriceDemo = Number(batch.unit_price_demo);
    const billingUnit = batch.billing_unit;

    if (shotCount < 0 || outputSec < 0 || refSec < 0) {
      throw new Error('Shot count and durations must be non-negative.');
    }
    if (retryMultiplier <= 0) {
      throw new Error('retry_multiplier must be positive.');
    }

    let billableSec;
    let oneShotBase;
    if (billingUnit === 'per_second') {
      billableSec = outputSec + refSec;
      oneShotBase = billableSec * unitPriceDemo;
    } else if (billingUnit === 'per_request') {
      billableSec = outputSec;
      oneShotBase = unitPriceDemo;
    } else {
      throw new Error(
        `Unsupported billing_unit ${JSON.stringify(billingUnit)}; expected 'per_second' or 'per_request'.`
      );
    }

    const batchBase = oneShotBase * shotCount;
    const batchEffective = batchBase * retryMultiplier;
    videoBaseTotal += batchBase;
    videoEffectiveTotal += batchEffective;

    batchDetails.push({
      label: batch.label,
      model_hint: batch.model_hint,
      billing_unit: billingUnit,
      unit_price_demo: unitPriceDemo,
      shot_count: shotCount,
      output_sec_per_shot: outputSec,
      ref_video_sec_per_shot: refSec,
      retry_multiplier: retryMultiplier,
      billable_sec_per_shot: round2(billableSec),
      base_cost_demo: round2(batchBase),
      effective_cost_demo: round2(batchEffective),
    });
  }

  const paygTotal = textCost + imageCost + ttsCost + videoEffectiveTotal;
  return {
    currency,
    disclaimer: DISCLAIMER_ZH_EN,
    text_cost_demo: round2(textCost),
    image_cost_demo: round2(imageCost),
    image_count: imageCount,
    image_retry: imageRetry,
    tts_cost_demo: round2(ttsCost),
    tts_lines: ttsLines,
    video_batches: batchDetails,
    video_base_total_demo: round2(videoBaseTotal),
    video_effective_total_demo: round2(videoEffectiveTotal),
    single_account_payg_total_demo: round2(paygTotal),
    sunk_subscription_demo: round2(multiPlatformMonthlySubDemo),
    with_sunk_subscription_total_demo: round2(paygTotal + multiPlatformMonthlySubDemo),
  };
}

export function buildDefaultDemo() {
  return calculateProjectBudget({
    inputTokensK: 120.0,
    outputTokensK: 30.0,
    demoInPricePer1m: 2.0,
    demoOutPricePer1m: 8.0,
    imageCount: 20,
    imageRetry: 2.0,
    demoImagePrice: 0.25,
    videoBatches: [
      {
        label: '复杂动作镜（480P 样片验运镜后转高清，低返工）',
        model_hint: 'kling-v4-5-preview',
        billing_unit: 'per_second',
        unit_price_demo: 0.5,
        shot_count: 6,
        output_sec_per_shot: 5.0,
        ref_video_sec_per_shot: 0.0,
        retry_multiplier: 1.5,
      },
      {
        label: '多图参考长镜头（带 5s 参考视频）',
        model_hint: 'seedance-2-5',
        billing_unit: 'per_second',
        unit_price_demo: 0.45,
        shot_count: 4,
        output_sec_per_shot: 10.0,
        ref_video_sec_per_shot: 5.0,
        retry_multiplier: 1.6,
      },
      {
        label: '批量过渡镜（按次一口价线路）',
        model_hint: 'wan-3-0-special',
        billing_unit: 'per_request',
        unit_price_demo: 2.0,
        shot_count: 8,
        output_sec_per_shot: 8.0,
        ref_video_sec_per_shot: 0.0,
        retry_multiplier: 2.0,
      },
    ],
    ttsLines: 45,
    demoTtsPricePerLine: 0.05,
    multiPlatformMonthlySubDemo: 198.0,
    currency: 'CNY',
  });
}

export function buildSingleBatchEstimate({
  model,
  billingUnit = 'per_second',
  unitPrice = 0.5,
  shots = 10,
  duration = 5.0,
  refDuration = 0.0,
  retry = 1.8,
  sunkSub = 0.0,
  currency = 'CNY',
}) {
  return calculateProjectBudget({
    inputTokensK: 0.0,
    outputTokensK: 0.0,
    demoInPricePer1m: 0.0,
    demoOutPricePer1m: 0.0,
    imageCount: 0,
    imageRetry: 1.0,
    demoImagePrice: 0.0,
    videoBatches: [
      {
        label: `Custom Batch (${model})`,
        model_hint: model,
        billing_unit: billingUnit,
        unit_price_demo: unitPrice,
        shot_count: shots,
        output_sec_per_shot: duration,
        ref_video_sec_per_shot: refDuration,
        retry_multiplier: retry,
      },
    ],
    ttsLines: 0,
    demoTtsPricePerLine: 0.0,
    multiPlatformMonthlySubDemo: sunkSub,
    currency,
  });
}

export function loadEstimateFromJson(configPath) {
  const raw = readFileSync(configPath, 'utf8');
  const data = JSON.parse(raw);
  return calculateProjectBudget({
    inputTokensK: Number(data.input_tokens_k ?? 0.0),
    outputTokensK: Number(data.output_tokens_k ?? 0.0),
    demoInPricePer1m: Number(data.demo_in_price_per_1m ?? 0.0),
    demoOutPricePer1m: Number(data.demo_out_price_per_1m ?? 0.0),
    imageCount: Number(data.image_count ?? 0),
    imageRetry: Number(data.image_retry ?? 1.0),
    demoImagePrice: Number(data.demo_image_price ?? 0.0),
    videoBatches: Array.isArray(data.video_batches) ? data.video_batches : [],
    ttsLines: Number(data.tts_lines ?? 0),
    demoTtsPricePerLine: Number(data.demo_tts_price_per_line ?? 0.0),
    multiPlatformMonthlySubDemo: Number(data.multi_platform_monthly_sub_demo ?? 0.0),
    currency: String(data.currency ?? 'CNY'),
  });
}

export function formatEstimateText(result) {
  const sym = (result.currency || 'CNY') === 'CNY' ? '¥' : '$';
  const lines = [
    '=== 多模态视频项目成本拆解 / Multimodal Video Cost Breakdown ===',
    `提示 / Note: ${result.disclaimer}`,
    '',
    `1. 文本剧本/分镜 (Text Tokens)  : ${sym}${result.text_cost_demo.toFixed(2)}`,
    `2. 角色/分镜生图 (Images)       : ${sym}${result.image_cost_demo.toFixed(2)} (${result.image_count} shots x ${result.image_retry.toFixed(1)}x)`,
    `3. 分角色配音 (TTS)             : ${sym}${result.tts_cost_demo.toFixed(2)} (${result.tts_lines} lines)`,
    '4. 视频分镜明细 (Video Batches) :',
  ];

  for (const item of result.video_batches) {
    const refNote =
      item.ref_video_sec_per_shot > 0
        ? ` + ref ${item.ref_video_sec_per_shot.toFixed(1)}s`
        : '';
    lines.push(
      `   - ${item.label} [${item.model_hint} | ${item.billing_unit}${refNote}]: ` +
        `base ${sym}${item.base_cost_demo.toFixed(2)} -> ` +
        `${item.retry_multiplier.toFixed(1)}x effective ${sym}${item.effective_cost_demo.toFixed(2)}`
    );
  }

  lines.push(
    '',
    '--- 汇总对比 / Summary ---',
    `视频无返工理论基准 (Video Base)            : ${sym}${result.video_base_total_demo.toFixed(2)}`,
    `视频含抽卡有效成本 (Video Effective)       : ${sym}${result.video_effective_total_demo.toFixed(2)}`,
    `单账号按需全流程总计 (Single-Account PAYG) : ${sym}${result.single_account_payg_total_demo.toFixed(2)}`,
    `叠加多平台月卡示例 (With Sunk Subs)        : ${sym}${result.with_sunk_subscription_total_demo.toFixed(2)} (sunk ${sym}${result.sunk_subscription_demo.toFixed(2)})`,
    '',
    'Live calculator : https://api.shaouai.com/zh-CN/tools/api-cost-calculator/',
    'Live API quote  : POST https://aiapio.com/v1/pricing-estimate'
  );
  return lines.join('\n');
}

export function formatEstimateMarkdown(result) {
  const sym = (result.currency || 'CNY') === 'CNY' ? '¥' : '$';
  const rows = [
    '| Batch / Item | Model | Billing | Shots | Billable Sec/Shot | Retry | Base Cost | Effective Cost |',
    '|---|---|---|---:|---:|---:|---:|---:|',
  ];

  for (const item of result.video_batches) {
    rows.push(
      `| ${item.label} | \`${item.model_hint}\` | \`${item.billing_unit}\` | ` +
        `${item.shot_count} | ${item.billable_sec_per_shot.toFixed(1)}s | ${item.retry_multiplier.toFixed(1)}x | ` +
        `${sym}${item.base_cost_demo.toFixed(2)} | **${sym}${item.effective_cost_demo.toFixed(2)}** |`
    );
  }

  rows.push(
    `| **Single-Account PAYG Total** (incl. text/image/TTS) | — | — | — | — | — | — | ` +
      `**${sym}${result.single_account_payg_total_demo.toFixed(2)}** |`
  );
  if (result.sunk_subscription_demo > 0) {
    rows.push(
      `| **With Multi-Platform Monthly Subs** (+${sym}${result.sunk_subscription_demo.toFixed(2)} sunk) | — | — | — | — | — | — | ` +
        `**${sym}${result.with_sunk_subscription_total_demo.toFixed(2)}** |`
    );
  }
  rows.push('', `> ${result.disclaimer}`);
  return rows.join('\n');
}

/**
 * Built-in gateway presets and base URL normalization helpers.
 */

export const VERSION = '0.2.0';

export const PRESETS = Object.freeze({
  aiapio: Object.freeze({
    key: 'aiapio',
    displayName: 'Shaou AI (AIAPIO)',
    providerId: 'shaou',
    baseHost: 'https://aiapio.com',
    envKey: 'AIAPIO_API_KEY',
    chatModel: 'gpt-5.4',
    claudeModel: 'claude-sonnet-4-6',
    claudeOpusModel: 'claude-opus-4-6',
    claudeHaikuModel: 'claude-haiku-4-5',
    responsesModel: 'gpt-5.4',
    docsUrl: 'https://api.shaouai.com/zh-CN/developers/',
    skillUrl: 'https://aiapio.com/SKILL.md',
    calculatorUrl: 'https://api.shaouai.com/zh-CN/tools/api-cost-calculator/',
  }),
});

export const DEFAULT_PRESET = 'aiapio';

/**
 * Normalize a gateway base URL to host-only form without a trailing `/v1`.
 *
 * @param {string} url
 * @returns {{ host: string, hadV1: boolean }}
 */
export function normalizeBaseHost(url) {
  let cleaned = String(url ?? '').trim();
  if (!cleaned) {
    throw new Error('Base URL cannot be empty.');
  }
  if (!cleaned.startsWith('http://') && !cleaned.startsWith('https://')) {
    throw new Error(
      `Base URL must start with http:// or https://, got: ${JSON.stringify(cleaned)}`
    );
  }

  cleaned = cleaned.replace(/\/+$/, '');
  let hadV1 = false;
  if (cleaned.endsWith('/v1')) {
    cleaned = cleaned.slice(0, -3).replace(/\/+$/, '');
    hadV1 = true;
  }

  return { host: cleaned, hadV1 };
}

/**
 * Return a built-in GatewayPreset by key.
 *
 * @param {string} [name]
 */
export function getPreset(name = DEFAULT_PRESET) {
  const key = String(name || DEFAULT_PRESET).trim().toLowerCase();
  if (!Object.prototype.hasOwnProperty.call(PRESETS, key)) {
    const supported = Object.keys(PRESETS).sort().join(', ');
    throw new Error(`Unknown preset ${JSON.stringify(name)}. Supported presets: ${supported}`);
  }
  return PRESETS[key];
}

/**
 * Resolve base host from explicit `--base-url` or preset.
 *
 * @param {string | null | undefined} baseUrl
 * @param {string} [presetName]
 */
export function resolveHost(baseUrl, presetName = DEFAULT_PRESET) {
  const preset = getPreset(presetName);
  const raw = baseUrl || preset.baseHost;
  const { host, hadV1 } = normalizeBaseHost(raw);
  return { host, hadV1, preset };
}

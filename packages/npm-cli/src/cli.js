/**
 * Unified zero-dependency CLI entrypoint for `aiapio-kit` (Node.js 18+ ESM).
 */

import {
  buildDefaultDemo,
  buildSingleBatchEstimate,
  formatEstimateMarkdown,
  formatEstimateText,
  loadEstimateFromJson,
} from './estimate.js';
import { SUPPORTED_TOOLS, generateConfigs, writeConfigs } from './init-config.js';
import { DEFAULT_PRESET, PRESETS, VERSION, resolveHost } from './presets.js';
import {
  ALL_ENDPOINTS,
  formatVerifyReport,
  resolveApiKey,
  runVerify,
} from './verify.js';

const ROOT_HELP = `usage: aiapio-kit [-h] [--version] {verify,init,estimate} ...

Multi-protocol LLM gateway verifier (Chat / Claude Messages / OpenAI Responses),
Claude Code / Codex CLI / Cursor config generator, and multimodal AI video cost estimator.

commands:
  verify      Probe /v1/models, /v1/chat/completions, /v1/messages, and /v1/responses.
  init        Export ready-to-use configs for Claude Code, Codex CLI, and Cursor.
  estimate    Estimate multimodal AI video project cost (per-sec / per-req / ref video / retries).

options:
  -h, --help     Show this help message and exit
  -v, --version  Show program version and exit

examples:
  npx aiapio-kit init --tool all --preset aiapio --output-dir ./my-ai-configs
  npx aiapio-kit verify --preset aiapio --dry-run
  AIAPIO_API_KEY="<YOUR_API_KEY>" npx aiapio-kit verify --preset aiapio
  npx aiapio-kit estimate --format markdown
`;

const SUBCOMMAND_HELP = {
  verify: `usage: aiapio-kit verify [options]

Probe /v1/models, /v1/chat/completions, /v1/messages, and /v1/responses.

options:
  --preset <name>            Gateway preset (default: ${DEFAULT_PRESET})
  --base-url <url>           Custom gateway base URL (trailing /v1 normalized automatically)
  --api-key <key>            API key (defaults to AIAPIO_API_KEY / OPENAI_API_KEY / ANTHROPIC_AUTH_TOKEN)
  --chat-model <id>          Model ID for /v1/chat/completions
  --claude-model <id>        Model ID for /v1/messages
  --responses-model <id>     Model ID for /v1/responses
  --endpoints <csv>          Comma-separated endpoints (${ALL_ENDPOINTS.join(',')})
  --timeout <seconds>        Per-request HTTP timeout in seconds (default: 30)
  --dry-run                  Preview planned endpoints & sanitized payloads without network calls
  --json                     Output structured JSON
  -h, --help                 Show help for verify
`,
  init: `usage: aiapio-kit init [options]

Export ready-to-use configs for Claude Code, Codex CLI, and Cursor.

options:
  --tool <name>              Target tool: ${SUPPORTED_TOOLS.join(' | ')} (default: all)
  --preset <name>            Gateway preset (default: ${DEFAULT_PRESET})
  --base-url <url>           Custom gateway base URL (auto-strips /v1 for Claude Code, adds /v1 for Codex/Cursor)
  --provider-id <id>         Codex model_provider key
  --provider-name <name>     Codex provider display name
  --env-key <name>           Environment variable name for Codex key
  --chat-model <id>          Default Chat/Cursor model ID
  --claude-model <id>        Default Claude Sonnet model ID
  --responses-model <id>     Default Codex Responses model ID
  --output-dir <dir>         Write generated config files into directory instead of stdout
  --json                     Output generated files as JSON
  -h, --help                 Show help for init
`,
  estimate: `usage: aiapio-kit estimate [options]

Estimate multimodal AI video project cost (per-sec / per-req / ref video / retries).

options:
  --config <path>            Path to a custom JSON budget plan file
  --model <id>               Quick single-batch mode: model hint (e.g. seedance-2-5)
  --billing-unit <unit>      per_second | per_request (default: per_second)
  --unit-price <num>         Quick mode: unit price placeholder (default: 0.50)
  --shots <int>              Quick mode: target shot count (default: 10)
  --duration <num>           Quick mode: output seconds per shot (default: 5.0)
  --ref-duration <num>       Quick mode: reference video seconds per shot (default: 0.0)
  --retry <num>              Quick mode: average retry multiplier (default: 1.8)
  --sunk-sub <num>           Quick mode: monthly sunk subscriptions (default: 0.0)
  --currency <CNY|USD>       Display currency (default: CNY)
  --format <fmt>             text | markdown | json (default: text)
  --json                     Shortcut for --format json
  -h, --help                 Show help for estimate
`,
};

function parseFlags(tokens, schema) {
  /** @type {Record<string, any>} */
  const values = {};
  for (const [key, spec] of Object.entries(schema)) {
    values[key] = spec.default;
  }

  for (let i = 0; i < tokens.length; i += 1) {
    const token = tokens[i];
    if (token === '-h' || token === '--help') {
      values.help = true;
      continue;
    }
    if (!token.startsWith('--')) {
      throw new Error(`Unexpected positional argument: ${JSON.stringify(token)}`);
    }

    let flagName;
    let inlineVal;
    const eqIdx = token.indexOf('=');
    if (eqIdx !== -1) {
      flagName = token.slice(2, eqIdx);
      inlineVal = token.slice(eqIdx + 1);
    } else {
      flagName = token.slice(2);
    }

    const spec = schema[flagName];
    if (!spec) {
      throw new Error(`Unknown option: --${flagName}`);
    }

    if (spec.type === 'boolean') {
      if (inlineVal !== undefined) {
        if (inlineVal === 'true' || inlineVal === '1') values[flagName] = true;
        else if (inlineVal === 'false' || inlineVal === '0') values[flagName] = false;
        else throw new Error(`Invalid boolean value for --${flagName}: ${inlineVal}`);
      } else {
        values[flagName] = true;
      }
      continue;
    }

    let rawVal = inlineVal;
    if (rawVal === undefined) {
      if (i + 1 >= tokens.length) {
        throw new Error(`Option --${flagName} requires a value.`);
      }
      i += 1;
      rawVal = tokens[i];
    }

    if (spec.type === 'number') {
      const parsed = Number(rawVal);
      if (!Number.isFinite(parsed)) {
        throw new Error(`Option --${flagName} expects a valid number, got: ${JSON.stringify(rawVal)}`);
      }
      values[flagName] = parsed;
    } else if (spec.type === 'int') {
      const parsed = Number(rawVal);
      if (!Number.isInteger(parsed)) {
        throw new Error(`Option --${flagName} expects an integer, got: ${JSON.stringify(rawVal)}`);
      }
      values[flagName] = parsed;
    } else {
      values[flagName] = rawVal;
    }

    if (spec.choices && !spec.choices.includes(values[flagName])) {
      throw new Error(
        `Invalid value for --${flagName}: ${JSON.stringify(values[flagName])}. ` +
          `Choose from: ${spec.choices.join(', ')}`
      );
    }
  }

  return values;
}

async function handleVerify(tokens, io) {
  const args = parseFlags(tokens, {
    preset: { type: 'string', default: DEFAULT_PRESET, choices: Object.keys(PRESETS).sort() },
    'base-url': { type: 'string', default: null },
    'api-key': { type: 'string', default: null },
    'chat-model': { type: 'string', default: null },
    'claude-model': { type: 'string', default: null },
    'responses-model': { type: 'string', default: null },
    endpoints: { type: 'string', default: ALL_ENDPOINTS.join(',') },
    timeout: { type: 'number', default: 30.0 },
    'dry-run': { type: 'boolean', default: false },
    json: { type: 'boolean', default: false },
  });

  if (args.help) {
    io.stdout(SUBCOMMAND_HELP.verify);
    return 0;
  }

  const { host, hadV1, preset } = resolveHost(args['base-url'], args.preset);
  const endpoints = String(args.endpoints)
    .split(',')
    .map((s) => s.trim())
    .filter(Boolean);
  const apiKey = resolveApiKey(args['api-key'], preset.envKey, io.env);

  if (!args['dry-run'] && !apiKey) {
    io.stderr(
      '[ERROR] No API key detected. Set AIAPIO_API_KEY (or pass --api-key) ' +
        'or run with --dry-run to preview endpoints.\n'
    );
    return 2;
  }

  const summary = await runVerify({
    baseHost: host,
    apiKey,
    chatModel: args['chat-model'] || preset.chatModel,
    claudeModel: args['claude-model'] || preset.claudeModel,
    responsesModel: args['responses-model'] || preset.responsesModel,
    endpoints,
    timeout: args.timeout,
    dryRun: args['dry-run'],
    transport: io.transport || null,
  });

  if (args.json) {
    io.stdout(`${JSON.stringify(summary, null, 2)}\n`);
  } else {
    io.stdout(`${formatVerifyReport(summary, hadV1)}\n`);
  }
  return summary.all_ok ? 0 : 1;
}

function handleInit(tokens, io) {
  const args = parseFlags(tokens, {
    tool: { type: 'string', default: 'all', choices: [...SUPPORTED_TOOLS] },
    preset: { type: 'string', default: DEFAULT_PRESET, choices: Object.keys(PRESETS).sort() },
    'base-url': { type: 'string', default: null },
    'provider-id': { type: 'string', default: null },
    'provider-name': { type: 'string', default: null },
    'env-key': { type: 'string', default: null },
    'chat-model': { type: 'string', default: null },
    'claude-model': { type: 'string', default: null },
    'responses-model': { type: 'string', default: null },
    'output-dir': { type: 'string', default: null },
    json: { type: 'boolean', default: false },
  });

  if (args.help) {
    io.stdout(SUBCOMMAND_HELP.init);
    return 0;
  }

  const { host, hadV1, preset } = resolveHost(args['base-url'], args.preset);
  const isCustomUrl = Boolean(args['base-url'] && host !== preset.baseHost);
  const providerId = args['provider-id'] || (isCustomUrl ? 'custom' : preset.providerId);
  const providerName = args['provider-name'] || (isCustomUrl ? 'Custom Gateway' : preset.displayName);
  const envKey = args['env-key'] || (isCustomUrl ? 'LLM_API_KEY' : preset.envKey);

  const files = generateConfigs({
    tool: args.tool,
    baseHost: host,
    providerId,
    providerName,
    envKey,
    chatModel: args['chat-model'] || preset.chatModel,
    claudeModel: args['claude-model'] || preset.claudeModel,
    opusModel: preset.claudeOpusModel,
    haikuModel: preset.claudeHaikuModel,
    responsesModel: args['responses-model'] || preset.responsesModel,
  });

  if (args['output-dir']) {
    const written = writeConfigs(files, args['output-dir']);
    if (args.json) {
      io.stdout(
        `${JSON.stringify(
          {
            base_host: host,
            had_v1_stripped: hadV1,
            written_files: written,
          },
          null,
          2
        )}\n`
      );
    } else {
      if (hadV1) {
        io.stderr(
          "[NOTE] Normalized trailing '/v1': Claude Code uses host root, Codex/Cursor use /v1.\n"
        );
      }
      for (const filePath of written) {
        io.stdout(`[WROTE] ${filePath}\n`);
      }
    }
    return 0;
  }

  if (args.json) {
    io.stdout(
      `${JSON.stringify(
        {
          base_host: host,
          had_v1_stripped: hadV1,
          files,
        },
        null,
        2
      )}\n`
    );
    return 0;
  }

  if (hadV1) {
    io.stderr(
      "[NOTE] Normalized trailing '/v1': Claude Code uses host root, Codex/Cursor use /v1.\n\n"
    );
  }
  const parts = Object.entries(files).map(
    ([filename, content]) => `===== ${filename} =====\n${content.trimEnd()}\n`
  );
  io.stdout(`${parts.join('\n')}\n`);
  return 0;
}

function handleEstimate(tokens, io) {
  const args = parseFlags(tokens, {
    config: { type: 'string', default: null },
    model: { type: 'string', default: null },
    'billing-unit': { type: 'string', default: 'per_second', choices: ['per_second', 'per_request'] },
    'unit-price': { type: 'number', default: 0.5 },
    shots: { type: 'int', default: 10 },
    duration: { type: 'number', default: 5.0 },
    'ref-duration': { type: 'number', default: 0.0 },
    retry: { type: 'number', default: 1.8 },
    'sunk-sub': { type: 'number', default: 0.0 },
    currency: { type: 'string', default: 'CNY', choices: ['CNY', 'USD'] },
    format: { type: 'string', default: 'text', choices: ['text', 'markdown', 'json'] },
    json: { type: 'boolean', default: false },
  });

  if (args.help) {
    io.stdout(SUBCOMMAND_HELP.estimate);
    return 0;
  }

  let result;
  if (args.config) {
    result = loadEstimateFromJson(args.config);
  } else if (args.model) {
    result = buildSingleBatchEstimate({
      model: args.model,
      billingUnit: args['billing-unit'],
      unitPrice: args['unit-price'],
      shots: args.shots,
      duration: args.duration,
      refDuration: args['ref-duration'],
      retry: args.retry,
      sunkSub: args['sunk-sub'],
      currency: args.currency,
    });
  } else {
    result = buildDefaultDemo();
  }

  const fmt = args.json ? 'json' : args.format;
  if (fmt === 'json') {
    io.stdout(`${JSON.stringify(result, null, 2)}\n`);
  } else if (fmt === 'markdown') {
    io.stdout(`${formatEstimateMarkdown(result)}\n`);
  } else {
    io.stdout(`${formatEstimateText(result)}\n`);
  }
  return 0;
}

/**
 * Main CLI dispatcher.
 *
 * @param {string[]} argv
 * @param {{ stdout?: (s: string) => void, stderr?: (s: string) => void, env?: NodeJS.ProcessEnv, transport?: Function | null }} [options]
 * @returns {Promise<number>}
 */
export async function main(argv = process.argv.slice(2), options = {}) {
  const io = {
    stdout: options.stdout || ((s) => process.stdout.write(s)),
    stderr: options.stderr || ((s) => process.stderr.write(s)),
    env: options.env || process.env,
    transport: options.transport || null,
  };

  if (!argv || argv.length === 0) {
    io.stderr(ROOT_HELP);
    return 2;
  }

  const first = argv[0];
  if (first === '-h' || first === '--help') {
    io.stdout(ROOT_HELP);
    return 0;
  }
  if (first === '-v' || first === '--version') {
    io.stdout(`aiapio-kit ${VERSION}\n`);
    return 0;
  }

  const rest = argv.slice(1);
  try {
    if (first === 'verify') {
      return await handleVerify(rest, io);
    }
    if (first === 'init') {
      return handleInit(rest, io);
    }
    if (first === 'estimate') {
      return handleEstimate(rest, io);
    }
    io.stderr(`[ERROR] Unknown command ${JSON.stringify(first)}. Expected: verify, init, estimate.\n`);
    return 2;
  } catch (err) {
    io.stderr(`[ERROR] ${err instanceof Error ? err.message : String(err)}\n`);
    return 2;
  }
}

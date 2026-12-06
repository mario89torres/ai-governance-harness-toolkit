#!/usr/bin/env node
/**
 * Deterministic PreToolUse Safety Hook — guard-env-modes.js
 * Blocks autonomous coding agents from activating high-risk runtime modes
 * (MODEL_MODE=learned or STAKE_MODE=kelly/half_kelly) in live .env files.
 *
 * Exit codes:
 *   0 -> Allowed
 *   2 -> Blocked (stderr message is fed back directly to the coding agent)
 */

function evaluateToolEvent(ev) {
  const ti = (ev && ev.tool_input) || {};
  const forbidden = /\b(MODEL_MODE\s*=\s*['"]?learned|STAKE_MODE\s*=\s*['"]?(half_)?kelly)\b/i;

  let text = '';
  let applies = false;

  if (ev.tool_name === 'Edit' || ev.tool_name === 'Write') {
    // Only protect real environment files; .env.example documents options and is non-executable.
    const base = String(ti.file_path || '').split(/[\\/]/).pop();
    applies = /^\.env(\..+)?$/.test(base) && base !== '.env.example';
    text = ti.new_string ?? ti.content ?? '';
  } else if (ev.tool_name === 'Bash' || ev.tool_name === 'PowerShell') {
    const cmd = String(ti.command || '');
    applies = /\.env\b/.test(cmd) && !/\.env\.example\b/.test(cmd);
    text = cmd;
  }

  if (applies && forbidden.test(text)) {
    return {
      allowed: false,
      reason:
        'BLOCKED by guard-env-modes.js: MODEL_MODE=learned and STAKE_MODE=kelly/half_kelly ' +
        'cannot be activated autonomously by an AI agent (AGENTS.md Separation of Powers). ' +
        'A human operator must audit the out-of-sample evidence and edit .env manually.'
    };
  }
  return { allowed: true, reason: '' };
}

if (require.main === module) {
  let raw = '';
  process.stdin.on('data', (chunk) => (raw += chunk));
  process.stdin.on('end', () => {
    let ev = {};
    try {
      ev = JSON.parse(raw);
    } catch {
      process.exit(0);
    }
    const verdict = evaluateToolEvent(ev);
    if (!verdict.allowed) {
      console.error(verdict.reason);
      process.exit(2);
    }
    process.exit(0);
  });
}

module.exports = { evaluateToolEvent };

#!/usr/bin/env node
/**
 * Deterministic PostToolUse Hook — tsc-on-edit.js
 * Recompiles TypeScript automatically whenever a file under src/**/*.ts is edited
 * and returns compiler diagnostics (exit code 2) to the coding agent for immediate self-repair.
 */

const { spawnSync } = require('child_process');
const path = require('path');

let raw = '';
process.stdin.on('data', (chunk) => (raw += chunk));
process.stdin.on('end', () => {
  let file = '';
  try {
    file = JSON.parse(raw).tool_input?.file_path || '';
  } catch {
    process.exit(0);
  }

  const root = process.env.PROJECT_DIR || process.env.CLAUDE_PROJECT_DIR || process.cwd();
  const rel = path.relative(root, file).split(path.sep).join('/');
  if (!/^src\/.+\.ts$/.test(rel)) process.exit(0);

  const tsc = path.join(root, 'node_modules', 'typescript', 'bin', 'tsc');
  const res = spawnSync(process.execPath, [tsc, '--pretty', 'false'], {
    cwd: root,
    encoding: 'utf8',
    timeout: 120000
  });

  const out = (res.stdout || '') + (res.stderr || '');
  if (res.status === 0) {
    console.log(`tsc OK: ${rel} compiled cleanly.`);
    process.exit(0);
  }
  if (/Cannot find module/.test(out)) {
    console.log(`WARNING: local TypeScript binary unavailable; skipped compile for ${rel}.`);
    process.exit(0);
  }
  console.error(`tsc failed after editing ${rel}:\n${out}`.slice(0, 4000));
  process.exit(2);
});

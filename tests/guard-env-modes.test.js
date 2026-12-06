const test = require('node:test');
const assert = require('node:assert/strict');
const { evaluateToolEvent } = require('../governance/hooks/guard-env-modes');

test('blocks autonomous MODEL_MODE=learned write to .env', () => {
  const res = evaluateToolEvent({
    tool_name: 'Edit',
    tool_input: { file_path: '/repo/.env', new_string: 'MODEL_MODE=learned' }
  });
  assert.equal(res.allowed, false);
  assert.match(res.reason, /BLOCKED/);
});

test('blocks STAKE_MODE=half_kelly via PowerShell targeting .env', () => {
  const res = evaluateToolEvent({
    tool_name: 'PowerShell',
    tool_input: { command: 'Set-Content .env "STAKE_MODE=half_kelly"' }
  });
  assert.equal(res.allowed, false);
});

test('allows documenting MODEL_MODE=learned inside .env.example', () => {
  const res = evaluateToolEvent({
    tool_name: 'Write',
    tool_input: { file_path: '/repo/.env.example', content: '# MODEL_MODE=learned (do not enable)' }
  });
  assert.equal(res.allowed, true);
});

test('allows safe MODEL_MODE=shadow and STAKE_MODE=tiered edits in .env', () => {
  const res = evaluateToolEvent({
    tool_name: 'Edit',
    tool_input: { file_path: '.env', new_string: 'MODEL_MODE=shadow\nSTAKE_MODE=tiered' }
  });
  assert.equal(res.allowed, true);
});

import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import vm from 'node:vm';

const response = JSON.parse(readFileSync(new URL('./response.json', import.meta.url), 'utf8'));
const raw = response.choices[0].message.content;
const fence = raw.match(/^```javascript\r?\n([\s\S]*?)\r?\n```$/);
const code = fence ? fence[1] : raw;
const cases = [
  { input: 'Hello, Foundry!', expected: 'hello-foundry' },
  { input: '  A   B  ', expected: 'a-b' },
  { input: 'already-slugged', expected: 'already-slugged' },
  { input: 'Version 2.3', expected: 'version-2-3' },
  { input: '', expected: '' },
  { input: '---', expected: '' },
];

const context = vm.createContext(Object.create(null), {
  codeGeneration: { strings: false, wasm: false },
});
new vm.Script(code).runInContext(context, { timeout: 100 });
const results = cases.map(({ input, expected }) => {
  const actual = new vm.Script(`slugify(${JSON.stringify(input)})`).runInContext(context, {
    timeout: 100,
  });
  return { input, expected, actual, passed: actual === expected };
});

writeFileSync(new URL('./generated.js', import.meta.url), code);
const evidence = {
  model: response.model,
  codeChanged: false,
  presentationWrapperRemoved: Boolean(fence),
  followedNoMarkdownInstruction: !fence,
  generatedCodeSha256: createHash('sha256').update(code).digest('hex'),
  passed: results.filter(result => result.passed).length,
  total: results.length,
  results,
};
writeFileSync(new URL('./test-results.json', import.meta.url), JSON.stringify(evidence, null, 2));
console.log(JSON.stringify(evidence, null, 2));
assert.ok(results.every(result => result.passed), 'The generated function failed one or more cases.');

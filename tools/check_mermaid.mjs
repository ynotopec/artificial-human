// Validate every Mermaid diagram in README.md and index.html against the
// pinned mermaid version. Exits non-zero on the first unparsable diagram.
//
//   npm install
//   node tools/check_mermaid.mjs .
//
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { JSDOM } from 'jsdom';

const dom = new JSDOM('<!doctype html><html><body></body></html>', {
  pretendToBeVisual: true,
});
globalThis.window = dom.window;
globalThis.document = dom.window.document;
globalThis.navigator = dom.window.navigator;

const mermaid = (await import('mermaid')).default;
mermaid.initialize({ startOnLoad: false, securityLevel: 'loose' });

const repoDir = process.argv[2] ?? '.';

function fencedBlocks(text) {
  const out = [];
  const re = /```mermaid\n([\s\S]*?)```/g;
  let m;
  while ((m = re.exec(text)) !== null) out.push(m[1]);
  return out;
}

function htmlBlocks(html) {
  const doc = new JSDOM(html).window.document;
  return [...doc.querySelectorAll('.mermaid')].map((el) => el.textContent);
}

let total = 0;
let failures = 0;
for (const file of ['README.md', 'index.html']) {
  const raw = readFileSync(join(repoDir, file), 'utf8');
  const blocks = file.endsWith('.html') ? htmlBlocks(raw) : fencedBlocks(raw);
  for (const [i, block] of blocks.entries()) {
    total++;
    try {
      await mermaid.parse(block);
      console.log(`OK   ${file} [diagram ${i + 1}]`);
    } catch (err) {
      failures++;
      console.log(`FAIL ${file} [diagram ${i + 1}]: ${String(err.message ?? err).split('\n')[0]}`);
    }
  }
}

console.log(`\n${total - failures}/${total} diagrams parsed OK`);
process.exit(failures === 0 ? 0 : 1);

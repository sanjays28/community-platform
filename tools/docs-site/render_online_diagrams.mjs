// Renders docs/10-online-documents/diagrams/source/*.jsx to standalone SVG files.
// The sources are the diagrams that were embedded in the online BRD and PRD.
// Run: npm install --prefix tools/docs-site && npm run --prefix tools/docs-site diagrams
import { readdirSync, readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join, dirname, basename } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { transformSync } from 'esbuild';
import React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';

const here = dirname(fileURLToPath(import.meta.url));
const diagrams = join(here, '..', '..', 'docs', '10-online-documents', 'diagrams');
const src = join(diagrams, 'source');
const tmp = join(here, '.tmp');
mkdirSync(tmp, { recursive: true });

// Light palette; each SVG gets a white background so it reads in light and dark themes.
const colours = {
  'var(--cds-chart-axis)': '#6b7280',
  'var(--cds-text-primary)': '#1f2937',
  'var(--cds-text-secondary)': '#6b7280',
  'var(--cds-chart-reference-tint)': '#f3f4f6',
  'var(--cds-chart-categorical-1)': '#2563eb',
};

globalThis.React = React;
for (const file of readdirSync(src).filter((f) => f.endsWith('.jsx'))) {
  const name = basename(file, '.jsx');
  const js = transformSync(readFileSync(join(src, file), 'utf8'), {
    loader: 'jsx', format: 'esm', jsx: 'transform',
  }).code;
  const out = join(tmp, `${name}.mjs`);
  writeFileSync(out, js);
  const mod = await import(pathToFileURL(out).href);
  let svg = renderToStaticMarkup(mod.default());
  for (const [k, v] of Object.entries(colours)) svg = svg.split(k).join(v);
  svg = svg.replace(/ data-claude-[a-z-]+="[^"]*"/g, '');
  const vb = svg.match(/viewBox="0 0 (\d+) (\d+)"/);
  svg = svg.replace('<svg ', `<svg xmlns="http://www.w3.org/2000/svg" font-family="system-ui, -apple-system, Segoe UI, sans-serif" `)
           .replace('>', `><rect width="${vb[1]}" height="${vb[2]}" fill="#ffffff"/>`);
  writeFileSync(join(diagrams, `${name}.svg`), svg + '\n');
  console.log('wrote', `${name}.svg`);
}

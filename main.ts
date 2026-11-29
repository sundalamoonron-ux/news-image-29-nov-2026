// news-image-20261129 entry (Node 22, standard library only).
// The image is the whole entry: this program copies the newspaper front page
// in entry.png — six verified stories from Sunday 29 November 2026 — to
// /output/entry.png. It runs with no network and writes identical bytes on
// every run, because it only copies one fixed file.
//
// Local check:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const source = new URL('./entry.png', import.meta.url);

// Read once so a missing or truncated image fails loudly instead of
// producing a half-copied output, then check the gate's shape limits.
const bytes = readFileSync(source);
checkPicture(bytes);

mkdirSync(outDir, { recursive: true });
copyFileSync(source, join(outDir, 'entry.png'));
console.error(`copied entry.png (${bytes.length} bytes) to ${join(outDir, 'entry.png')}`);

// The gate takes a whole PNG or JPEG of at most 1 MiB and 1024 by 1024
// pixels. entry.png is a PNG: check its signature, its IHDR size, and its
// byte count here so a local run shows a problem before submission does.
function checkPicture(data: Buffer): void {
  const pngMagic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (data.length < 24 || !pngMagic.every((v, i) => data[i] === v)) {
    throw new Error('entry.png is not a PNG');
  }
  if (data.toString('ascii', 12, 16) !== 'IHDR') {
    throw new Error('entry.png has no IHDR chunk');
  }
  const width = data.readUInt32BE(16);
  const height = data.readUInt32BE(20);
  if (data.length > 1048576) throw new Error(`entry.png is ${data.length} bytes (max 1048576)`);
  if (width > 1024 || height > 1024) throw new Error(`entry.png is ${width}x${height} pixels (max 1024x1024)`);
}

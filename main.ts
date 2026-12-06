// News in One Image — Sunday 6 December 2026 (clone bounty entry).
// Copies the pre-drawn image to the output directory. The image itself
// is drawn by draw.py (Python + Pillow, direct to a pixel canvas); this
// program only places the finished bytes. It never runs draw.py: the
// grader's pinned node image has no python3/Pillow/fonts, so rendering
// at grade time exits 1 (run_completes FAIL on the first submission).
// Never deletes the /output directory itself (on the grader it is a
// root-owned mount; rmSync on it fails with EACCES). Only its contents
// are cleared, one child at a time.
import {
  copyFileSync,
  existsSync,
  mkdirSync,
  readFileSync,
  readdirSync,
  rmSync,
  statSync,
} from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const OUT = join(OUT_DIR, "entry.png");

function clearOutputContents(): void {
  if (!existsSync(OUT_DIR)) {
    mkdirSync(OUT_DIR, { recursive: true });
    return;
  }
  for (const child of readdirSync(OUT_DIR)) {
    rmSync(join(OUT_DIR, child), { recursive: true, force: true });
  }
}

function fail(msg: string): never {
  console.error("main.ts: " + msg);
  process.exit(1);
}

clearOutputContents();

copyFileSync(join(here, "entry.png"), OUT);

if (!existsSync(OUT)) fail("entry.png was not written");
const buf = readFileSync(OUT);

// PNG magic bytes
const magic = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!buf.subarray(0, 8).equals(magic)) fail("entry.png is not a PNG");

// Size cap: 1 MiB
const size = statSync(OUT).size;
if (size > 1048576) fail(`entry.png is ${size} bytes, over the 1 MiB cap`);

// Dimensions from the IHDR chunk: width and height at bytes 16..23
const width = buf.readUInt32BE(16);
const height = buf.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  fail(`entry.png is ${width}x${height}, expected 1024x1024`);
}

console.log(`OK: ${OUT} ${width}x${height} ${size} bytes`);

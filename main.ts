// Copies entry.png, the 27 November 2026 news-image entry, into the
// make.fun output directory. Node 22+, standard library only.
//
//   MAKEFUN_OUTPUT_DIR=/output node main.ts
//
// When MAKEFUN_OUTPUT_DIR is not set the copy goes to /output.
//
// The image is checked before it is copied: it must be a PNG, exactly
// 1024 by 1024 pixels, and no larger than 1 MiB. Anything that fails
// a check stops the run with a non-zero exit code and nothing is
// copied, so a bad image can never be submitted by accident.

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1024 * 1024;
const SIDE = 1024;

// The first eight bytes of every PNG file.
const PNG_HEAD = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

function fail(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

function checkImage(path: string): Buffer {
  let info;
  try {
    info = statSync(path);
  } catch {
    fail(`entry.png not found next to main.ts (${path})`);
  }
  if (info.size > MAX_BYTES) {
    fail(`entry.png is ${info.size} bytes, over the 1 MiB limit`);
  }

  const bytes = readFileSync(path);
  if (bytes.length < 33 || !bytes.subarray(0, 8).equals(PNG_HEAD)) {
    fail("entry.png is not a PNG file");
  }
  if (bytes.toString("ascii", 12, 16) !== "IHDR") {
    fail("entry.png has no IHDR chunk where one was expected");
  }
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width !== SIDE || height !== SIDE) {
    fail(`entry.png is ${width}x${height}, expected ${SIDE}x${SIDE}`);
  }
  return bytes;
}

function run(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const source = join(here, "entry.png");
  checkImage(source);

  const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
  mkdirSync(outDir, { recursive: true });
  const target = join(outDir, "entry.png");
  copyFileSync(source, target);
  const size = statSync(source).size;
  console.log(`main.ts: copied entry.png (${size} bytes) to ${target}`);
}

run();

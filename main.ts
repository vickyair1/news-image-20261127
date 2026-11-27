// Entrypoint for news-image-20261127: "The World in One Image".
//
// This program does NOT draw anything. It validates the shipped
// entry.png (PNG signature, IHDR dimensions at most 1024x1024, file
// size at most 1 MiB) and copies it to $MAKEFUN_OUTPUT_DIR/entry.png,
// falling back to ./output/entry.png when the variable is unset.
// It prints the destination path and exits non-zero if entry.png is
// missing or invalid.
//
// Node 22, erasable syntax only; uses only node:fs, node:path, node:url.
import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const SCRIPT_DIR = dirname(fileURLToPath(import.meta.url));
const SOURCE = join(SCRIPT_DIR, "entry.png");

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_DIMENSION = 1024;
const MAX_BYTES = 1024 * 1024;

function fail(message) {
  console.error("error: " + message);
  process.exit(1);
}

if (!existsSync(SOURCE)) {
  fail("entry.png not found next to main.ts");
}

const data = readFileSync(SOURCE);
if (data.length < 33 || !data.subarray(0, 8).equals(PNG_MAGIC)) {
  fail("entry.png is not a valid PNG file");
}
if (data.readUInt32BE(12) !== 0x49484452) {
  fail("entry.png has no IHDR chunk");
}
const width = data.readUInt32BE(16);
const height = data.readUInt32BE(20);
if (width > MAX_DIMENSION || height > MAX_DIMENSION) {
  fail("entry.png is " + width + "x" + height + ", over the 1024x1024 limit");
}
if (data.length > MAX_BYTES) {
  fail("entry.png is " + data.length + " bytes, over the 1 MiB limit");
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR
  ? resolve(process.env.MAKEFUN_OUTPUT_DIR)
  : resolve(SCRIPT_DIR, "output");
mkdirSync(outDir, { recursive: true });
const dest = join(outDir, "entry.png");
copyFileSync(SOURCE, dest);

const written = statSync(dest);
if (written.size !== data.length) {
  fail("copied file size does not match entry.png");
}
console.log("front page written to " + dest);

#!/usr/bin/env node
// Generate JSON Schema from TypeScript .d.ts files and validate JSON against it.
// Tools run through npx, so nothing is installed into the user's project.
//
//   node dts-schema.mjs generate <file.d.ts>... [--type Name] [--out-dir DIR]
//   node dts-schema.mjs validate <schema.json> <data.json>...

import { spawnSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync, writeFileSync, mkdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { basename, dirname, join, relative, resolve } from "node:path";

const GENERATOR = "ts-json-schema-generator@2";
const AJV = ["ajv-cli@5", "ajv-formats@3"];

function usage(code = 1) {
  console.error(`Usage:
  node dts-schema.mjs generate <file.d.ts>... [--type Name] [--out-dir DIR]
      Root type defaults to the file name in PascalCase (order-item.d.ts -> OrderItem).
      Output defaults to <dir of the file>/generated/<name>.schema.json.
  node dts-schema.mjs validate <schema.json> <data.json>...`);
  process.exit(code);
}

function quote(arg) {
  if (process.platform === "win32") return `"${arg.replace(/"/g, '\\"')}"`;
  return `'${arg.replace(/'/g, `'\\''`)}'`;
}

// npx is a .cmd shim on Windows, which Node only starts through a shell.
// Leave "npx" itself unquoted: a quoted npx.cmd resolves npm relative to the working directory.
function npx(args) {
  const cmd = ["npx", ...["--yes", ...args].map(quote)].join(" ");
  const res = spawnSync(cmd, { shell: true, encoding: "utf8", env: { ...process.env, npm_config_loglevel: "error" } });
  if (res.error) throw res.error;
  return res;
}

function pascalCase(fileName) {
  return fileName
    .replace(/\.d\.ts$|\.ts$/, "")
    .split(/[^A-Za-z0-9]+/)
    .filter(Boolean)
    .map((p) => p[0].toUpperCase() + p.slice(1))
    .join("");
}

// The generator drops a file-level comment that sits above imports, so carry it over by hand.
function headerComment(source) {
  const m = source.replace(/^﻿/, "").match(/^\s*\/\*\*?([\s\S]*?)\*\//);
  if (!m) return undefined;
  const text = m[1]
    .split(/\r?\n/)
    .map((l) => l.replace(/^\s*\* ?/, "").trimEnd())
    .filter((l) => !l.startsWith("@"))
    .join("\n")
    .trim();
  return text || undefined;
}

function generate(argv) {
  const files = [];
  let type;
  let outDir;
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--type") type = argv[++i];
    else if (argv[i] === "--out-dir") outDir = argv[++i];
    else if (argv[i].startsWith("--")) usage();
    else files.push(argv[i]);
  }
  if (!files.length || (type && files.length > 1)) usage();

  // Own tsconfig: the generator's built-in one requires @types/node and turns off strictNullChecks.
  const tmp = mkdtempSync(join(tmpdir(), "dts-schema-"));
  const tsconfig = join(tmp, "tsconfig.json");
  writeFileSync(
    tsconfig,
    JSON.stringify({ compilerOptions: { strict: true, noEmit: true, skipLibCheck: true, target: "ES2022", module: "commonjs", types: [] } }),
  );

  let failed = 0;
  try {
    for (const file of files) {
      const path = resolve(file);
      const root = type ?? pascalCase(basename(path));
      const dir = outDir ? resolve(outDir) : join(dirname(path), "generated");
      const out = join(dir, `${basename(path).replace(/\.d\.ts$|\.ts$/, "")}.schema.json`);
      mkdirSync(dir, { recursive: true });

      const res = npx([GENERATOR, "--path", path, "--type", root, "--tsconfig", tsconfig, "--out", out]);
      if (res.status !== 0) {
        failed++;
        const message = `${res.stderr}${res.stdout}`
          .split(/\r?\n/)
          .filter((l) => l.trim() && !/^\s+at /.test(l) && !/^npm (warn|notice)/.test(l))
          .join("\n");
        console.error(`FAIL ${file} (root type ${root})\n${message}\n`);
        continue;
      }

      const schema = JSON.parse(readFileSync(out, "utf8"));
      const header = headerComment(readFileSync(path, "utf8"));
      const src = relative(dirname(out), path).replace(/\\/g, "/");
      const result = {
        $schema: schema.$schema,
        $comment: `Generated from ${src} by ${GENERATOR}. Edit the .d.ts and regenerate; do not edit by hand.`,
        ...(header && !schema.description ? { description: header } : {}),
        ...schema,
      };
      writeFileSync(out, JSON.stringify(result, null, 2) + "\n");
      console.log(`OK   ${file} -> ${relative(process.cwd(), out)} (root ${root})`);
    }
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
  process.exit(failed ? 1 : 0);
}

function validate(argv) {
  const [schema, ...data] = argv;
  if (!schema || !data.length) usage();
  const args = AJV.flatMap((p) => ["-p", p]);
  args.push("ajv", "validate", "-s", schema, "-c", "ajv-formats", "--all-errors", "--errors=text");
  for (const d of data) args.push("-d", d);
  const res = npx(args);
  const output = `${res.stdout}${res.stderr}`
    .split(/\r?\n/)
    .filter((l) => l && !/^npm (warn|notice)/.test(l))
    .join("\n");
  console.log(output);
  process.exit(res.status ?? 1);
}

const [command, ...rest] = process.argv.slice(2);
if (command === "generate") generate(rest);
else if (command === "validate") validate(rest);
else usage(command ? 1 : 0);

#!/usr/bin/env node
import { readFileSync } from "node:fs";
import { GATES, Qubit } from "../index.js";

const pkg = JSON.parse(readFileSync(new URL("../package.json", import.meta.url), "utf8"));
const args = process.argv.slice(2);
const VERSION_FLAGS = ["-v", "-V", "--version", "--Version"];
const deg = (r) => (r * 180) / Math.PI;
const rad = (d) => (d * Math.PI) / 180;

function opt(names, def) {
  const i = args.findIndex((a) => names.includes(a));
  return i >= 0 && i + 1 < args.length ? args[i + 1] : def;
}

function gatesArg() {
  const i = args.findIndex((a) => a === "--gates" || a === "-g");
  if (i < 0) return [];
  const out = [];
  for (const a of args.slice(i + 1)) {
    if (a.startsWith("-")) break;
    out.push(a);
  }
  return out;
}

function usage() {
  console.log(`qubitz-js ${pkg.version}
usage: qubitz-js state   [--theta DEG] [--phi DEG] [--gates G ...]
       qubitz-js measure [--theta DEG] [--phi DEG] [--gates G ...] [--shots N]
       qubitz-js gates
       qubitz-js -v`);
}

if (args.some((a) => VERSION_FLAGS.includes(a))) {
  console.log(`qubitz-js ${pkg.version}`);
  process.exit(0);
}
const cmd = args[0];
if (!cmd || cmd === "-h" || cmd === "--help") { usage(); process.exit(0); }
if (cmd === "gates") { console.log(Object.keys(GATES).join(" ")); process.exit(0); }
if (cmd !== "state" && cmd !== "measure") { usage(); process.exit(2); }

let q;
try {
  q = Qubit.fromAngles(rad(Number(opt(["--theta"], 0))), rad(Number(opt(["--phi"], 0))));
  for (const g of gatesArg()) q.apply(g);
} catch (e) {
  console.error(`error: ${e.message}`);
  process.exit(2);
}
const [p0, p1] = q.probabilities();
const [x, y, z] = q.bloch();
const [th, ph] = q.angles();
const f = (v) => (v >= 0 ? "+" : "") + v.toFixed(3);
console.log(`Probabilities:  P(0) = ${(p0 * 100).toFixed(2)}%   P(1) = ${(p1 * 100).toFixed(2)}%`);
console.log(`Bloch vector: x = ${f(x)}  y = ${f(y)}  z = ${f(z)}`);
console.log(`Angles:       θ = ${deg(th).toFixed(1)}°   φ = ${deg(ph).toFixed(1)}°`);
if (cmd === "measure") {
  const shots = Math.max(1, Number(opt(["--shots", "-n"], 1000)));
  const [zeros, ones] = q.sample(shots);
  console.log(`\n${shots} measurements: 0 → ${zeros}, 1 → ${ones}`);
}

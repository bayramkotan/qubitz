import { test } from "node:test";
import assert from "node:assert/strict";
import { GATES, Qubit, rotateVector } from "../index.js";

const close = (a, b, tol = 1e-9) => a.every((x, i) => Math.abs(x - b[i]) < tol);

test("basis states", () => {
  assert.ok(close(Qubit.zero().bloch(), [0, 0, 1]));
  assert.ok(close(Qubit.one().bloch(), [0, 0, -1]));
});

test("X flips, H makes |+>", () => {
  assert.ok(close(Qubit.zero().apply("X").bloch(), [0, 0, -1]));
  const q = Qubit.zero().apply("H");
  assert.ok(close(q.bloch(), [1, 0, 0]));
  assert.ok(Math.abs(q.probabilities()[0] - 0.5) < 1e-12);
});

test("gate axis/angle matches matrix", () => {
  for (const [name, g] of Object.entries(GATES)) {
    for (const [th, ph] of [[0.3, 0], [1.2, 2], [2.5, 4.1]]) {
      const q = Qubit.fromAngles(th, ph);
      const anim = rotateVector(q.bloch(), g.axis, g.angle);
      assert.ok(close(anim, q.copy().apply(name).bloch()), name);
    }
  }
});

test("P(1) = 75% at theta = 120 degrees", () => {
  const q = Qubit.fromAngles((120 * Math.PI) / 180, 0);
  assert.ok(Math.abs(q.probabilities()[1] - 0.75) < 1e-12);
});

test("measure collapses, sample keeps state", () => {
  const q = new Qubit(1, 1);
  const [z, o] = q.sample(1000);
  assert.equal(z + o, 1000);
  assert.ok(close(q.bloch(), [1, 0, 0]));
  const r = q.measure();
  assert.equal(q.probabilities()[r], 1);
});

test("unknown gate throws", () => {
  assert.throws(() => Qubit.zero().apply("Q"));
});

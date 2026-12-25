import { test } from "node:test";
import { strict as assert } from "node:assert";
import { availableEnds } from "../src/slots.js";
test("limits selection to continuous slots and four hours", () => {
  const base = Date.parse("2030-01-01T10:00:00+03:00");
  const slots = Array.from({ length: 10 }, (_, i) => ({
    starts_at: new Date(base + i * 1800000).toISOString(),
    ends_at: new Date(base + (i + 1) * 1800000).toISOString(),
  }));
  assert.equal(availableEnds(slots, slots[0].starts_at, base - 1).length, 8);
  assert.equal(availableEnds(slots, slots[0].starts_at, base).length, 0);
  slots[2].starts_at = new Date(base + 4 * 1800000).toISOString();
  assert.equal(availableEnds(slots, slots[0].starts_at, base - 1).length, 2);
});

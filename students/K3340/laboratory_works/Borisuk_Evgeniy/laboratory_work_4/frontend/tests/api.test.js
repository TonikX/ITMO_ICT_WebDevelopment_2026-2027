import { test } from "node:test";
import assert from "node:assert/strict";
import { describeError, request, session } from "../src/api.js";
test("field validation", () =>
  assert.match(
    describeError({ email: ["Неверный формат"] }, 400),
    /Почта: Неверный формат/,
  ));
test("unauthorized response clears session", async (t) => {
  session.token = "sample";
  session.user = { id: 1 };
  t.mock.method(
    globalThis,
    "fetch",
    async () => new Response("{}", { status: 401 }),
  );
  await assert.rejects(request("/auth/users/me/"), /повторный вход/);
  assert.equal(session.token, "");
  assert.equal(session.user, null);
});

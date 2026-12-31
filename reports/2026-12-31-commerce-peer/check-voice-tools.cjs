"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const html = fs.readFileSync(path.join(__dirname, "voice-tools-lab.html"), "utf8");
const core = html.match(/<script id="voice-lifecycle">([\s\S]*?)<\/script>/);
assert.ok(core, "Missing shared browser state logic");
const demo = vm.runInNewContext(core[1] + "\nVoiceToolDemo;", {}, { timeout: 1000 });
const event = (type, id, extra = {}) => ({ type, id, ...extra });
const request = (id, owner = "function", tool = "place_order", revision = 1) =>
  event("request_call", id, { owner, tool, revision });
const imported = { type: "tools_loaded", tools: ["catalog_search", "place_order"] };
const approve = id => event("approve_business", id);
const protocol = id => event("approve_protocol", id, { requestId: "approval-" + id, approve: true });
const execute = id => event("execute_call", id);
const receipt = (id, extra = {}) => event("reconcile", id, {
  outcome: "order_confirmed", receiptId: "receipt-" + id,
  revision: 1, amountMinor: 12900, currency: "USD", ...extra,
});
const run = (...events) => events.reduce(demo.transition, demo.create());
const apply = (state, ...events) => events.reduce(demo.transition, state);
const denied = (state, next, code) => assert.throws(() => demo.transition(state, next),
  error => error instanceof demo.RuleError && error.message === code);
const running = () => run(request("c1"), approve("c1"), execute("c1"));
let passed = 0;
const test = (name, body) => {
  body();
  passed++;
  console.log("ok - " + name);
};

test("MCP writes require the actually imported tool, without a fallback executor", () => {
  denied(demo.create(), request("c1", "mcp"), "MCP_TOOL_NOT_IMPORTED");
  denied(run({ type: "tools_loaded", tools: ["catalog_search"] }),
    request("c1", "mcp"), "MCP_TOOL_NOT_IMPORTED");
});
test("function calls still need exact business approval without MCP approval events", () => {
  let state = run(request("c1"));
  denied(state, execute("c1"), "BUSINESS_AUTHORITY_MISSING");
  state = apply(state, approve("c1"), execute("c1"));
  assert.equal(state.calls.c1.status, "running");
});
test("MCP protocol approval is bound to the exact request and current business grant", () => {
  let state = run(imported, request("c1", "mcp"));
  denied(state, protocol("c1"), "BUSINESS_AUTHORITY_MISSING");
  state = apply(state, approve("c1"));
  denied(state, event("approve_protocol", "c1", { requestId: "approval-other", approve: true }),
    "WRONG_APPROVAL_REQUEST");
  denied(state, execute("c1"), "PROTOCOL_APPROVAL_PENDING");
  state = apply(state, protocol("c1"), execute("c1"));
  assert.equal(state.calls.c1.status, "running");
});
test("one server-turn approval is not inherited by a second write", () => {
  const state = run(imported, request("c1", "mcp"), approve("c1"), protocol("c1"),
    request("c3", "mcp"));
  denied(state, protocol("c3"), "BUSINESS_AUTHORITY_MISSING");
  denied(state, execute("c3"), "BUSINESS_AUTHORITY_MISSING");
});
test("quote changes invalidate unused authority and require a new scoped call", () => {
  let state = run(request("c1"), approve("c1"), { type: "quote_changed" });
  denied(state, execute("c1"), "BUSINESS_AUTHORITY_MISSING");
  denied(state, approve("c1"), "STALE_QUOTE");
  state = apply(state, request("c3", "function", "place_order", 2), approve("c3"), execute("c3"),
    receipt("c3", { revision: 2, amountMinor: 13900 }));
  assert.equal(demo.summarize(state).orders[0].revision, 2);
});
test("interruption revokes unused permission but cannot retract a running action", () => {
  const pending = run(request("c1"), approve("c1"), { type: "interrupt" });
  denied(pending, execute("c1"), "BUSINESS_AUTHORITY_MISSING");
  const active = apply(running(), { type: "interrupt" });
  assert.equal(active.calls.c1.status, "running");
  assert.equal(demo.summarize(active).unresolved[0], "c1");
  denied(active, event("deny_call", "c1"), "CANNOT_RETRACT_STARTED_CALL");
});
test("response completion waits for every call and does not establish an order", () => {
  let state = apply(running(), imported, request("c2", "mcp", "catalog_search"), execute("c2"),
    { type: "response_done", ids: ["c1", "c2"] });
  assert.equal(demo.summarize(state).canContinue, false);
  state = apply(state, event("finish_call", "c2"));
  assert.equal(demo.summarize(state).canContinue, false);
  state = apply(state, event("finish_call", "c1"));
  assert.equal(demo.summarize(state).canContinue, true);
  assert.equal(demo.summarize(state).orders.length, 0);
});
test("duplicate terminal events never consume another call's pending state", () => {
  let state = apply(running(), request("c2", "function", "catalog_search"), execute("c2"),
    { type: "response_done", ids: ["c1", "c2"] }, event("finish_call", "c2"));
  state = apply(state, event("finish_call", "c2"), event("finish_call", "c2"));
  assert.equal(demo.summarize(state).canContinue, false);
  assert.equal(state.calls.c1.status, "running");
});
test("response call identities discovered before their local records still block readiness", () => {
  let state = run({ type: "response_done", ids: ["c2"] });
  assert.equal(demo.summarize(state).canContinue, false);
  state = apply(state, request("c2", "function", "catalog_search"), execute("c2"),
    event("finish_call", "c2"));
  assert.equal(demo.summarize(state).canContinue, true);
});
test("response sets cannot omit observed calls or change after completion", () => {
  const active = running();
  denied(active, { type: "response_done", ids: [] }, "INCOMPLETE_RESPONSE_CALL_SET");
  const done = apply(active, { type: "response_done", ids: ["c1"] });
  denied(done, { type: "response_done", ids: ["c1", "c2"] }, "CONFLICTING_RESPONSE_COMPLETION");
});
test("replayed call records do not execute twice and conflicting payload identity rejects", () => {
  let state = apply(running(), request("c1"));
  assert.equal(Object.keys(state.calls).length, 1);
  denied(state, execute("c1"), "CALL_ALREADY_STARTED_OR_TERMINAL");
  denied(state, request("c1", "function", "catalog_search"), "CALL_ID_CONFLICT");
  state = apply(state, { type: "quote_changed" }, request("c1"));
  assert.equal(state.calls.c1.executionQuote.revision, 1);
});
test("transport failure leaves a purchase unknown and blocks a fresh call-ID reorder", () => {
  let state = apply(running(), { type: "response_done", ids: ["c1"] }, event("fail_call", "c1"));
  assert.equal(demo.summarize(state).canContinue, true);
  assert.equal(demo.summarize(state).unresolved[0], "c1");
  state = apply(state, { type: "interrupt" });
  denied(state, request("c3"), "WRONG_RESPONSE_CALL");
  const anotherCall = apply(running(), request("c3"), approve("c3"), event("fail_call", "c1"));
  denied(anotherCall, execute("c3"), "PURCHASE_INTENT_UNRESOLVED_OR_COMMITTED");
});
test("a read-only technical failure is not a purchase receipt", () => {
  const state = run(request("c2", "function", "catalog_search"), execute("c2"),
    { type: "response_done", ids: ["c2"] }, event("fail_call", "c2"));
  assert.equal(demo.summarize(state).canContinue, true);
  assert.equal(demo.summarize(state).orders.length, 0);
  assert.equal(demo.summarize(state).payment, "not_measured");
});
test("technical success is not native order evidence or payment evidence", () => {
  let state = apply(running(), event("finish_call", "c1"));
  assert.equal(demo.summarize(state).orders.length, 0);
  state = apply(state, receipt("c1"));
  assert.equal(demo.summarize(state).orders[0].ref, "receipt-c1");
  assert.equal(demo.summarize(state).payment, "not_measured");
});
test("native receipt must match the executed quote, amount and currency", () => {
  const state = running();
  for (const extra of [{ revision: 2 }, { amountMinor: 13900 }, { currency: "EUR" }]) {
    denied(state, receipt("c1", extra), "RECEIPT_SCOPE_MISMATCH");
  }
  assert.equal(state.calls.c1.receipt, null);
});
test("a late original-quote receipt cannot be relabeled as the customer's newer quote", () => {
  const state = apply(running(), { type: "quote_changed" }, { type: "interrupt" }, receipt("c1"));
  assert.equal(state.quote.revision, 2);
  assert.equal(demo.summarize(state).orders[0].revision, 1);
});
test("not-found is not definitive rejection; verified terminal rejection can release the intent", () => {
  let state = apply(running(), event("fail_call", "c1"));
  denied(state, receipt("c1", { outcome: "not_found" }), "NOT_A_DEFINITIVE_NATIVE_OUTCOME");
  state = apply(state, receipt("c1", { outcome: "order_rejected_final" }),
    request("c3"), approve("c3"), execute("c3"));
  assert.equal(state.calls.c3.status, "running");
  assert.equal(demo.summarize(state).unresolved[0], "c3");
});
test("a confirmed intent and conflicting receipt cannot silently become a second order", () => {
  let state = apply(running(), receipt("c1"), receipt("c1"), request("c3"), approve("c3"));
  assert.equal(demo.summarize(state).orders.length, 1);
  denied(state, execute("c3"), "PURCHASE_INTENT_UNRESOLVED_OR_COMMITTED");
  denied(state, receipt("c1", { receiptId: "different-receipt" }), "CONFLICTING_NATIVE_RECEIPT");
});
test("current imported-tool restrictions are rechecked at the illustrated execution boundary", () => {
  const state = run(imported, request("c1", "mcp"), approve("c1"), protocol("c1"),
    { type: "tools_loaded", tools: ["catalog_search"] });
  denied(state, execute("c1"), "MCP_TOOL_NOT_IMPORTED");
});
console.log(`${passed} offline voice-tool contract checks passed; no browser, audio or provider execution.`);

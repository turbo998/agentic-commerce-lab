"use strict";

// Dependency-free contract checks; live browser checks are recorded separately.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const source = fs.readFileSync(path.join(__dirname, "study.html"), "utf8");

class Element {
  constructor() {
    this.value = "";
    this.textContent = "";
    this.dataset = {};
    this.listeners = new Map();
    this.options = [];
    this.checked = false;
  }
  addEventListener(name, handler) {
    if (!this.listeners.has(name)) this.listeners.set(name, []);
    this.listeners.get(name).push(handler);
  }
  dispatchEvent(event) {
    for (const handler of this.listeners.get(event.type) || []) handler(event);
  }
  replaceChildren(...options) {
    this.options = options;
    this.value = options[0]?.value || "";
  }
  setAttribute(name, value) {
    if (name === "data-theme") this.dataset.theme = value;
    else this[name] = value;
  }
  click() {
    this.dispatchEvent({ type: "click" });
  }
}

const elements = new Map([...source.matchAll(/\bid="([^"]+)"/g)].map(match => [match[1], new Element()]));
for (const select of source.matchAll(/<select id="([^"]+)"[^>]*>([\s\S]*?)<\/select>/g)) {
  const options = [...select[2].matchAll(/<option value="([^"]+)">([^<]+)<\/option>/g)]
    .map(match => Object.assign(new Element(), { value: match[1], textContent: match[2] }));
  elements.get(select[1]).replaceChildren(...options);
}
const element = id => {
  assert.ok(elements.has(id), `Missing HTML control: ${id}`);
  return elements.get(id);
};
for (const data of source.matchAll(/<script type="application\/json" id="([^"]+)">([\s\S]*?)<\/script>/g)) {
  element(data[1]).textContent = data[2];
}
const context = vm.createContext({
  URLSearchParams,
  document: {
    documentElement: new Element(),
    getElementById: element,
    createElement: () => new Element(),
  },
  window: {
    location: { search: "", hash: "#grounding-fanout-budget" },
    matchMedia: () => ({ matches: false }),
    addEventListener: () => {},
  },
});
for (const script of source.matchAll(/<script>([\s\S]*?)<\/script>/g)) {
  vm.runInContext(script[1], context, { timeout: 1000 });
}
const put = (id, value) => {
  element(id).value = value;
  element(id).dispatchEvent({ type: "input" });
};
const result = () => element("fanout-result").textContent;
let passed = 0;
const test = (name, body) => {
  body();
  passed++;
  console.log(`ok - ${name}`);
};

test("missing costs and missing reservations stay unknown", () => {
  assert.match(element("total").textContent, /not_measured/);
  assert.equal(result(), "not_evaluated");
  put("fanout-budget", ".02");
  put("fanout-requests", "2");
  assert.equal(result(), "not_evaluated");
});
test("basic versus auto reserves the allowed depth", () => {
  put("fanout-outstanding", "0");
  assert.match(result(), /^PASS/);
  assert.match(element("fanout-message").textContent, /0\.016000/);
  put("fanout-mode", "auto");
  assert.match(result(), /^BLOCK/);
  assert.match(element("fanout-message").textContent, /0\.032000/);
});
test("equal budget passes but outstanding work counts", () => {
  put("fanout-budget", ".032");
  assert.match(result(), /^PASS/);
  put("fanout-outstanding", ".001");
  assert.match(result(), /^BLOCK/);
  assert.match(element("fanout-message").textContent, /0\.033000/);
});
test("negative, overprecision and unsafe amounts reject", () => {
  for (const invalid of ["-1", "0.0000001", "9007199254740991"]) {
    put("fanout-outstanding", invalid);
    assert.equal(result(), "not_evaluated");
  }
  put("fanout-outstanding", "0");
  put("fanout-requests", "9007199254740991");
  assert.equal(result(), "not_evaluated");
});
test("zero and fractional request counts reject; clearing invalidates", () => {
  for (const invalid of ["0", "1.5", "-1"]) {
    put("fanout-requests", invalid);
    assert.equal(result(), "not_evaluated");
  }
  put("fanout-requests", "2");
  put("fanout-budget", "");
  assert.equal(result(), "not_evaluated");
});
test("monthly decimal costs accept leading-dot notation without losing cents", () => {
  for (const id of ["platform", "model", "payments", "operations", "review", "incentives"]) put(id, "0");
  put("platform", ".10");
  put("model", ".20");
  put("orders", "2");
  assert.equal(element("total").textContent, "Synthetic monthly total: USD 0.30");
  assert.equal(element("unit").textContent, "Synthetic cost per verified outcome: USD 0.15");
  put("orders", "0");
  assert.match(element("unit").textContent, /not_measured/);
  put("model", "");
  assert.match(element("total").textContent, /not_measured/);
});
test("every declared topic has distinct rendered cases", () => {
  for (const option of element("topic").options) {
    element("topic").value = option.value;
    element("topic").dispatchEvent({ type: "change" });
    const decisions = new Set();
    for (let index = 0; index < element("scenario").options.length; index++) {
      element("scenario").value = String(index);
      element("scenario").dispatchEvent({ type: "change" });
      decisions.add(element("case-decision").textContent);
    }
    assert.equal(decisions.size, element("scenario").options.length, option.value);
    assert.equal(element("diagram").href, `${option.value}/architecture.svg`);
  }
});
test("budget rate matches the sealed official price snapshot", () => {
  const price = JSON.parse(fs.readFileSync(path.join(__dirname, "grounding-fanout-budget", "price-evidence.json")));
  const micros = vm.runInContext("tavilyCreditUsdMicros", context);
  assert.equal(micros, Number(price.rates.tavily_payg_per_credit.value) * 1000000);
});
test("procurement missing quantities are not zero", () => {
  assert.equal(element("proc-result").textContent, "not_evaluated");
  put("proc-requested", "5");
  put("proc-accepted", "3");
  assert.equal(element("proc-result").textContent, "not_evaluated");
});
test("partial quantity requires review unless assumed policy permits a residual proposal", () => {
  put("proc-rejected", "2");
  assert.equal(element("proc-result").textContent, "PARTIAL_NEEDS_BUYER_REVIEW");
  element("proc-partial").checked = true;
  element("proc-partial").dispatchEvent({ type: "input" });
  assert.equal(element("proc-result").textContent, "PARTIAL_RESIDUAL_PROPOSAL_ONLY");
  assert.match(element("proc-message").textContent, /residual requested quantity: 2/);
  assert.match(element("proc-message").textContent, /not payment\/delivery/);
});
test("full, rejected, inconsistent and unsafe quantities never imply payment", () => {
  put("proc-accepted", "5");
  put("proc-rejected", "0");
  assert.equal(element("proc-result").textContent, "ACCEPTED_QUANTITY_ONLY");
  put("proc-accepted", "0");
  put("proc-rejected", "5");
  assert.equal(element("proc-result").textContent, "REJECTED_QUANTITY_ONLY");
  put("proc-rejected", "4");
  assert.equal(element("proc-result").textContent, "INCONSISTENT_QUANTITIES");
  for (const invalid of ["-1", "1.5"]) {
    put("proc-accepted", invalid);
    assert.equal(element("proc-result").textContent, "not_evaluated");
  }
  put("proc-requested", "9007199254740991");
  put("proc-accepted", "9007199254740991");
  put("proc-rejected", "1");
  assert.equal(element("proc-result").textContent, "not_evaluated");
});
test("access recovery requires current evidence and exact approval", () => {
  assert.equal(element("access-result").textContent, "NEEDS_EVIDENCE");
  for (const name of ["grant", "scope", "projection", "runtime"]) put("access-" + name, "yes");
  assert.equal(element("access-result").textContent, "REPAIR_REVIEW_REQUIRED");
  put("access-approval", "yes");
  assert.equal(element("access-result").textContent, "SCOPED_REPAIR_PROPOSAL_ONLY");
  assert.match(element("access-message").textContent, /does not execute APIs or grant access/);
});
test("recharge and global edits never become local repairs", () => {
  for (const action of ["recharge", "global-product", "unexpected"]) {
    put("access-action", action);
    assert.equal(element("access-result").textContent, "OUT_OF_SCOPE");
  }
  put("access-action", "local-projection");
});
test("known access denials and runtime policy cannot be overridden by payment", () => {
  for (const [name, expected] of [
    ["scope", "SCOPE_DENIED"],
    ["grant", "NO_ACTIVE_GRANT_EVIDENCE"],
    ["runtime", "RUNTIME_OWNER_REVIEW"],
    ["projection", "NO_PROJECTION_REPAIR_INDICATED"],
    ["approval", "REPAIR_REVIEW_REQUIRED"],
  ]) {
    put("access-" + name, "no");
    assert.equal(element("access-result").textContent, expected);
    put("access-" + name, "yes");
  }
  put("access-scope", "unknown");
  assert.equal(element("access-result").textContent, "NEEDS_EVIDENCE");
});
test("visual query paths stay unknown until their profile and encoder contract are declared", () => {
  assert.equal(element("visual-result").textContent, "NEEDS_EVIDENCE");
  put("visual-profile", "caption-text-only");
  put("visual-query", "image");
  put("visual-adapter", "multimodal");
  assert.equal(element("visual-result").textContent, "NEEDS_EVIDENCE");
});
test("caption-text-only profile does not silently accept raw image vectors", () => {
  put("visual-space", "matches");
  assert.equal(element("visual-result").textContent, "QUERY_ADAPTER_MISMATCH");
  put("visual-adapter", "caption-text");
  assert.equal(element("visual-result").textContent, "ASSUMED_TEXT_PROXY_PATH");
  assert.match(element("visual-message").textContent, /lossy/);
});
test("text retrieval over captions is distinct from a native multimodal query path", () => {
  put("visual-query", "text");
  put("visual-adapter", "text");
  assert.equal(element("visual-result").textContent, "ASSUMED_TEXT_RETRIEVAL_PATH");
  put("visual-profile", "multimodal");
  assert.equal(element("visual-result").textContent, "QUERY_ADAPTER_MISMATCH");
  put("visual-adapter", "multimodal");
  assert.equal(element("visual-result").textContent, "ASSUMED_MULTIMODAL_RETRIEVAL_PATH");
});
test("different or unknown embedding spaces never become compatible through dimension assumptions", () => {
  put("visual-space", "differs");
  assert.equal(element("visual-result").textContent, "REEMBED_OR_USE_COMPATIBLE_QUERY");
  put("visual-space", "unknown");
  assert.equal(element("visual-result").textContent, "NEEDS_EVIDENCE");
  put("visual-space", "matches");
});
test("combined image-text input requires its own documented method", () => {
  put("visual-query", "image-text");
  assert.equal(element("visual-result").textContent, "NEEDS_COMBINED_INPUT_CONTRACT");
  put("visual-combined", "no");
  assert.equal(element("visual-result").textContent, "NEEDS_COMBINED_INPUT_CONTRACT");
  put("visual-combined", "yes");
  assert.equal(element("visual-result").textContent, "ASSUMED_MULTIMODAL_RETRIEVAL_PATH");
});
test("invalid query-adapter configuration has an explicit error, not a default pass", () => {
  put("visual-adapter", "anything");
  assert.equal(element("visual-result").textContent, "INVALID_CONFIGURATION");
  put("visual-adapter", "unknown");
  assert.equal(element("visual-result").textContent, "NEEDS_EVIDENCE");
});
test("marketing headroom preserves missing counts instead of inventing free capacity", () => {
  assert.equal(element("out-result").textContent, "NEEDS_EVIDENCE");
  put("out-current", "99");
  put("out-tier", "100");
  put("out-new", "2");
  put("out-scheduled", "10");
  put("out-cap-mode", "unset");
  assert.equal(element("out-result").textContent, "NEEDS_EVIDENCE");
});
test("scheduled non-marketing changes do not free current tier headroom", () => {
  put("out-reserved", "0");
  assert.equal(element("out-result").textContent, "TIER_UPGRADE_RISK");
  assert.match(element("out-message").textContent, /101/);
});
test("native maximum above the tier does not prevent tier exposure, while its own overflow is distinct", () => {
  put("out-cap-mode", "set");
  put("out-cap", "150");
  assert.equal(element("out-result").textContent, "TIER_UPGRADE_RISK");
  put("out-cap", "100");
  assert.equal(element("out-result").textContent, "NATIVE_MAX_PARTIAL_RISK");
  put("out-new", "1");
  assert.equal(element("out-result").textContent, "WITHIN_DECLARED_CURRENT_TIER");
});
test("outstanding promotions count but capacity never becomes sending consent", () => {
  put("out-reserved", "1");
  assert.equal(element("out-result").textContent, "NATIVE_MAX_PARTIAL_RISK");
  put("out-reserved", "0");
  assert.equal(element("out-result").textContent, "WITHIN_DECLARED_CURRENT_TIER");
  assert.match(element("out-message").textContent, /No consent or sending authority/);
});
test("invalid maximums, inconsistent counts and unsafe sums reject explicitly", () => {
  put("out-cap", "99");
  assert.equal(element("out-result").textContent, "INVALID_NATIVE_MAX");
  put("out-cap", "100");
  put("out-scheduled", "100");
  assert.equal(element("out-result").textContent, "INVALID_COUNTS");
  put("out-scheduled", "0");
  put("out-current", "9007199254740991");
  assert.equal(element("out-result").textContent, "INVALID_COUNTS");
});
test("already exceeded tier does not become a refund or rollback through scheduled demotion", () => {
  put("out-current", "101");
  put("out-scheduled", "10");
  put("out-cap-mode", "unset");
  put("out-new", "0");
  assert.equal(element("out-result").textContent, "CURRENT_TIER_ALREADY_EXCEEDED");
  put("out-current", "");
  assert.equal(element("out-result").textContent, "NEEDS_EVIDENCE");
});
test("unknown handoff ownership does not become an active human or a settled commercial outcome", () => {
  assert.equal(element("handoff-result").textContent, "VERIFY_NATIVE_OWNER");
  assert.equal(element("handoff-recovery").textContent, "NEEDS_COMMERCIAL_EVIDENCE");
});
test("pending handoff preserves original commercial intent rather than cancelling or restarting it", () => {
  put("handoff-owner", "bot");
  put("handoff-transfer", "requested");
  put("handoff-human", "no");
  put("handoff-commercial", "yes");
  assert.equal(element("handoff-result").textContent, "BOT_CONTROL_VERIFY_HANDOFF");
  assert.equal(element("handoff-recovery").textContent, "PRESERVE_AND_RECONCILE_ORIGINAL_INTENTS");
});
test("hub control, no human and unverified human are distinct from confirmed engagement", () => {
  put("handoff-owner", "hub");
  assert.equal(element("handoff-result").textContent, "HUB_ACTIVE_WAITING_FOR_HUMAN");
  put("handoff-human", "unknown");
  assert.equal(element("handoff-result").textContent, "HUB_ACTIVE_ENGAGEMENT_UNVERIFIED");
  put("handoff-human", "yes");
  assert.equal(element("handoff-result").textContent, "HUMAN_ENGAGEMENT_CONFIRMED");
  assert.equal(element("handoff-recovery").textContent, "PRESERVE_AND_RECONCILE_ORIGINAL_INTENTS");
});
test("a failed request does not override an observed hub owner or restore bot control", () => {
  put("handoff-human", "no");
  put("handoff-transfer", "failed");
  assert.equal(element("handoff-result").textContent, "HUB_ACTIVE_WAITING_FOR_HUMAN");
  assert.match(element("handoff-message").textContent, /不自动回Bot/);
});
test("release waits for native assignment and conflicting human evidence requires reconciliation", () => {
  put("handoff-owner", "released");
  assert.equal(element("handoff-result").textContent, "WAIT_FOR_NATIVE_DEFAULT_ASSIGNMENT");
  put("handoff-owner", "bot");
  put("handoff-human", "yes");
  assert.equal(element("handoff-result").textContent, "CONFLICT_RECONCILE");
});
test("no pending intent is not payment evidence and invalid handoff state cannot retain a success", () => {
  put("handoff-commercial", "no");
  assert.equal(element("handoff-recovery").textContent, "NO_PENDING_INTENT_DECLARED_NOT_SETTLEMENT_PROOF");
  put("handoff-owner", "anything");
  assert.equal(element("handoff-result").textContent, "INVALID_HANDOFF_STATE");
  assert.equal(element("handoff-recovery").textContent, "NEEDS_COMMERCIAL_EVIDENCE");
});
const reasoningEvidence = JSON.parse(fs.readFileSync(
  path.join(__dirname, "reasoning-credit-accounting", "price-evidence.json"), "utf8"));
const reasoningFixture = reasoningEvidence.official_illustrative_fixture;
const fixtureTotal = name => reasoningFixture.calls.reduce((sum, call) => sum + call[name], 0);
test("reasoning costs do not infer scope or missing token counts", () => {
  assert.equal(element("reason-status").textContent, "NEEDS_EVIDENCE");
  put("reason-scope", "metered-standard-reasoning");
  put("reason-input", String(fixtureTotal("input_tokens_including_cache_read")));
  put("reason-cache", String(fixtureTotal("cache_read_input_tokens")));
  assert.equal(element("reason-status").textContent, "NEEDS_EVIDENCE");
});
test("the sealed official illustrative calls yield141 premium credits, not a complete bill", () => {
  put("reason-output", String(fixtureTotal("output_tokens_including_reasoning")));
  assert.equal(element("reason-status").textContent, "PREMIUM_ONLY_TOTAL_UNKNOWN");
  assert.match(element("reason-premium").textContent,
    new RegExp(reasoningFixture.expected_premium_credits + "\\.0000$"));
  assert.match(element("reason-total").textContent, /unknown$/);
});
test("verified feature subtotal is added without double-counting cache writes or reasoning output", () => {
  put("reason-feature", reasoningFixture.composition_assumption.feature_subtotal_credits);
  assert.equal(element("reason-status").textContent, "SYNTHETIC_CREDIT_ESTIMATE");
  assert.match(element("reason-total").textContent,
    new RegExp(reasoningFixture.composition_assumption.expected_feature_plus_premium_credits + "\\.0000$"));
  assert.match(element("reason-message").textContent, new RegExp(String(reasoningFixture.expected_billed_tokens)));
  put("reason-feature", ".13");
  assert.match(element("reason-total").textContent, /141\.1300$/);
});
test("outside billing contexts are not silently priced as this example or zero", () => {
  put("reason-scope", "outside");
  assert.equal(element("reason-status").textContent, "NEEDS_SCOPE_SPECIFIC_PRICING");
  assert.match(element("reason-premium").textContent, /unknown$/);
  assert.match(element("reason-total").textContent, /unknown$/);
  put("reason-scope", "metered-standard-reasoning");
});
test("invalid cache subsets, unsafe token products and overprecision clear prior totals", () => {
  put("reason-input", "10");
  put("reason-cache", "11");
  assert.equal(element("reason-status").textContent, "INVALID_TOKEN_COUNTS");
  assert.match(element("reason-total").textContent, /unknown$/);
  put("reason-input", "9007199254740991");
  put("reason-cache", "0");
  put("reason-output", "0");
  assert.equal(element("reason-status").textContent, "INVALID_TOKEN_COUNTS");
  put("reason-input", "10");
  put("reason-feature", "0.12345");
  assert.equal(element("reason-status").textContent, "INVALID_FEATURE_CREDITS");
  assert.match(element("reason-total").textContent, /unknown$/);
});
test("explicit zero counts can calculate but clearing them restores uncertainty", () => {
  put("reason-input", "0");
  put("reason-output", "0");
  put("reason-feature", "0");
  assert.equal(element("reason-status").textContent, "SYNTHETIC_CREDIT_ESTIMATE");
  assert.match(element("reason-total").textContent, /0\.0000$/);
  put("reason-input", "");
  assert.equal(element("reason-status").textContent, "NEEDS_EVIDENCE");
  assert.match(element("reason-total").textContent, /unknown$/);
});
test("multi-room structure never invents occupancies from missing data or link counts", () => {
  assert.equal(element("mrt-result").textContent, "NEEDS_MRT_EVIDENCE");
  put("mrt-context", "matched");
  put("mrt-mor", "same");
  put("mrt-terms", "reviewed");
  assert.equal(element("mrt-result").textContent, "NEEDS_MRT_EVIDENCE");
});
test("the documented MRT boundary admits eight rooms structurally and rejects nine", () => {
  put("mrt-rooms", "8");
  assert.equal(element("mrt-result").textContent, "MRT_STRUCTURE_PROPOSAL_ONLY");
  put("mrt-rooms", "9");
  assert.equal(element("mrt-result").textContent, "MRT_ROOM_LIMIT_EXCEEDED");
  put("mrt-rooms", "8");
});
test("mixed merchants and shopping contexts cannot be fixed by display changes", () => {
  put("mrt-mor", "mixed");
  assert.equal(element("mrt-result").textContent, "INCOMPATIBLE_MERCHANT_OF_RECORD");
  put("mrt-mor", "same");
  put("mrt-context", "mixed");
  assert.equal(element("mrt-result").textContent, "REFRESH_CONSISTENT_QUOTES");
  put("mrt-context", "matched");
});
test("per-room terms must be reviewed and missing state invalidates prior structure proposals", () => {
  put("mrt-terms", "not-reviewed");
  assert.equal(element("mrt-result").textContent, "REVIEW_EACH_ROOM_TERMS");
  put("mrt-terms", "unknown");
  assert.equal(element("mrt-result").textContent, "NEEDS_MRT_EVIDENCE");
  put("mrt-terms", "reviewed");
  assert.equal(element("mrt-result").textContent, "MRT_STRUCTURE_PROPOSAL_ONLY");
  assert.match(element("mrt-message").textContent, /Not availability, reservation or payment/);
});
test("invalid or cleared room counts never become a valid empty booking", () => {
  for (const value of ["0", "-1", "1.5", "9007199254740992"]) {
    put("mrt-rooms", value);
    assert.equal(element("mrt-result").textContent, "INVALID_MRT_ROOM_COUNT");
  }
  put("mrt-rooms", "");
  assert.equal(element("mrt-result").textContent, "NEEDS_MRT_EVIDENCE");
});
test("contract evidence profile does not infer a field method or API from missing data", () => {
  assert.equal(element("cu-result").textContent, "NEEDS_CU_EVIDENCE");
  put("cu-api", "ga");
  assert.equal(element("cu-result").textContent, "NEEDS_CU_EVIDENCE");
});
test("generated fields can be triaged with sources without becoming legal approval", () => {
  put("cu-method", "generate");
  put("cu-grounding", "present");
  put("cu-packet", "complete");
  assert.equal(element("cu-result").textContent, "TRIAGE_PROPOSAL_ONLY");
  assert.match(element("cu-message").textContent, /No legal or commercial execution authority/);
});
test("source-enabled generate fields are not labeled-training fields in either CU profile", () => {
  put("cu-purpose", "training");
  assert.equal(element("cu-result").textContent, "GENERATE_LABELED_TRAINING_NOT_SUPPORTED");
  put("cu-api", "preview");
  assert.equal(element("cu-result").textContent, "GENERATE_LABELED_TRAINING_NOT_SUPPORTED");
});
test("preview training notes preserve design-time sample storage and advanced-rate scope", () => {
  put("cu-method", "extract");
  assert.equal(element("cu-result").textContent, "LABELED_TRAINING_WORKFLOW_PROPOSAL");
  assert.match(element("cu-profile-note").textContent, /stay in project storage/);
  assert.match(element("cu-profile-note").textContent, /advanced contextualization/);
  put("cu-api", "ga");
  assert.equal(element("cu-result").textContent, "LABELED_TRAINING_WORKFLOW_PROPOSAL");
  assert.match(element("cu-profile-note").textContent, /do not assume preview/);
});
test("one grounded field cannot establish a complete governing document packet", () => {
  put("cu-purpose", "triage");
  put("cu-packet", "incomplete");
  assert.equal(element("cu-result").textContent, "LOCAL_FIELD_ONLY_NO_PACKET_CONCLUSION");
  put("cu-grounding", "missing");
  put("cu-packet", "complete");
  assert.equal(element("cu-result").textContent, "SOURCE_REVIEW_REQUIRED");
});
test("unknown grounding and invalid method never retain a previous triage success", () => {
  put("cu-grounding", "unknown");
  assert.equal(element("cu-result").textContent, "NEEDS_CU_EVIDENCE");
  put("cu-method", "anything");
  assert.equal(element("cu-result").textContent, "INVALID_CU_PROFILE");
});
const sealedCaseProof = JSON.parse(fs.readFileSync(
  path.join(__dirname, "renewal-case-ledger", "functional-proof.json"), "utf8"));
test("embedded case traces exactly match sealed local observations rather than invented results", () => {
  const embedded = JSON.parse(element("ledger-proof-data").textContent);
  assert.deepEqual(embedded, { checks: sealedCaseProof.checks, observations: sealedCaseProof.observations });
  for (const [key, observation] of Object.entries(sealedCaseProof.observations)) {
    put("ledger-trace", key);
    assert.deepEqual(JSON.parse(element("ledger-observation").textContent), observation);
  }
});
test("invalid trace selection clears the prior observation instead of retaining a result", () => {
  put("ledger-trace", "unknown-trace");
  assert.match(element("ledger-observation").textContent, /^UNKNOWN_TRACE/);
});
console.log(`${passed} study contract checks passed; this is not browser or provider execution.`);

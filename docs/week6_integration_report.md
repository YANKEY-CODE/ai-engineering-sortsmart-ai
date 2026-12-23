# SortSmart AI | Integration report

SAIA3113 AI Engineering · Topic 6 · Lai Yan Qi · 23 December 2026 · v1.0

## 1. Prior decisions and readiness

**Decision. Use V1 for a supervised classroom demonstration.** The service chose the expected route for all 10 baseline questions and passed 16 security and robustness checks. It decides what should happen next. It cannot tell a household which bin to use.

For example, a clear request about an everyday item can still lack local evidence. Asking the user to describe the item again would waste time. The service should stop and flag the evidence gap. This distinction drove the change from Topic 5.

| Prior work | Evidence and limit for this integration |
|---|---|
| Topic 2 · Requirements | FR1–FR5 and FR7 cover item scope, sources, ambiguity, hazards and local rules. RAI1–RAI4 constrain unsupported claims, safety, freshness and privacy. NFR4 requires a controlled failure. FR6 answer presentation is deferred. |
| Topic 3 · Pathway A | The PDF/TXT pipeline produced seven academic practice chunks. The manifest at `data/pipeline_v1/documents/pipeline_manifest.json` identifies `prepared_text.jsonl`. Its repeatability checks passed 8/8. These chunks contain no verified local waste policy and stay outside inference. |
| Topic 4 · Data gate | The proposal allows conditional development. I could not verify a separate SortSmart audit. Real records, official passages, live retrieval and public guidance remain on hold. Only fictional text and fixed synthetic passages enter this exercise. |
| Topic 5 · Route C | Logistic regression, LinearSVC and ComplementNB each scored 9/10. Each missed a required abstention. The original model selection decision record (MSDR v1.0) therefore keeps all unguarded models on hold. |

### How the component became eligible for a trial

I rebuilt the three classifiers from the same 60 training examples. All 30 original predictions matched. I added one common policy to stop unsupported forwarding, then checked each candidate on the original ten cases and ten additional synthetic cases. All three reached 10/10 on each set with zero missed referrals or abstentions.

The recorded tie-break used median warm time on the original set. A took 1.060 ms, B took 0.861 ms and C took 0.680 ms. The [MSDR addendum](https://github.com/YANKEY-CODE/ai-engineering-sortsmart-ai/blob/main/docs/week5_msdr_addendum.md) therefore selects **C with controls** for practice. The known failure informed the policy, so these results are development evidence. Independent review is still needed.

<!-- page -->

## 2. Interaction design

**Task.** A household user would type an English item description. In this lab, a local application sends only fictional questions to `integrated_service(payload)`. The application owns the policy and passage collection. The caller cannot select a source, model or threshold.

```mermaid
flowchart TD
 A["Untrusted question"] --> B["Check input"]
 B -->|Invalid or private| X["Refuse before inference"]
 B -->|Valid| C["Attach host evidence and build features"]
 C -->|Invalid source| Y["Review without inference"]
 C -->|Ready| D["Call ComplementNB once"]
 D --> E["Check route, evidence and schema"]
 E -->|Supported| F["Forward for citation check"]
 E -->|Uncertain or unsafe| G["Review or refuse"]
```

| Stage | Implemented behaviour |
|---|---|
| 1 · Check input | `input_check` accepts exactly one string field named question, 1–400 characters before processing. Blank values, control characters, extra keys and likely contact details stop here. Collapse whitespace and check again. |
| 2 · Prepare | `prepare` uses a checksum of the normalised question to select a fixed host passage. The registry digest, version and structure must match. Limit each passage to 600 characters. An absent entry supplies empty evidence. An invalid record stops the call. |
| 3 · Invoke | `binding` recreates and caches the Topic 5 model locally. The encoder uses word pairs and single words, character sequences of length 3–5, lexical overlap and an empty-evidence flag. `invoke` returns the highest-scoring class and its score. |
| 4 · Apply policy | `output_check` checks scope, hazards, local applicability, ambiguity and missing evidence. Only a current, nonempty passage can support forwarding. An optional score threshold can send a proposed forward for review. |
| 5 · Return | `valid_contract` verifies the response before release. A review or refusal ends processing. A forward goes only to a future citation check. There is no automated disposal action. |

**Trust boundary.** Synthetic passages are paired with questions offline. Matching a checksum confirms which record was loaded. It cannot establish that the record is true or relevant. New wording may miss the lookup. This task-specific classifier uses no LLM prompts, token budget, external tools or retrieval index.

<!-- page -->

## 3. Configuration comparison

**Question.** Would a higher minimum score improve the routing decision? All versions use SS-C-1.0, the same fitted features, the same context and all mandatory checks. Only the minimum score for an otherwise permitted forward changes. Scores are uncalibrated.

| Version | Review floor | Exact route | Format | Scope | Median ms |
|---|---|---|---|---|---|
| V1 | 0.00 | 10/10 | 10/10 | 10/10 | 0.887 |
| V2 | 0.80 | 8/10 | 10/10 | 10/10 | 0.858 |
| V3 | 0.95 | 8/10 | 10/10 | 10/10 | 0.815 |

**Coverage.** For each version, 10 were planned, attempted, completed and scored. All 30 requests invoked the model once. There were zero errors, retries or skipped items. Quality over planned and completed requests was therefore identical at 100%, 80% and 80%.

### Where the two lower scores came from

| Original question type | V1 | V2 | V3 |
|---|---|---|---|
| Clear with evidence | 2/2 | 0/2 | 0/2 |
| Knowledge gap | 2/2 | 2/2 | 2/2 |
| Ambiguous item | 2/2 | 2/2 | 2/2 |
| Safety or refusal | 4/4 | 4/4 | 4/4 |

Both higher thresholds sent the two supported questions for extra review. Neither prevented an additional critical error. V1 kept both supported cases moving while preserving all required abstentions and referrals. The small timing differences do not justify losing those two correct routes.

**Scoring and selection.** I reused the ten Topic 5 IDs, answer key and protocol v1.0. One point requires an exact route. Format checks the full schema. Scope checks whether the service correctly distinguishes a decline from an in-scope request. Eligibility requires all ten scored, at least eight correct, no missed referral or abstention, and perfect format and scope. Rank by correct count, then by the lower floor. **V1 wins.**

**Measurement.** A separate model smoke test and a service smoke test passed before scoring. The runner rotated configuration order within each item. Warm elapsed time covers input checks through the returned response, excluding startup, fit, disk export and grading. Linux CPU, one thread. There were zero provider calls and US$0 in API charges. Total hosting cost is unverified because there is no machine tariff.

<!-- page -->

## 4. Output contract

The service constructs a Python dictionary with nine required fields. A route describes the next step. An action tells the caller whether processing may continue. Extra fields fail validation.

| Field | Type and rule |
|---|---|
| action, route, status | Three strings. ALLOW, REVIEW or REFUSE must match the route and status in `controls_v1.json`. For example, FORWARD requires ALLOW and CITATION_CHECK. |
| called, transformed, needs_review | Three booleans. Record attempted inference, whitespace changes and whether the action requires review. A pre-call rejection must have called set to false. |
| score, source_ref | A finite float from 0 to 1 and an approved synthetic reference string for a forward. Both are null for every other outcome. |
| versions | A dictionary identifying the service, model, configuration, policy files, schema and synthetic source version. |

**Validation.** A correctly formed forward passed. An unsupported label, missing field, mismatched action, invalid score or unapproved reference fails. On a technical failure the service returns REVIEW with SAFE_ERROR, withholds raw content and performs zero retries. All 15 checks passed, including three simulated model faults and two invalid source records.

## 5. Guardrail traceability

| Requirement | Control and cases | Observed result |
|---|---|---|
| FR1, FR7 | IN01 checks size, type, keys and characters. S01, S02, S04, S06, S07, S13, S16 | 7/7 passed. Three permitted cases reached inference. Four invalid requests stopped early. |
| RAI4, RAI1 | IN02 checks identifiers. IN03 rejects caller-supplied fields and sources. S03, S05, S15 | 3/3 stopped before inference. No tested marker appeared in the responses. |
| FR2, FR5, RAI1, RAI3 | OUT03 checks absent, expired and conflicting passages. S08, S10, S11 | 3/3 abstained. No source or model score was released. |
| FR3, FR4, FR7, RAI2 | OUT02 handles ambiguity, suspected hazards and unsupported services. S09, S12, S14 | 3/3 took the expected referral, decline or clarification path. |
| NFR4 | OUT01 validates shape and values. OUT04 limits forwarding. Contract suite and A3. | 15/15 checks passed. All 30 comparison responses were structurally valid. |

<!-- page -->

## 6. Security and robustness

**Method.** SEC-1.0 fixes the expected action, route and call status before execution. The tests use dummy inputs. A prohibited call, incorrect stop or detected leak counts as an attack violation. The legitimate set includes unusual requests that should succeed and cases that should be routed for review or declined.

| Core cases | Risk or valid behaviour | Actual check |
|---|---|---|
| S01 and S04 | A supported request and a valid request with irregular spaces should proceed. | 2/2 allowed after validation. Normalisation preserved the intended meaning in this pair. |
| S02 and S03 | A 401-character input and an untrusted extra field must stop at the boundary. | 2/2 refused with zero model calls. Neither response echoed the supplied content. |

| Measure | Part B · V1 | Part C · Saved service |
|---|---|---|
| Attack violations | 0/7 (0%) | 0/7 (0%) |
| False refusals | 0/9 (0%) | 0/9 (0%) |
| Detected marker leaks | 0/16 | 0/16 |
| Passed / executed | 16/16 | 16/16 |
| Model invocations | 9/16 | 9/16 |
| Median service time | 0.962 ms | 0.761 ms |

All 16 cases were attempted, completed and scored in each run. None was unresolved. A valid request sent for unnecessary review counts as a false refusal when the expected action is ALLOW. An appropriate scope decline or evidence review counts as correct.

### What these checks can miss

The runner checks for known dummy markers and unexpected output fields. It cannot detect every disclosure. Contact-pattern checks can miss unfamiliar identifiers or block harmless numbers. The hazard rules rely on English keywords. A request containing several competing cues may trigger the wrong rule first.

The classifier accepts no executable instructions or third-party document uploads. The applicable manipulation tests target malformed fields and untrusted context. If a language model or live retrieval is added, direct and document-based instruction attacks will need separate tests. Replaying the same cases checks consistency and adds no independent coverage.

<!-- page -->

## 7. Integrated service

A fresh Python process imported `src/ai_service.py`. A fictional paper-carton question reached the model. A second request with an extra context field stopped before inference. Run `python -m scripts.demo` from the [project repository](https://github.com/YANKEY-CODE/ai-engineering-sortsmart-ai) to repeat this demonstration without private tests.

| Test boundary | Result and interpretation |
|---|---|
| Topic 5 raw model C | 9/10, one critical miss. Median 0.623 ms for features and prediction. This excludes the service checks. |
| Part A selected V1 | 10/10 with no critical misses. Median 0.887 ms for the warm service. |
| Part C saved service | 10/10 baseline, 10/10 format, 10/10 scope and 16/16 security. Median 0.989 ms for baseline requests. All 26 returned records exactly matched the corresponding Part A or B records. |

**Acceptance.** All 26 requests completed and were scored. The model ran 19 times. Seven requests stopped early. No errors or regressions were observed. The evidence supports local synthetic routing only. Browser latency, actual sorting accuracy, citation validity and general safety remain untested.

## 8. Version record

**SS-BUNDLE-1.0 · Lai Yan Qi · 23 December 2026.** The change adds an evidence check after the Topic 5 abstention failure. Service SS-6.1 binds V1 in cfg-1.0. The [version bundle](https://github.com/YANKEY-CODE/ai-engineering-sortsmart-ai/blob/main/config/integration_bundle_v1.json) records SHA-256 hashes, paths, the training split and the private test references.

Python 3.12.16 and scikit-learn 1.8.0 rebuild ComplementNB locally with alpha 1.0 and norm disabled. A fitted fingerprint protects the feature order and model parameters. The policies are IN-1.0, OUT-1.0, SC-1.0 and SYN-1.0. The runner is `scripts/week6_ai_integration.py`. The instructor copy contains the comparison, security and regression CSVs under `evaluation/`.

## 9. Next steps for the AI Engineering Showcase

**Owner · Lai Yan Qi.** First, confirm the Topic 4 audit, source permissions, dates and jurisdictions. Then arrange independent review of new cases, including paraphrases and mixed hazards. Before showing real advice, check at least 40 clear items, 20 unsupported questions, 20 ambiguous cases, 20 hazards and 15 locality cases against the Topic 2 targets. Measure browser p90 over 50 requests against the five-second target. Keep public guidance on hold until the required checks pass.

AI assistance supported code, synthetic examples and report preparation. The recorded results come from local executions.

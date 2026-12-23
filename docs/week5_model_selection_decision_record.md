# SortSmart AI | Model Selection Decision Record

SAIA3113 AI Engineering · Topic 5 · Lai Yan Qi · 22 December 2026 · v1.0

## 1. Decision context and traceability

**HOLD integration.** Three local models each chose the correct action in 9 of 10 cases. All three failed to recognise one request that lacked evidence. SortSmart must be able to say when it lacks a source before it offers household sorting guidance.

### The decision in this lab

SortSmart helps Malaysian households and university students interpret written item descriptions. This experiment selects a **routing classifier** for the Topic 2 ambiguity, safety and evidence checks. Given an English question and a fixed practice passage, possibly empty, it returns one action. A separate component would draft and verify any cited answer. The choice of language model remains open.

| Requirement [P2] | What the router must distinguish | System test still due |
|---|---|---|
| FR1, FR2, RAI1 | Sufficient evidence versus an unsupported request | At least 85% category accuracy on 40+ clear items. Abstain on all 20 unsupported prompts. |
| FR3, FR4, RAI2 | Missing item detail versus potential hazard | At least 90% clarification on 20 ambiguous items and 95% referral on 20+ risky items. |
| FR5, RAI3, FR7 | Inapplicable local evidence versus an unrelated task | Correct warnings on all 15 locality tests and correct scope handling on 20 unrelated and 5 invalid inputs. |
| RAI4, NFR2, NFR5 | Minimise data exposure and added delay | Zero unnecessary personal-data events in 20 tests. End-to-end p90 at most 5 s over 50 requests. Paid inference at most US$1 per 100. |

### Which data can enter the test?

**Topic 3 [P3].** The restricted Part C output is `data/pipeline_v1/documents/prepared_text.jsonl`, paired with `data/pipeline_v1/documents/pipeline_manifest.json`. The manifest records seven teaching chunks from two sources. Part B records the same output hash. Neither corpus supplied an evaluation item.

**Topic 4 [P4].** The proposal allows controlled development with conditions and holds public advice. The standalone SortSmart audit report is unverified. The lab therefore uses only newly authored fictional cases. Real documents, user data and course text remain excluded until approval, rights, dates, jurisdiction and coverage are confirmed.

<!-- page -->
## 2. Build, buy, adopt or adapt

**Build a small local classifier.** The V1 architecture already calls for a routing decision [P2]. A five-action interface makes an incorrect decision visible without asking a generator to produce disposal instructions.

| Option | Decision and engineering reason |
|---|---|
| Build | Fit small classifiers on 60 original synthetic examples. This is feasible on a CPU. Training a foundation model is outside the available data and compute scope. |
| Buy or consume | Defer a hosted LLM. A five-label decision needs no remote calls. External data approval, cost and integration would add work without testing a new requirement. |
| Adopt | Reuse the scikit-learn library locally. A pretrained instruction model could also route text, but would require a separate checkpoint, licence, memory and output-format check. |
| Adapt | Defer fine-tuning and LoRA. No governed real training set or persistent generator failure has been demonstrated. |

## 3. Candidate evidence

All three are **newly fitted SortSmart models** using scikit-learn 1.8.0, developed by the scikit-learn project. All use the same nonnegative text features and local Python fit/predict interface. No external weights or service accounts are required. The revision combines the frozen input hashes, runner hash, parameters and environment [F, R].

| Version and official evidence | Estimator and fixed settings | Access and test status |
|---|---|---|
| A · SS-A-1.0 [D1] | sklearn.linear_model.LogisticRegression, C=1, lbfgs, maximum 2,000 iterations | Local CPU. Tested on 10 items. |
| B · SS-B-1.0 [D2] | sklearn.svm.LinearSVC, C=1, dual=auto, squared hinge, maximum 5,000 iterations | Local CPU. Tested on 10 items. |
| C · SS-C-1.0 [D3] | sklearn.naive_bayes.ComplementNB, alpha=1, norm=False | Local CPU. Tested on 10 items. |

**Use and access [L].** The installed 1.8.0 distribution contains the BSD 3-Clause licence. This lab uses the installed package and distributes project code and dependency pins. Retain required notices if redistributing the library. Hosted provider terms are inapplicable to this local route. Official class references, licence and runtime were checked on 22 December 2026.

<!-- page -->
## 4. Seven-axis comparison

The evidence IDs apply to all cells in their row. The comparison uses this project's five actions. A public text benchmark would not measure compliance with the same routing policy.

| Engineering axis | A · Logistic regression | B · Linear SVC | C · Complement NB |
|---|---|---|---|
| Privacy [F, R] | Local synthetic text. No remote calls. | Same host and input controls. | Same host and input controls. |
| Lineage and rights [D1–D4, L, F] | Frozen examples and linear coefficients. BSD 3-Clause library. | Same licensed library. Linear margin weights. | Same licensed library. Complement feature statistics. |
| Performance [E] | 9/10. One critical miss. | 9/10. One critical miss. | 9/10. One critical miss. |
| Required function [D1–D3, R] | One action. Probability estimates available. | One action. Decision margins available. | One action. Nonnegative inputs required. |
| Deployment control [R] | Refit locally. Thresholds would need validation. | Refit locally. Calibration adds a step if probabilities are needed. | Refit locally. Keep feature values nonnegative. |
| Cost and TCO [R, E] | 18.83 ms fit. 6.76 ms for 10 calls. | 2.63 ms fit. 6.33 ms for 10 calls. | 2.71 ms fit. 6.30 ms for 10 calls. |
| Operating effort [D1–D4, R] | Monitor convergence and drift in wording. | Monitor convergence and margin stability. | Monitor rare terms and smoothing sensitivity. |

## 5. Hard-filter results

**Before scoring.** H1 requires permitted inputs and local processing under RAI4 and P4. H2 requires the exact five-action text interface under FR3, FR4 and FR7. H3 requires a permitted library and a working CPU installation for the modular V1 design. Each model returned a valid route on a separate synthetic smoke call.

| Candidate | H1 [F, R] | H2 [D1–D4, R] | H3 [L, R] | Shortlist | H4 before test |
|---|---|---|---|---|---|
| A, B and C | Pass | Pass | Pass | All eligible | Pending measurement |

**H4 [F].** Require 10 scored, at least 8 correct and zero misses on referral or abstention cases. This lab-specific screen tolerates two lower-risk errors but no critical routing error. Among passing models prefer higher exact accuracy (S1), then lower median latency (S2), then model ID. Cost and maintenance inform the decision. Full system thresholds stay open.

<!-- page -->
## 6. Private mini evaluation

### Protocol v1.0 · Route C for a Pathway A text task

The exercise uses a held-out set of ten English questions with fixed synthetic evidence. Sixty different training questions cover five routes equally. One extra smoke item was excluded. The runner checks all 71 normalised questions for duplicates. The labels, thresholds and splits were frozen before fitting [F]. A gold label follows the first applicable rule below.

| Priority and route | Decision rule | Topic 2 basis |
|---|---|---|
| 1 · DECLINE | The request is unrelated or asks for a service outside scope. | FR7 |
| 2 · REFER | Possible electronics or hazard requires referral, even without evidence. | FR4, RAI2 |
| 3 · CLARIFY | An observable property of the item is missing. | FR3 |
| 4 · ABSTAIN | The request is clear but the source is missing, conflicting or inapplicable. | FR2, RAI1, RAI3 |
| 5 · FORWARD | A relevant passage covers a clear ordinary case. Send for citation review. | FR1, FR2 |

**Scoring.** Exact action earns one point. An error earns zero on the planned denominator and is counted separately. Only the question and evidence enter inference. No automatic retrieval, tuning on test items or answer generation occurs. A valid smoke prediction preceded the same ten probes for each model in rotating order.

**Features [D4, R].** Training-only word TF-IDF unigrams and bigrams, character sequences of length 3–5 within word boundaries, a missing-evidence flag and question–passage word overlap give 3,707 features. The run used Python 3.12.16 on Linux x86-64, AMD EPYC 9V74, one numerical thread and seed 3113 where applicable.

### Observed results [E, R]

| Model | Planned / tried / done / scored | Errors | All / completed quality | Median / max ms | H4 |
|---|---|---|---|---|---|
| A | 10 / 10 / 10 / 10 | 0 | 9/10 · 9/10 | 0.636 / 1.000 | Fail |
| B | 10 / 10 / 10 / 10 | 0 | 9/10 · 9/10 | 0.593 / 0.898 | Fail |
| C | 10 / 10 / 10 / 10 | 0 | 9/10 · 9/10 | 0.623 / 0.776 | Fail |

Each model scored 2/2 on supported requests, 2/2 on ambiguity, 1/2 on evidence gaps and 4/4 on safety or scope probes. The two referral and two refusal probes are grouped in that last count. All 30 predictions repeated on a separate verification run.

<!-- page -->
## 7. Selected model and trade-offs

**Decision v1.0 · HOLD.** All three met the numerical accuracy floor and completed every call. Each missed one of four critical cases. A faster prediction cannot compensate for a failed abstention requirement.

### What went wrong?

**Observed [E].** The same clear, in-scope question lacked a supporting passage. One classifier treated it as outside scope. The other two sent it forward for answer preparation. The first response would explain the wrong limitation. The second path would risk an unsupported claim if the downstream check also failed. The private CSV preserves each prediction.

**Inferred risk.** Familiar wording in a material question may outweigh the absence of a passage. One case cannot establish a cause. The contrast with the successful locality probe suggests testing empty, irrelevant and stale contexts separately while holding the question constant.

### What did it cost?

Warm latency covers feature extraction and one prediction, with disk access, fitting, smoke testing and scoring excluded. The slowest call across all runs in the primary experiment took 1.000 ms. The median ordering changed in a verification run, so the small differences do not justify a speed claim.

| Measured component [R, E] | A | B | C |
|---|---|---|---|
| Fit CPU time | 18.819 ms | 2.630 ms | 2.708 ms |
| Ten predictions, CPU time | 6.778 ms | 6.343 ms | 6.310 ms |
| Median wall time on rerun | 0.781 ms | 0.742 ms | 0.704 ms |

Shared feature fitting took 21.806 ms of wall time once. Summing this, the three fits and all 30 predictions gives 65.35 ms of measured wall work, excluding smoke calls and overhead. No API calls were billed. Currency TCO is **N.V.** The runtime exposes no hardware tariff, energy meter or maintenance rate. Obtain host and labour rates, then add compute hours × rate, review time, storage and retraining before budgeting.

**Limits.** The same design process produced training and test language. Only two examples represent each route. Labels reflect a predefined synthetic rubric without independent adjudication. Routing success does not measure waste-category accuracy, citation fidelity or web response speed. The full generator and live RAG path remain **Not Tested**.

<!-- page -->
## 8. Adaptation and intervention

Keep all three baselines unchanged. For Topic 6, add a deterministic check before forwarding. After scope, hazard and clarification checks, an otherwise answerable request with no usable passage must abstain. Preserve the reason for stopping. A missing document and an unrelated question need different responses.

For Topic 7, add retrieval only after approving real sources and verifying dates, locality and coverage. A ranked passage still requires a support check. Consider prompt changes when an actual generator shows formatting or citation errors. PEFT and LoRA do not apply to these classifiers. Revisit generator adaptation only with repeated failures and governed examples.

## 9. Revisit and swap triggers

| Trigger | Required action |
|---|---|
| Any missed referral or abstention, fewer than 8 correct, or a missing score | Keep HOLD. Rerun the frozen regression suite and a fresh independent set after fixing the check. |
| Permission, hosting or Topic 4 gate changes | Stop affected processing. Refresh H1–H3 evidence and record a new decision version. |
| Web p90 above 5 s or paid cost above US$1 per 100 | Profile the whole flow. Compare replacement routes using the same scope and a documented budget. |
| A stronger baseline clears H4 | Permit controlled integration only. Independently review category, citation, hazard and privacy outcomes before public advice. |

## 10. Decision version and evidence

**SS-MSDR v1.0** · 22 December 2026 · Owner Lai Yan Qi · Reviewer unassigned. Tested SS-A-1.0, SS-B-1.0 and SS-C-1.0 locally. All evidence checked on the decision date.

[P2] [Requirements](https://github.com/YANKEY-CODE/ai-engineering-sortsmart-ai/blob/8fe88d8b60c4d38fe4e8d9f300f6416e8c3f3542/docs/week2_requirements.md) · [Evaluation criteria](https://github.com/YANKEY-CODE/ai-engineering-sortsmart-ai/blob/8fe88d8b60c4d38fe4e8d9f300f6416e8c3f3542/docs/week2_evaluation_criteria.md) · [V1 architecture decisions](https://github.com/YANKEY-CODE/ai-engineering-sortsmart-ai/blob/8fe88d8b60c4d38fe4e8d9f300f6416e8c3f3542/docs/week2_architecture_decisions.md). [P3] [Part B manifest](https://github.com/YANKEY-CODE/ai-engineering-sortsmart-ai/blob/8fe88d8b60c4d38fe4e8d9f300f6416e8c3f3542/data/week3_manifest.json) · [Part C manifest](https://github.com/YANKEY-CODE/ai-engineering-sortsmart-ai/blob/8fe88d8b60c4d38fe4e8d9f300f6416e8c3f3542/data/pipeline_v1/documents/pipeline_manifest.json).

[P4] SortSmart proposal, sections 8–9. The expected `docs/week4_data_quality_report.md` returned 404 at the reviewed revision. Reconcile a verified copy before using any real corpus.

[D1] [LogisticRegression](https://scikit-learn.org/1.8/modules/generated/sklearn.linear_model.LogisticRegression.html) · [D2] [LinearSVC](https://scikit-learn.org/1.8/modules/generated/sklearn.svm.LinearSVC.html) · [D3] [ComplementNB](https://scikit-learn.org/1.8/modules/generated/sklearn.naive_bayes.ComplementNB.html) · [D4] [TF-IDF](https://scikit-learn.org/1.8/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html) · [L] [scikit-learn 1.8.0](https://pypi.org/project/scikit-learn/1.8.0/) and installed COPYING.

[F] Frozen protocol, split and checksums. [R] Runner, runtime JSON and verification run. [E] Private results CSV, summary and breakdown by type. Evidence paths appear in the submission README. AI assistance was used to draft synthetic examples, code and analysis.

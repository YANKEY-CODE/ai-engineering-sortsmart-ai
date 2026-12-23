# SortSmart AI · MSDR v1.1 · Recovery protocol

**23 December 2026 · Lai Yan Qi · SAIA3113**

The original [decision v1.0](week5_model_selection_decision_record.md) remains on HOLD for unguarded routing. All three candidates missed an abstention. This is a documented revisit trigger. This addendum authorises only a local synthetic recovery experiment before any integration. No model family, training data, class mapping or ground truth changes. Topic 4 real data remains excluded.

## Decision rule before execution

Reconstruct the same three models once from the verified v1 training file and identical scikit-learn 1.8.0 settings. Check that the 30 unguarded labels equal the primary Topic 5 run. A separate smoke request precedes scoring. Apply one shared control after inference. Explicit unsupported services stop at scope, hazard cues take the referral path and uncertain item details can prompt clarification. Clear sorting requests with no usable evidence cannot proceed. Local applicability and conflicting evidence require abstention. Never supply test IDs or labels to the features.

Apply the original H4 screen separately to the ten original items and ten fresh synthetic probes. Require 10/10 scored, at least 8 exact matches and zero misses on REFER or ABSTAIN in each set. Among survivors prefer the most correct on the original set, then the lowest median warm time on that set, then model letter, following v1.0. If none survives, keep HOLD. Freeze the recorded choice for subsequent runs to prevent timing noise from changing the model. These development probes are distinct, but share the same authoring process. They cannot replace independent adjudication.

Promotion covers the guarded component for synthetic integration only. A raw model, official corpus, user advice, model-server access and production release remain outside that decision.

## Outcome recorded before Topic 6 configuration tests

The reconstructed classifiers reproduced all 30 raw decisions from v1.0. The common policy corrected the unsupported routing failure. Each candidate scored 10/10 on the original cases and 10/10 on the separate fresh cases with zero critical misses. Original-suite median warm times including the control were 1.060 ms for A, 0.861 ms for B and 0.680 ms for C. The tie-break therefore selected **SS-C-1.0, ComplementNB** for guarded synthetic practice. Timing order may vary and is not evidence of general superiority. The model remains unchanged. No public release or use of real policy data is approved.

Evidence: [aggregate recovery](../evaluation/week6_recovery_summary.csv), [shared policy](../src/model.py), [recovery runner](../scripts/recover.py). The private packet includes the fresh probes and detailed recovery logs. Runtime uses scikit-learn 1.8.0, ComplementNB with alpha 1.0 and norm false. No classes were added. The model output is an internal route, never public disposal advice.

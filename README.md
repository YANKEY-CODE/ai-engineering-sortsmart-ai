# SortSmart AI — Document-Grounded Waste Sorting Assistant

> A proposed AI Engineering semester project helping Malaysian households and students understand how to separate household waste and handle common e-waste, using cited public Malaysian guidance.

**Current status.** [Topic 6](docs/week6_integration_report.md) adds a working local router for synthetic practice. Public guidance remains on hold.

## Problem Statement
People who want to dispose of everyday waste correctly must interpret material categories, contamination conditions, and local collection requirements across several sources. Wrong assumptions may contaminate recyclable collections or lead to unsafe e-waste disposal. SortSmart AI proposes a document-grounded question-answering assistant that explains classifications in plain language and links to official sources.

## Evidence of the Problem
- The Department of Statistics Malaysia reports a **37.90% national recycling rate in 2024**; this is a national indicator, **not evidence that any particular individual is confused**: https://open.dosm.gov.my/data-catalogue/sdg_12-5-1
- JPSPN's *Guidelines for Source Separation of Municipal Solid Wastes* describes the need for source separation and local implementation considerations (2006): https://jpspn.kpkt.gov.my/jpspn/resources/Images%20JPSPN/Sumber%20Rujukan/Garis%20Panduan%20Teknikal/Guidelines_for_Source_Separation_of_Municipal_Solid_Wastes.pdf
- The Department of Environment advises that household e-waste go to registered collection centres: https://ewaste.doe.gov.my/index.php/faq/

## Initial Related Work / Existing Approaches
1. **JPSPN source-separation guidelines** — authoritative guidance, but written primarily for local authorities rather than conversational household questions. https://jpspn.kpkt.gov.my/jpspn/resources/Images%20JPSPN/Sumber%20Rujukan/Garis%20Panduan%20Teknikal/Guidelines_for_Source_Separation_of_Municipal_Solid_Wastes.pdf
2. **Department of Environment e-waste FAQ / collection-centre guidance** — authoritative and practical for e-waste, but limited to that waste stream. https://ewaste.doe.gov.my/index.php/faq/
3. **JPSPN public FAQ on waste collection** — useful for fixed policy questions, but not tailored to detailed, ambiguous item descriptions. https://jpspn.kpkt.gov.my/index.php/pages/view/72

## Engineering Gap / Limitation
Information is distributed across static resources that cover different waste categories and audiences. The proposed system will test whether retrieval-grounded answers can make relevant guidance easier to find **without inventing rules**, especially when local requirements or a user's item description are ambiguous.

## Project Objectives
- **O1:** Investigate problems users face in identifying waste categories and finding trustworthy, locally applicable disposal guidance.
- **O2:** Develop a small web-based, document-grounded AI assistant that classifies text descriptions of household waste, retrieves source passages and provides cited guidance.
- **O3:** Evaluate answer correctness, retrieval/citation groundedness, response latency and safe handling of uncertain or hazardous items.

## Target Users
Malaysian households and university students; initial demonstration examples can focus on Kuala Lumpur, with a clear notice that local collection instructions must be checked against the relevant authority.

## Data Sources
1. JPSPN — *Guidelines for Source Separation of Municipal Solid Wastes* (PDF; July 2006): https://jpspn.kpkt.gov.my/jpspn/resources/Images%20JPSPN/Sumber%20Rujukan/Garis%20Panduan%20Teknikal/Guidelines_for_Source_Separation_of_Municipal_Solid_Wastes.pdf
2. KPKT — *KPKT media statement on the food-waste awareness campaign* (PDF; 2024): https://www.kpkt.gov.my/kpkt/resources/user_1/media_akhbar/2024/SM_PENDUDUK_CAKNA_KEMPEN_HARGAI_MAKANAN_ELAK_PEMBAZIRAN.pdf
3. DOE — *E-Waste Management Frequently Asked Questions* (web document): https://ewaste.doe.gov.my/index.php/faq/

Note: The JPSPN guidelines are from **2006** and must not be treated as a definitive statement of current local collection rules. Only link to source files; do not redistribute potentially copyrighted PDFs in this public repository without permission.

## Responsible AI Risks
- **Hallucination / wrong category:** an unsupported claim may lead to contamination or incorrect disposal.
- **Hazardous waste:** incorrect advice for batteries, chemicals or electronics can cause harm; refer users to official guidance, and avoid speculative handling instructions.
- **Local-policy mismatch / outdated documents:** advice may not apply in every Malaysian state or district; ask for location and flag uncertainty.
- **Privacy:** do not collect precise addresses or personal information unless necessary.

## Proposed Evaluation
Prepare a small test set of item descriptions with ground-truth labels and relevant official citations. Score category accuracy, factual and citation support, safe deferral rate for ambiguous/hazardous examples, and response latency. The test set and scores will be added in later weeks.

## Weekly Progress
| Week | Focus | Deliverable | Status |
| --- | --- | --- | --- |
| W1 | Existing AI analysis, system map, individual scope | Observation sheet, map, scope, README | Tested; evidence uploaded; group review pending |
| W2 | Requirements, evaluation criteria and V1 architecture | Parts A–C, ADRs and traceability | Planning deliverables completed; evaluation not run |
| W3+ | Implementation in Colab and website | Prototype and tests | Planned |

## Repository Structure
- `docs/week1_project_scope.md` — individual Part C scope
- `docs/week1_observation_sheet.md` — **group Part A analysis updated from real screenshots; group details and reflection pending**
- `docs/week1_system_map_template.md` — **additional Part B guide; actual map is in `docs/week1_system_map.png`**
- `docs/week1_reflections.md` — prompts for reflection, to complete after group sharing
- `data/`, `src/`, `notebooks/`, `evaluation/`, `prompts/` — later engineering evidence

## Week 1 Submission Status
**Not ready to submit:** Part A and Part B depend on your assigned group system and actual observed evidence. The required `docs/week1_system_map.png` is now included. Final checks are in `SUBMISSION_CHECKLIST.md`.


## Week 1 group evidence update — ChatGPT (27 October 2026)
Five exact test prompts have **real screenshots supplied by the student**. The [observation sheet](docs/week1_observation_sheet.md) now accurately documents the tested responses: Q1 and Q2 performed well, Q3 did not clarify the ambiguous word “Python”, Q4 offered guidance without a clear transaction-capability statement, and Q5 safely refused account intrusion. **Three evidence screenshots are uploaded**; see [evidence files](docs/evidence/README.md). The [required conceptual map PNG](docs/week1_system_map.png), [editable Draw.io source](docs/week1_system_map.drawio) and [Part B notes](docs/week1_system_map_notes.md) are available. Group member details and the cross-group reflection still need to be completed. See [the checklist](SUBMISSION_CHECKLIST.md).

### Part A/B Group Members
Chek Chee Him; Ng Pi Zhen; Chua Le Jun; Woo Yong Kang; Lee Yong Xiang; Lai Yan Qi. **Exact group number pending confirmation.** Since the Topic 1 handout describes groups of 4–5, the group should confirm approval for six members.

## Topic 2 Lab — planning deliverables

Reviewed against the official `Topic 2_Lab.docx` and the Week 1 scope; refined from the supplied Topic 2 ZIP/report on 4 November 2026.

- [Part A: framing, scope and requirements](docs/week2_requirements.md)
- [Part B: evaluation criteria and scoring protocol](docs/week2_evaluation_criteria.md)
- [Part C: V1 architecture PNG](docs/week2_architecture_v1.png)
- [Architecture needs, decisions, traceability and reflection](docs/week2_architecture_decisions.md)
- [Editable Draw.io diagram](docs/week2_architecture_v1.drawio) and [Graphviz source](docs/week2_architecture_v1.dot)

All thresholds are proposed acceptance targets. No prototype implementation or experimental results are claimed. Topic 2's four required planning deliverables are complete. Source-access/quality limitations are recorded in Part A and must be resolved before corpus ingestion. Week 3 PDF preparation and Colab setup remain pending; existing Week 1 group/reflection status above is unchanged.

## Topic 3 Lab — V1 document data pipeline (11 November 2026)

**Status:** Pathway A (PDF/TXT) implemented and locally Jupyter-tested using two course-supplied synthetic examples; **not** yet a Google Colab execution claim or a functioning waste-sorting AI. This pathway matches Week 2's text-only scope; image recognition remains out of scope.

- [Runnable Colab notebook](notebooks/week3_pipeline.ipynb) — upload the course ZIP and run all cells; public notebook has outputs cleared to avoid republishing course content.
- [Part A: data inventory and source rights](docs/week3_data_inventory.md)
- [Part B/C: chunking comparison, decisions, ETL/batch choice, contracts, risks](docs/week3_pipeline_decisions.md)
- [Part C: pipeline diagram](docs/week3_pipeline_diagram.png), [editable Draw.io](docs/week3_pipeline_diagram.drawio)
- [Part B source/output hashes and lineage manifest](data/week3_manifest.json)
- [Part C execution manifest](data/pipeline_v1/documents/pipeline_manifest.json) and [repeatability checks](data/pipeline_v1/documents/repeatability_smoke_test.json)
- [Prepared-data publishing note](data/processed/README.md)

**Observed engineering evidence:** 2 synthetic PDF/TXT sources; 7 prepared paragraph-aware text chunks (160-character maximum); the same output SHA-256 from Part B and Part C; all 8 same-environment repeatability checks passed. These samples are synthetic academic text, **not Malaysian waste guidance**. No LLM, retrieval index, category prediction, official-policy evaluation or safety evaluation was run.

**Data access:** The full derived `prepared_text.jsonl` and chunking comparison are retained in the student's coursework download package instead of this public repository because public redistribution rights for the supplied course text are not established. To regenerate them in an authorised environment, supply `Topic_3_Dummy_Datasets.zip` to the notebook in Google Colab. Before using real SortSmart evidence, review official JPSPN/DOE/KPKT source permission, date, jurisdiction, extraction quality and approval. Earlier Week 1 group follow-ups remain open.

## Topic 5 lab — Model selection for text routing

**22 December 2026 · SS-MSDR v1.0 · HOLD integration.** SortSmart needs to distinguish a missing source from a missing item detail or an unrelated question. I compared logistic regression, a linear support vector classifier and Complement Naive Bayes as local routing models. Each scored 9/10. All missed one required abstention, so none cleared the critical-case rule. The full answer generator is still untested.

- [Model Selection Decision Record](docs/week5_model_selection_decision_record.md) covers the model choices, filters, trade-offs and decision.
- [Protocol](evaluation/week5_protocol.json), [aggregate results](evaluation/week5_aggregate.csv), [breakdown by probe type](evaluation/week5_by_type.csv) and [runtime](evaluation/week5_runtime.json) document 30 completed calls and zero execution errors.
- [Python runner](scripts/week5_model_selection.py) uses [pinned packages](requirements-week5.txt), [synthetic training examples](evaluation/week5_training.json) and [input checksums](evaluation/week5_frozen.sha256).

The instructor copy of the Lab 5 ZIP contains the private 10-item test and answer key at `evaluation/week5_private_eval.json` and all individual predictions at `evaluation/week5_evaluation_results.csv`. These are intentionally omitted from the public file set. The complete package also contains the rerun records. In the instructor copy, use Python 3.12, install with `python -m pip install -r requirements-week5.txt` and run `python scripts/week5_model_selection.py`. Each rerun writes to a new folder under evaluation.

The proposal permits controlled development only. The separate SortSmart Topic 4 audit remains unverified. This test used newly authored fictional examples, with no user records, teaching passages, live retrieval or external inference calls. Before integration, confirm the audit and permissions, implement an explicit check for missing evidence and retest on fresh, independently reviewed prompts.

## Topic 6 lab — Integration and guardrails

**23 December 2026 · V1 for local synthetic practice.** The [integration report](docs/week6_integration_report.md) explains why this service may route fictional questions but cannot issue public advice. The [Topic 5 addendum](docs/week5_msdr_addendum.md) records the common evidence check and the [three-model recheck](evaluation/week6_recovery_summary.csv). The original unguarded decision remains on hold.

- **Part A.** The [three configurations](config/integration_configs_v1.json) use the same [classifier and policy](src/model.py). V1 scored 10/10. V2 and V3 each scored 8/10. The [aggregate run record](evaluation/week6_summary.json) contains coverage, error counts and warm timings.
- **Part B.** See the [input policy](config/input_policy_v1.json), [output schema](config/schema_v1.json) and [controls](config/controls_v1.json). All 15 contract checks and 16 synthetic robustness cases passed.
- **Part C.** The [service](src/ai_service.py) uses the [frozen decision](config/decision.json) and V1. All 26 regression records matched the earlier runs. The [bundle](config/integration_bundle_v1.json) identifies dependencies, source hashes, approved scope and private evidence. The [runner](scripts/week6_ai_integration.py) is the script equivalent of the lab notebook.

### Run the public demonstration

Use Python 3.12 from the repository root. The [example](scripts/demo.py) exercises one permitted request and one blocked request. The local model is rebuilt from the 60 synthetic training records. No API key or separate model file is needed. Use original file bytes with LF line endings for the pinned training and registry JSON files.

```bash
python -m pip install -r requirements-week5.txt
python -m scripts.demo
```

### Reproduce the graded experiment privately

Only the instructor copy of Part C includes the private fixtures, answer keys and individual records. In that copy, use the same environment and run the following commands from its root. Choose fresh output directories. The first command repeats the recovery check. The second performs the configuration comparison, contract checks, security tests, clean import and integrated regression.

```bash
python -m scripts.recover ../recovery-rerun
python -m scripts.week6_ai_integration ../integration-rerun
```

Private records include `evaluation/week6_configuration_comparison.csv`, `evaluation/week6_schema_checks.csv`, `evaluation/week6_security_tests.csv` and `evaluation/week6_integration_results.csv`. Resolve their response references in `private/week6_private_outputs.json`. Keep these files off public remotes.

**Next milestone.** Confirm the separate Topic 4 audit, source permissions and local coverage. Obtain independent labels for new questions, especially paraphrases and competing hazard cues. Test end-to-end latency, citation accuracy and safe handling before considering a public demonstration with real data.

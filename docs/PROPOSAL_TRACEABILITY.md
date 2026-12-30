# Proposal-to-implementation traceability
The supplied final 5-person plan and submitted abstract govern the scope.

| Proposal/acceptance requirement | Implementation / evidence | Owner |
|---|---|---|
| Raw email, LMS, website announcement text | Analyze form, source metadata, persisted original; no unauthorized connectors | P5/P1 |
| Sentence segmentation, tokens, normalization, stop-word removal, POS | Preprocessing and inspector; test_p1_preprocessing | P1 |
| Preserve IDs and spans | Sentence and token offsets, event field provenance tab | P1/P2 |
| Regex code, date, times, email, URL, fees | app/extraction.py, test_p2_regex, entity tab | P2 |
| Pretrained NER for date, location, organization, people | en_core_web_sm, test_p2_pretrained_ner; no fine-tuning | P2 |
| Course, code, event type, date/time, location, deadline | Event schema, cards, linked event inspector | P2/P3/P4 |
| Cross-sentence and multi-event linkage | test_p2_linking, source spans, continuation + context heuristics, ambiguous candidate flags | P2 |
| Statistical event classifier | TF-IDF + LR on data/train.json | P3 |
| Transformer comparison | DistilBERT MNLI zero shot, actual report and live comparison | P3 |
| Temporal normalization | app/temporal.py, raw and normalized phrases, missing reference unresolved, range support | P4 |
| Deadline/event conflict warnings | interval detector, test_p4_conflicts_calendar, dashboard and warning view | P4/P5 |
| Persistent save/reload/retrieve/update/delete | SQLite and API test, original stays intact | P1 |
| TF-IDF keyword & course search | app/classification.py; archive query mode and course filter | P3/P5 |
| Sentence embedding semantic search | 384-d MiniLM, cosine similarity, test_p5_search | P5 |
| Cards, archive, dashboard, schedule | web/index.html, styles.css, app.js; API integration | P5 |
| Calendar export | RFC 5545 .ics, UTC conversion using configured timezone, browser download | P4/P5 |
| Held-out set & field P/R/F1 | data/heldout.json (explicit synthetic gold), reports/evaluation.json | P1/P2 |
| Rules/model/hybrid comparison, error analysis | app/evaluate.py, same heldout set; report + evaluation view | P2/P3 |
| Measurable classifier comparison/error analysis | evaluation.json; same single-event cohort, classification report with per-class metrics and errors | P3 |
| Scale/language-flexible architecture | modules, config, shared JSON schema, SQLite prototype | All |
| Arabic and mixed-language NLP, email/LMS integration | Optional planned extension; source types supported for pasted text, no live connector | All |

Acceptance evidence: run tests/test_acceptance.py via unittest; report includes actual measured output. Browser smoke testing is maintained separately in tests/browser_smoke.py. Provenance and limitations should be part of final presentation. A prototype benchmark on synthetic examples is not proof of real-world accuracy.

## SIS extension (v2.0)
The SIS layer does not replace any original NLP requirement. `app/sis.py` adds persistent grade tracking, configurable assignment/quiz split (fixed combined 20 points), target simulation, CSV, task CRUD and completion state. `web/sis.js` adds dashboard, course pages, grades, planner and confirmed conflict center. `tests/test_sis.py` verifies grade calculations/validation/persistence, exact intervals, timed deadline points, same-day non-overlaps, different days, unknown times, planner/NLP integration and review state. Same-day workload and missing times are separate non-conflict planning advisories. No official SIS or live grade service is claimed.

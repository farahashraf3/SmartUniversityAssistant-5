# Smart University Assistant — implementation and evaluation report

## Problem and design
The project transforms the university announcement stream from unstructured messages into records with course, event type, time, location and deadline. A single Python application uses independently testable modules: preprocess → extraction and classification → contextual linking → date normalization → conflict comparisons → persistent archive and two retrieval modes → cards, schedule, calendar. The raw text remains accessible with character spans so a student can inspect the evidence.

## Methods
Preprocessing uses Unicode NFKC normalization, sentence boundaries, tokenization, spaCy POS/lemmas and stop-word filtering with deadline/negation cues preserved. Regex targets constrained forms; pretrained spaCy NER contributes dates, times, locations, organizations and people. The hybrid linker identifies course contexts and separates event/deadline cues across sentences, leaving conflicting candidates unresolved. Event classification uses supervised TF-IDF n-grams and logistic regression. A separate pretrained DistilBERT MNLI model supplies a zero-shot comparison, without fine-tuning. Search uses either sparse TF-IDF cosine similarity or 384-dimensional MiniLM sentence embedding cosine similarity. The temporal subsystem resolves explicit/relative dates only from known context, compares explicit intervals, and emits valid ICS event entries. SQLite stores original and extracted data.

## Experimental protocol
The student course catalog uses the six requested subjects; CSE251 and CSE271 are provisional demonstration codes, not verified university identifiers. The training split has 90 authored synthetic labeled utterances. The held-out split has 20 separately authored announcements, 22 explicitly specified event records, including multi-event and cross-sentence cases. Labels are not real university data. Field-level evaluation aligns records by event order and computes exact case-insensitive field precision, recall and F1 with missing values excluded from true positives. Rules-only has regex and rule-label classification; model-only uses pretrained NER plus LR and omits regex code/name linking; hybrid combines all. For the classification comparison, both LR and zero-shot DistilBERT receive the identical 18 single-event announcement contexts. The report also stores per-class metrics and individual prediction errors. Evaluation code is reproducible, not a UI simulation.

## Measured results

| Configuration | Micro precision | Micro recall | Micro F1 | TP/FP/FN |
|---|---:|---:|---:|---|
| rules | 97.94% | 97.94% | 97.94% | 95/2/2 |
| model | 98.36% | 61.86% | 75.95% | 60/1/37 |
| hybrid | 100.00% | 100.00% | 100.00% | 97/0/0 |

| Classifier | Accuracy |
|---|---:|
| logistic_regression | 100.00% |
| transformer | 55.56% |

The complete per-field and per-class metrics, all error cases, and generation time are in reports/evaluation.json. Perfect scores on this small, visible, synthetic benchmark are not evidence of perfect extraction in practice. Refining rules after examining the benchmark can create optimistic results; a fresh unseen validation corpus is necessary. The zero-shot Transformer has lower benchmark accuracy than the small in-domain classifier on these particular examples, not necessarily in general.

## Limitations and future work
The prototypes are English-first, without real live email/LMS integration or production auth. Heuristics struggle with long announcements, pronoun ambiguity, multiple unmarked same-course events, contradictory dates, unusual time formats, non-catalog course names, and missing context. Date conventions (day/month/year, end-of-day midnight) are configurable/documented assumptions rather than universally valid. Sentence embeddings rank similarity rather than guaranteeing intent. Real-world impact (fewer missed deadlines and repetitive staff inquiries) requires user studies. Team members should review and adjudicate annotations, validate new unseen data, and obtain consent/anonymize university records. Arabic/mixed language, optional NER fine-tuning and authenticated integrations are proposal extensions.

## Verification
Seventeen integration/acceptance tests ran successfully using the real pretrained NER, Transformer and semantic embedding models. The browser-level smoke test also passed, including desktop rendering, course pages, validated grade editing and report export, personal planner, confirmed conflict detection and review, keyword and semantic search, preview analysis, save, calendar schedule/export, evaluation dashboard, and mobile rendering. Screenshots were captured from the running app in docs/screenshots. Raw logs are included in reports/.

## SIS extension
The six requested subjects each have a personal gradebook fixed at 100 points (10 midterm, 30 project, 40 final, 20 assignments/quizzes combined). The user can record actual grades, calculate current achievement/remaining points and export CSV. Personal commitments and NLP-derived deadlines share the exact overlap detector; marking a task complete removes it from active conflict warnings. Same-date non-overlaps, missing times and short transitions are planning insights only. SQLite persists grades, tasks, completion and reviewed alerts. These additions are personal productivity features, not official university grades or SIS integration.

## Final discussion evidence (new, frozen challenge)
The development benchmark above was visible in prototyping. See `reports/discussion_evidence.json`, `notebooks/Final_Discussion_Evidence.ipynb` and `docs/FINAL_DISCUSSION.md` for the frozen 20-notice synthetic challenge and duplicate audit. Actual micro F1: rules 94.57%, model 72.85%, hybrid 94.51%; logistic regression 17/18 correct (94.44%, macro F1 94.29%), compared with majority 3/18. Unigrams and unigram/bigrams tied. No real university records or independent human annotation; generalized performance is unestablished. ChatGPT substantially assisted design, coding, synthetic data and labeling, testing, documentation, report and presentation. The team must verify and explain actual contributions; the module assignments are suggested rehearsal roles, not authorship claims.

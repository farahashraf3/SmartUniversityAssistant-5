# 8–10 minute team demonstration

**Before demo:** complete setup with internet, then run START_WINDOWS.bat. Open Overview. First launch creates labeled synthetic records with dates relative to the machine date. No API key or account necessary.

1. **P5 (1 min)** — Explain the problem: unstructured messages hide dates and deadlines. Show Overview, recent records and conflict badge.
2. **P1 (1.5 min)** — Analyze a pasted announcement via "Use example"; open preview details → Preprocessing. Show tokens, normalized sentence, stop-word filtered representation, POS tags, offsets, and original text. Save and explain SQLite. Demonstrate persistence by reopening after restart if time allows.
3. **P2 (2 min)** — Open Entities & regex and Provenance. Point to course code, room, dates, event vs deadline and distinct event records; inspect actual sentence evidence. Demonstrate pretrained NER with “Professor Sarah Miller from Microsoft will visit Cairo on January 7, 2027.” Show Rules/Model/Hybrid metrics and explain errors and limitations.
4. **P3 (1.5 min)** — In Model evaluation, compare a fresh event context using live classifiers. Discuss the TF-IDF vectors and LR trained on separate synthetic examples vs zero-shot pretrained DistilBERT. In Announcements, keyword search a course code.
5. **P4 (1.5 min)** — Demonstrate relative Sunday with reference date and missing reference date; next-week interval, midnight policy. In Conflict warnings, show two synthetic overlapping commitments, and explain why adjacent and unknown times are not false positives. Export .ics; import into a calendar if desired.
6. **P5 (1.5 min)** — Search semantically for “retrieving graded assessment” or “final test”; show results ranked by genuine sentence-vector similarity. Filter course, show Academic schedule and cards. Explain configurable language/institution extension.
7. **All (30 sec)** — Show saved evaluation report and acceptance tests. State plainly that dataset is synthetic and limited; realistic evaluation requires annotated anonymized university announcements, a fresh held-out freeze, and user testing.

## Suggested fresh input
Publication date: select the date of the announcement.
```
AIE241 (Natural Language Processing) final exam is on next Sunday from 10:00 am to 12:00 pm. It will be held in Room A201. Submit the practice sheet by Friday at 6 pm.
AIE323 (Data Mining) lecture is on Monday at 11 am in Lab 3.
```

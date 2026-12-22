# Microtask Prompts (MT-1 … MT-5)

Single-task, JSON-in/JSON-out prompts. Feed only the short input shown for the current
microtask; never the whole manuscript or another microtask's output.

## MT-1 — Problem abstraction

Input: title and abstract only.

```json
{"task":"MT-1","input":{"title":"...","abstract":"..."},
 "output_schema":{"plain_keywords":["..."],"synonym_keywords":["..."],
                  "system":"one sentence","question":"one sentence"}}
```

## MT-2 — Binary relevance gate

Input: up to N candidate records, each with `doi`, `title`, `year`, `abstract` (truncated).
Output one decision per DOI. A record is kept only when `same_system` and `same_question`
are both `true`.

```json
{"task":"MT-2","input":{"pool":"peer|review","candidates":[{"doi":"...","title":"...","year":2024,"abstract":"..."}]},
 "output_schema":{"records":[{"doi":"...","same_system":true,"same_question":true,"reason":"<= 12 words"}]}}
```

## MT-3 — Landscape verdict

Input: counts and top titles/DOIs from `peer_pool` and `review_pool`.

```json
{"task":"MT-3","input":{"peer_pool":[{"doi":"...","title":"...","year":2024}],"review_pool":["..."]},
 "output_schema":{"scientific_question":"...","coverage_warning":"...",
                  "peer_niche":"L1|L2|L3|L4","positioning":"one sentence",
                  "bound_dois":[{"doi":"...","year":2024,"role":"prior art|rival|review"}]}}
```

## MT-4 — Exam question generation

Input: the extracted review sections (`review_corpus.json` text only).

```json
{"task":"MT-4","input":{"reviews":[{"doi":"...","sections":[{"heading":"...","text":"..."}]}]},
 "output_schema":{"questions":[{"id":"Q1","question":"...","source_review_doi":"...","source_quote":"exact short quote"}]}}
```

Produce 8–12 questions that a domain expert would ask of any paper in this field.

## MT-5 — Per-question grading

Input: one task from `exam_tasks.json` (question + Top-5 passages with `[Pxxx]` locators).

```json
{"task":"MT-5","input":{"id":"Q1","question":"...","passages":[{"locator":"Main [P017]","text":"..."}]},
 "output_schema":{"id":"Q1","status":"addressed|acknowledged_only|not_addressed",
                  "manuscript_locator":"Main [P017] or null","manuscript_quote":"exact short quote or null",
                  "reason":"<= 20 words"}}
```

`addressed` = the manuscript answers the question with evidence; `acknowledged_only` =
it admits the issue without resolving it; `not_addressed` = no relevant passage.

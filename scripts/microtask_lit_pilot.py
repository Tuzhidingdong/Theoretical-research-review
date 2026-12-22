#!/usr/bin/env python3
"""Microtask-driven literature pilot (standard library only).

Subcommands
-----------
fetch-candidates   MT-1 problem.json -> candidates_raw.json (OpenAlex, S2 fallback)
snowball           1-hop both-direction citation expansion, dedupe, optional pool split
fetch-reviews      headless OA HTML fetch of top reviews -> review_corpus.json
match-passages     BM25 per-question paragraph recall -> exam_tasks.json
render             programmatic scoring -> landscape_card.md / review_exam_scorecard.md
verify-doi         DOI truth check (Crossref -> DataCite fallback, e.g. Zenodo)

All network access is headless urllib; no GUI or popup is ever created. Network
failures are recorded in the output JSON and degrade to abstract-only evidence.
"""
import argparse
import datetime
import json
import math
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

OPENALEX_WORKS = "https://api.openalex.org/works"
OPENALEX_WORK = "https://api.openalex.org/works/"
SEMANTIC_SCHOLAR_SEARCH = "https://api.semanticscholar.org/graph/v1/paper/search"
CROSSREF_WORK = "https://api.crossref.org/works/"
DATACITE_DOI = "https://api.datacite.org/dois/"
USER_AGENT = "TheoreticalResearchReview-MicrotaskPilot/1.0"
DEFAULT_TIMEOUT = 20

WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9'\u2019\-]*")
PARAGRAPH_RE = re.compile(r"\[(P\d{3})\]")
DOI_RE = re.compile(r"\b10\.\d{4,9}/[^\s<>\[\]{}\"']+", re.I)
SECTION_RE = re.compile(r"challenge|outlook|limitation|debate|mechanism|conclusion|perspective|future", re.I)


# ---------------------------------------------------------------- HTTP helpers
def _http_json(url, timeout=DEFAULT_TIMEOUT):
    """GET JSON. Returns (payload, status, error). Never raises."""
    request = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"}
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8", "replace")), "ok", None
    except urllib.error.HTTPError as exc:
        return None, "error", "HTTP %s" % exc.code
    except Exception as exc:  # noqa: BLE001 - network failures must degrade
        return None, "error", str(exc)


def _http_html(url, timeout=DEFAULT_TIMEOUT, limit=800000):
    """GET an HTML page headlessly. Returns (html, status, error). Never raises."""
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            ctype = (response.headers.get("Content-Type") or "").lower()
            data = response.read(limit)
        if "html" not in ctype and not data[:300].lstrip().lower().startswith(b"<!doctype html"):
            return None, "error", "not HTML (%s)" % (ctype or "unknown")
        return data.decode("utf-8", "replace"), "ok", None
    except urllib.error.HTTPError as exc:
        return None, "error", "HTTP %s" % exc.code
    except Exception as exc:  # noqa: BLE001
        return None, "error", str(exc)


# ---------------------------------------------------------------- text helpers
def tokenize(text):
    return [t.lower() for t in WORD_RE.findall(text or "")]


def truncate_words(text, limit):
    words = WORD_RE.findall(text or "")
    if len(words) <= limit:
        return text
    return " ".join(words[:limit]) + " …"


def reconstruct_abstract(inverted_index, limit=900):
    """Restore OpenAlex's position-indexed abstract."""
    if not isinstance(inverted_index, dict) or not inverted_index:
        return ""
    positioned = {}
    for word, positions in inverted_index.items():
        if not isinstance(positions, list):
            continue
        for position in positions:
            try:
                positioned[int(position)] = str(word)
            except (TypeError, ValueError):
                continue
    if not positioned:
        return ""
    text = " ".join(positioned[p] for p in sorted(positioned))
    return text[:limit].strip()


def normalize_doi(value):
    value = (value or "").strip()
    value = re.sub(r"^(?:https?://)?(?:dx\.)?doi\.org/", "", value, flags=re.I)
    match = DOI_RE.search(value)
    return match.group(0).rstrip(".,;:)").lower() if match else ""


def expand_si_range(fragment):
    """Expand 'S1-S3' / 'S1 to S3' into ['S1','S2','S3'] (kept simple, digits only)."""
    fragment = fragment.strip()
    match = re.fullmatch(r"S(\d+)\s*(?:[-–—]|to)\s*S?(\d+)", fragment, re.I)
    if not match:
        return [fragment.upper()] if fragment else []
    start, end = int(match.group(1)), int(match.group(2))
    if end < start:
        start, end = end, start
    return ["S%d" % n for n in range(start, end + 1)]


# ---------------------------------------------------------------- OpenAlex / S2
def _openalex_url(query, from_year, review_only, max_results, mailto=None):
    filters = ["from_publication_date:%d-01-01" % from_year]
    if review_only:
        filters.append("type:review")
    params = {"search": query, "per-page": str(max_results), "filter": ",".join(filters)}
    if mailto:
        params["mailto"] = mailto
    return OPENALEX_WORKS + "?" + urllib.parse.urlencode(params)


def normalize_openalex(work):
    location = work.get("primary_location") or {}
    source = location.get("source") or {}
    open_access = work.get("open_access") or {}
    return {
        "doi": normalize_doi(work.get("doi")),
        "title": work.get("title") or "",
        "year": work.get("publication_year"),
        "venue": source.get("display_name") or "",
        "cited_by_count": work.get("cited_by_count") or 0,
        "is_review": work.get("type") == "review",
        "abstract": reconstruct_abstract(work.get("abstract_inverted_index")),
        "openalex_id": work.get("id"),
        "referenced_works": work.get("referenced_works") or [],
        "cited_by_api_url": work.get("cited_by_api_url") or "",
        "type": work.get("type"),
        "oa_url": open_access.get("oa_url") or "",
        "landing_page_url": location.get("landing_page_url") or "",
    }


def openalex_search(query, from_year, review_only=False, max_results=8, mailto=None, timeout=DEFAULT_TIMEOUT):
    url = _openalex_url(query, from_year, review_only, max_results, mailto)
    payload, status, error = _http_json(url, timeout)
    if status != "ok" or not isinstance(payload, dict):
        return [], {"status": status, "error": error, "url": url}
    return [normalize_openalex(w) for w in payload.get("results", [])], {"status": "ok", "error": None, "url": url}


def semantic_scholar_search(query, max_results=8, timeout=DEFAULT_TIMEOUT):
    """Optional fallback when OpenAlex returns too few usable records."""
    params = {
        "query": query,
        "limit": str(max_results),
        "fields": "title,year,venue,citationCount,externalIds,abstract",
    }
    url = SEMANTIC_SCHOLAR_SEARCH + "?" + urllib.parse.urlencode(params)
    payload, status, error = _http_json(url, timeout)
    if status != "ok" or not isinstance(payload, dict):
        return [], {"status": status, "error": error, "url": url}
    out = []
    for item in payload.get("data", []):
        external = item.get("externalIds") or {}
        out.append({
            "doi": normalize_doi(external.get("DOI")),
            "title": item.get("title") or "",
            "year": item.get("year"),
            "venue": item.get("venue") or "",
            "cited_by_count": item.get("citationCount") or 0,
            "is_review": False,
            "abstract": item.get("abstract") or "",
            "openalex_id": None,
            "referenced_works": [],
            "cited_by_api_url": "",
            "type": "semantic_scholar",
            "oa_url": "",
            "landing_page_url": "",
        })
    return out, {"status": "ok", "error": None, "url": url}


def dedupe_records(records):
    """Deduplicate by DOI, then by normalized title; deterministic first-seen order."""
    seen = set()
    out = []
    for record in records:
        key = (record.get("doi") or "").lower()
        if not key:
            key = re.sub(r"\W+", " ", (record.get("title") or "").lower()).strip()
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(record)
    return out


def _queries(problem, pool):
    explicit = (problem.get("queries") or {}).get(pool)
    if explicit:
        return [q for q in explicit if q]
    plain = problem.get("plain_keywords") or []
    synonyms = problem.get("synonym_keywords") or []
    out = []
    if plain:
        out.append(" ".join(plain[:6]))
    if synonyms:
        out.append(" ".join(synonyms[:6]))
    return out or ["zinc anode interface"]


def collect_candidates(problem, pool, from_year, review_only, max_results, mailto, offline, timeout):
    queries = _queries(problem, pool)
    records, status = [], []
    for query in queries:
        if offline:
            status.append({"query": query, "pool": pool, "status": "offline", "error": None})
            continue
        found, st = openalex_search(query, from_year, review_only, max_results, mailto, timeout)
        st.update({"query": query, "pool": pool})
        if len(found) < 3:
            extra, st2 = semantic_scholar_search(query, max_results, timeout)
            st["semantic_scholar"] = {"status": st2["status"], "error": st2["error"], "added": len(extra)}
            found.extend(extra)
        records.extend(found)
        status.append(st)
    return dedupe_records(records), status


# ---------------------------------------------------------------- snowball
def merge_snowball(seed_records, referenced, cited, limit=20):
    """Merge seeds + 1-hop neighbours, dedupe by OpenAlex ID then DOI/title."""
    seen_ids, seen_keys, out = set(), set(), []
    for record in list(seed_records) + list(referenced) + list(cited):
        oid = (record.get("openalex_id") or "").rstrip("/")
        key = (record.get("doi") or "").lower() or re.sub(
            r"\W+", " ", (record.get("title") or "").lower()
        ).strip()
        if (oid and oid in seen_ids) or (key and key in seen_keys):
            continue
        if oid:
            seen_ids.add(oid)
        if key:
            seen_keys.add(key)
        if record not in seed_records:
            out.append(record)
    return out[:limit]


def fetch_works_by_ids(ids, mailto=None, timeout=DEFAULT_TIMEOUT):
    """Fetch OpenAlex works by ID, batched through the openalex_id filter."""
    ids = [i for i in ids if i]
    if not ids:
        return [], {"status": "ok", "error": None}
    filter_value = "|".join(i.rsplit("/", 1)[-1] for i in ids[:25])
    params = {"filter": "openalex_id:" + filter_value, "per-page": str(min(25, len(ids)))}
    if mailto:
        params["mailto"] = mailto
    url = OPENALEX_WORKS + "?" + urllib.parse.urlencode(params)
    payload, status, error = _http_json(url, timeout)
    if status == "ok" and isinstance(payload, dict) and payload.get("results"):
        return [normalize_openalex(w) for w in payload["results"]], {"status": "ok", "error": None}
    # Fallback: individual lookups for a bounded subset.
    out, errors = [], []
    for oid in ids[:10]:
        payload, st, err = _http_json(OPENALEX_WORK + oid.rsplit("/", 1)[-1], timeout)
        if st == "ok" and isinstance(payload, dict):
            out.append(normalize_openalex(payload))
        else:
            errors.append(err)
    return out, {"status": "ok" if out else "error", "error": "; ".join(errors) or error}


def fetch_citations(openalex_id, limit=15, mailto=None, timeout=DEFAULT_TIMEOUT):
    if not openalex_id:
        return [], {"status": "error", "error": "no openalex id"}
    params = {"filter": "cites:" + openalex_id.rsplit("/", 1)[-1], "per-page": str(limit)}
    if mailto:
        params["mailto"] = mailto
    url = OPENALEX_WORKS + "?" + urllib.parse.urlencode(params)
    payload, status, error = _http_json(url, timeout)
    if status != "ok" or not isinstance(payload, dict):
        return [], {"status": status, "error": error}
    return [normalize_openalex(w) for w in payload.get("results", [])], {"status": "ok", "error": None}


def split_pools(records):
    peer = [r for r in records if r.get("pool") == "peer"]
    review = [r for r in records if r.get("pool") == "review"]
    return peer, review


# ---------------------------------------------------------------- HTML parsing
class _HtmlBlocks(HTMLParser):
    BLOCK_END = {"p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6", "section", "article", "br"}

    def __init__(self):
        super().__init__()
        self.blocks, self._buf, self._kind, self._skip = [], [], "p", 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self._skip += 1
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._flush()
            self._kind = tag

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self._skip:
            self._skip -= 1
        if tag in self.BLOCK_END:
            self._flush()
            self._kind = "p"

    def handle_data(self, data):
        if not self._skip:
            self._buf.append(data)

    def _flush(self):
        text = " ".join("".join(self._buf).split())
        if text:
            self.blocks.append({"kind": self._kind, "text": text})
        self._buf = []


def html_blocks(html_text):
    parser = _HtmlBlocks()
    try:
        parser.feed(html_text or "")
    except Exception:  # noqa: BLE001 - malformed HTML must not crash
        pass
    return parser.blocks


def extract_review_sections(blocks, max_chars=12000):
    """Keep heading-triggered sections (challenge/outlook/.../future) or full text."""
    sections, current, current_text = [], None, []
    for block in blocks:
        if block["kind"].startswith("h"):
            if current is not None:
                sections.append({"heading": current, "text": " ".join(current_text).strip()})
            if SECTION_RE.search(block["text"]):
                current, current_text = block["text"], []
            else:
                current, current_text = None, []
        elif current is not None:
            current_text.append(block["text"])
    if current is not None:
        sections.append({"heading": current, "text": " ".join(current_text).strip()})
    if not sections:
        whole = " ".join(b["text"] for b in blocks)
        if whole.strip():
            sections = [{"heading": "(full text)", "text": whole.strip()[:max_chars]}]
    out, used = [], 0
    for section in sections:
        room = max_chars - used
        if room <= 200:
            break
        text = section["text"][:room]
        out.append({"heading": section["heading"], "text": text})
        used += len(text)
    return out


def _title_tokens(title):
    stop = {"the", "a", "an", "of", "for", "and", "in", "on", "to", "with", "by", "from", "at", "as", "is", "are"}
    return [t for t in tokenize(title) if len(t) > 3 and t not in stop][:8]


def valid_page(html_text, title):
    tokens = _title_tokens(title)
    if not tokens:
        return bool(html_text and len(html_text) > 1000)
    low = (html_text or "").lower()
    hits = sum(1 for t in tokens if t in low)
    return len(html_text or "") > 1000 and hits >= max(2, len(tokens) // 2)


# ---------------------------------------------------------------- paragraphs / BM25
def parse_paragraphs(path, label):
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    out = []
    for block in re.split(r"\n\s*\n", text):
        match = PARAGRAPH_RE.search(block)
        if not match:
            continue
        clean = re.sub(r"^#+\s*", "", block.strip())
        out.append({
            "locator": "%s [%s]" % (label, match.group(1)),
            "paragraph_id": match.group(1),
            "text": clean,
        })
    return out


class BM25:
    def __init__(self, documents, k1=1.5, b=0.75):
        self.docs = [tokenize(d) for d in documents]
        self.k1, self.b = k1, b
        self.n = len(self.docs)
        self.avgdl = (sum(len(d) for d in self.docs) / self.n) if self.n else 0.0
        self.tf = [Counter(d) for d in self.docs]
        self.df = Counter()
        for doc in self.docs:
            for term in set(doc):
                self.df[term] += 1

    def idf(self, term):
        n = self.df.get(term, 0)
        return math.log(1 + (self.n - n + 0.5) / (n + 0.5))

    def score(self, query, index):
        dl = len(self.docs[index])
        total = 0.0
        for term in tokenize(query):
            freq = self.tf[index].get(term, 0)
            if not freq:
                continue
            denom = freq + self.k1 * (1 - self.b + self.b * dl / self.avgdl) if self.avgdl else freq + self.k1
            total += self.idf(term) * freq * (self.k1 + 1) / denom
        return total

    def rank(self, query, top_k=5):
        scored = [(self.score(query, i), i) for i in range(self.n)]
        scored.sort(key=lambda x: (-x[0], x[1]))
        return [(i, s) for s, i in scored[:top_k] if s > 0]


def match_passages(questions, paragraphs, top_k=5, max_words=1500):
    bm25 = BM25([p["text"] for p in paragraphs])
    tasks = []
    for question in questions:
        qid = question.get("id") or question.get("question_id")
        text = question.get("question") or question.get("text") or ""
        passages, budget = [], max_words
        for index, score in bm25.rank(text, top_k=top_k):
            paragraph = paragraphs[index]
            words = len(WORD_RE.findall(paragraph["text"]))
            if words > budget:
                if budget < 60:
                    break
                passage_text = truncate_words(paragraph["text"], budget)
                words = budget
            else:
                passage_text = paragraph["text"]
            passages.append({
                "locator": paragraph["locator"],
                "paragraph_id": paragraph["paragraph_id"],
                "score": round(score, 4),
                "text": passage_text,
            })
            budget -= words
            if budget <= 0:
                break
        tasks.append({
            "id": qid,
            "question": text,
            "source_review_doi": question.get("source_review_doi"),
            "source_quote": question.get("source_quote"),
            "passages": passages,
        })
    return {"max_words_per_task": max_words, "task_count": len(tasks), "tasks": tasks}


# ---------------------------------------------------------------- render
def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def build_landscape_card(verdict, peer_pool, review_corpus):
    peer_count = len(peer_pool)
    niche = verdict.get("peer_niche", "L4")
    forced = peer_count < 3
    if forced:
        niche = "LOW_COVERAGE"
    lines = ["# Landscape Card", ""]
    lines.append("**Scientific question:** " + (verdict.get("scientific_question") or "(not stated)"))
    lines.append("")
    lines.append("**Peer niche tier:** `%s`%s" % (
        niche, " (forced by peer_pool < 3)" if forced else ""))
    if verdict.get("positioning"):
        lines += ["", "**Positioning:** " + verdict["positioning"]]
    warning = verdict.get("coverage_warning") or ""
    if forced:
        warning = ("Only %d valid peer papers survived the relevance gate; the domain "
                   "position is capped at LOW_COVERAGE. " % peer_count) + warning
    if warning:
        lines += ["", "**Coverage warning:** " + warning.strip()]
    dois = verdict.get("bound_dois") or []
    lines += ["", "## Bound DOI list (%d)" % len(dois)]
    if dois:
        for item in dois:
            if isinstance(item, dict):
                lines.append("- `%s` (%s) %s" % (item.get("doi"), item.get("year", "?"), item.get("role", "")))
            else:
                lines.append("- `%s`" % item)
    else:
        lines.append("- (none)")
    lines += ["", "## Evidence base", "",
              "- peer_pool: %d" % peer_count,
              "- review_pool: %d" % len(review_corpus.get("reviews", []))]
    blind = [r for r in review_corpus.get("reviews", []) if r.get("access_mode") != "full_text"]
    if blind:
        lines.append("- full_text_blind_spot: **true** (%d review(s) not read in full)" % len(blind))
    return "\n".join(lines) + "\n"


def build_scorecard(exam_results, review_corpus):
    questions = exam_results.get("questions", [])
    counts = Counter(q.get("status") for q in questions)
    total = len(questions)
    addressed = counts.get("addressed", 0)
    blind = [r.get("doi") for r in review_corpus.get("reviews", []) if r.get("access_mode") == "abstract_only"]
    failed = [r.get("doi") for r in review_corpus.get("reviews", []) if r.get("access_mode") == "failed"]
    lines = ["# Review Exam Scorecard", ""]
    if blind or failed:
        lines.append("> **FULL-TEXT BLIND SPOT: true** — abstract_only: %s; failed: %s" % (
            ", ".join(blind) or "none", ", ".join(failed) or "none"))
        lines.append("")
    lines.append("**Score: addressed / total = %d / %d** (acknowledged_only %d, not_addressed %d)" % (
        addressed, total, counts.get("acknowledged_only", 0), counts.get("not_addressed", 0)))
    lines.append("")
    for q in questions:
        lines += ["## %s" % q.get("id"), ""]
        if q.get("source_review_doi"):
            lines.append("- Source review: `%s`" % q["source_review_doi"])
        if q.get("source_quote"):
            lines.append("- Source quote: \"%s\"" % q["source_quote"])
        lines.append("- Full text available: %s" % ("yes" if q.get("full_text", True) else "no (abstract only)"))
        lines.append("- Manuscript status: **%s**" % q.get("status", "not_addressed"))
        if q.get("manuscript_locator"):
            lines.append("- Locator: %s" % q["manuscript_locator"])
        if q.get("manuscript_quote"):
            lines.append("- Manuscript quote: \"%s\"" % q["manuscript_quote"])
        lines += ["- Question: %s" % (q.get("question") or ""), ""]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- DOI verification
def verify_doi(doi):
    """Crossref first, then DataCite (needed for Zenodo and other DataCite DOIs)."""
    doi = normalize_doi(doi)
    if not doi:
        return {"doi": doi, "registry": "unresolved", "title": "", "year": None, "error": "empty DOI"}
    payload, status, error = _http_json(CROSSREF_WORK + urllib.parse.quote(doi, safe="/"))
    if status == "ok" and isinstance(payload, dict):
        message = payload.get("message") or {}
        year = None
        for key in ("issued", "published-print", "published-online", "created"):
            parts = ((message.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                year = parts[0]
                break
        return {"doi": doi, "registry": "crossref", "title": (message.get("title") or [""])[0],
                "year": year, "publisher": message.get("publisher", ""), "error": None}
    payload, status, error2 = _http_json(DATACITE_DOI + urllib.parse.quote(doi, safe="/"))
    if status == "ok" and isinstance(payload, dict):
        attributes = (payload.get("data") or {}).get("attributes") or {}
        return {"doi": doi, "registry": "datacite", "title": (attributes.get("titles") or [{}])[0].get("title", ""),
                "year": attributes.get("publicationYear"), "publisher": attributes.get("publisher", ""), "error": None}
    return {"doi": doi, "registry": "unresolved", "title": "", "year": None,
            "error": "%s; datacite: %s" % (error, error2)}


# ---------------------------------------------------------------- CLI
def cmd_fetch_candidates(args):
    problem = load_json(args.problem_json)
    year = args.current_year or datetime.date.today().year
    offline = args.offline
    peer, peer_status = collect_candidates(problem, "peer", year - 5, False, args.max_results,
                                          args.mailto, offline, args.timeout)
    review, review_status = collect_candidates(problem, "review", year - 3, True, args.max_results,
                                               args.mailto, offline, args.timeout)
    out = {
        "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "current_year": year,
        "offline": offline,
        "queries": {"peer": _queries(problem, "peer"), "review": _queries(problem, "review")},
        "api_status": peer_status + review_status,
        "peer": peer,
        "review": review,
    }
    outdir = Path(args.out_dir)
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "candidates_raw.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("wrote candidates_raw.json: peer=%d review=%d" % (len(peer), len(review)))
    return 0


def cmd_snowball(args):
    gated = load_json(args.gated_json)
    peer = [r for r in gated.get("peer", []) if r.get("same_system") and r.get("same_question")]
    review = [r for r in gated.get("review", []) if r.get("same_system") and r.get("same_question")]
    seeds = sorted(peer, key=lambda r: -(r.get("cited_by_count") or 0))[: args.seeds]
    referenced, cited, status = [], [], []
    if not args.offline:
        ref_ids = []
        for seed in seeds:
            ref_ids.extend(seed.get("referenced_works") or [])
        if ref_ids:
            found, st = fetch_works_by_ids(ref_ids[:60], args.mailto, args.timeout)
            referenced.extend(found)
            status.append({"stage": "referenced", "status": st["status"], "error": st.get("error"), "n": len(found)})
        for seed in seeds:
            found, st = fetch_citations(seed.get("openalex_id"), args.citation_limit, args.mailto, args.timeout)
            cited.extend(found)
            status.append({"stage": "cited_by", "seed": seed.get("doi") or seed.get("title"),
                           "status": st["status"], "error": st.get("error"), "n": len(found)})
    merged = merge_snowball(seeds, referenced, cited, limit=args.limit)
    for record in merged:
        record["pool"] = "review" if record.get("is_review") else "peer"
    outdir = Path(args.out_dir)
    outdir.mkdir(parents=True, exist_ok=True)
    if args.second_gate_json:
        second = load_json(args.second_gate_json)
        kept_second = [r for r in second.get("records", []) if r.get("same_system") and r.get("same_question")]
        new_peer = merge_snowball([], [r for r in kept_second if r.get("pool") != "review"], [], limit=10 ** 6)
        new_review = merge_snowball([], [r for r in kept_second if r.get("pool") == "review"], [], limit=10 ** 6)
        all_peer = dedupe_records(list(peer) + new_peer)
        all_review = dedupe_records(list(review) + new_review)
        (outdir / "peer_pool.json").write_text(json.dumps(all_peer, ensure_ascii=False, indent=2), encoding="utf-8")
        (outdir / "review_pool.json").write_text(json.dumps(all_review, ensure_ascii=False, indent=2), encoding="utf-8")
        print("wrote peer_pool.json (%d) and review_pool.json (%d)" % (len(all_peer), len(all_review)))
    else:
        (outdir / "snowball_raw.json").write_text(
            json.dumps({"seeds": [{"doi": s.get("doi"), "title": s.get("title"), "openalex_id": s.get("openalex_id")} for s in seeds],
                        "added": merged, "api_status": status}, ensure_ascii=False, indent=2), encoding="utf-8")
        print("wrote snowball_raw.json: seeds=%d added=%d" % (len(seeds), len(merged)))
    return 0


def cmd_fetch_reviews(args):
    pool = load_json(args.review_pool)
    if isinstance(pool, dict):
        pool = pool.get("review", [])
    pool = sorted(pool, key=lambda r: (-(r.get("year") or 0), -(r.get("cited_by_count") or 0)))[: args.max_reviews]
    reviews, status = [], []
    for record in pool:
        oa_url, landing, pmcid = record.get("oa_url") or "", record.get("landing_page_url") or "", ""
        if not args.offline and record.get("openalex_id"):
            work, st, err = _http_json(OPENALEX_WORK + record["openalex_id"].rsplit("/", 1)[-1], args.timeout)
            if st == "ok" and isinstance(work, dict):
                oa_url = oa_url or ((work.get("open_access") or {}).get("oa_url") or "")
                landing = landing or ((work.get("primary_location") or {}).get("landing_page_url") or "")
                pmcid = ((work.get("ids") or {}).get("pmcid") or "")
        urls = [u for u in (oa_url, landing) if u]
        if pmcid:
            urls.append(pmcid if pmcid.startswith("http") else "https://pmc.ncbi.nlm.nih.gov/articles/%s/" % pmcid)
        html_text, mode, used_url, error = None, "abstract_only", None, None
        if not args.offline:
            for url in urls:
                candidate, st, err = _http_html(url, args.timeout)
                if st != "ok" or not candidate:
                    error = err
                    continue
                if valid_page(candidate, record.get("title") or ""):
                    html_text, mode, used_url = candidate, "full_text", url
                    error = None
                    break
                error = "page did not validate against title"
        sections = extract_review_sections(html_blocks(html_text)) if html_text else []
        if html_text and not sections:
            mode = "abstract_only"
        if mode != "full_text":
            mode = "abstract_only" if (record.get("abstract") or html_text) else "failed"
        reviews.append({
            "doi": record.get("doi"), "title": record.get("title"), "year": record.get("year"),
            "access_mode": mode, "url": used_url or (urls[0] if urls else None),
            "full_text_blind_spot": mode != "full_text",
            "abstract": record.get("abstract") or "",
            "sections": sections,
        })
        status.append({"doi": record.get("doi"), "urls_tried": urls, "access_mode": mode, "error": error})
    outdir = Path(args.out_dir)
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "review_corpus.json").write_text(
        json.dumps({"reviews": reviews, "fetch_status": status}, ensure_ascii=False, indent=2), encoding="utf-8")
    print("wrote review_corpus.json: %s" % ", ".join("%s=%s" % (r["doi"], r["access_mode"]) for r in reviews))
    return 0


def cmd_match_passages(args):
    questions = load_json(args.questions)
    if isinstance(questions, dict):
        questions = questions.get("questions", [])
    paragraphs = parse_paragraphs(args.main, "Main")
    if args.si:
        paragraphs += parse_paragraphs(args.si, "SI")
    result = match_passages(questions, paragraphs, args.top_k, args.max_words)
    outdir = Path(args.out_dir)
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "exam_tasks.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("wrote exam_tasks.json: %d tasks over %d paragraphs" % (result["task_count"], len(paragraphs)))
    return 0


def cmd_render(args):
    verdict = load_json(args.landscape)
    exam = load_json(args.exam_results)
    peer = load_json(args.peer_pool) if args.peer_pool else []
    if isinstance(peer, dict):
        peer = peer.get("peer", [])
    corpus = load_json(args.review_corpus) if args.review_corpus else {"reviews": []}
    outdir = Path(args.out_dir)
    outdir.mkdir(parents=True, exist_ok=True)
    card = build_landscape_card(verdict, peer, corpus)
    scorecard = build_scorecard(exam, corpus)
    (outdir / "landscape_card.md").write_text(card, encoding="utf-8")
    (outdir / "review_exam_scorecard.md").write_text(scorecard, encoding="utf-8")
    print("wrote landscape_card.md and review_exam_scorecard.md")
    return 0


def cmd_verify_doi(args):
    dois = list(args.doi or [])
    if args.doi_json:
        payload = load_json(args.doi_json)
        if isinstance(payload, dict):
            payload = payload.get("dois", [])
        dois.extend(payload)
    results = [verify_doi(d) for d in dois]
    text = json.dumps({"results": results}, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    print(text)
    return 0


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("fetch-candidates", help="MT-1 problem.json -> OpenAlex/S2 candidates")
    p.add_argument("--problem-json", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--max-results", type=int, default=8)
    p.add_argument("--mailto", default=None)
    p.add_argument("--current-year", type=int, default=None)
    p.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
    p.add_argument("--offline", action="store_true")
    p.set_defaults(func=cmd_fetch_candidates)

    p = sub.add_parser("snowball", help="1-hop citation expansion and optional pool split")
    p.add_argument("--gated-json", required=True)
    p.add_argument("--second-gate-json", default=None)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--seeds", type=int, default=5)
    p.add_argument("--citation-limit", type=int, default=15)
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--mailto", default=None)
    p.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
    p.add_argument("--offline", action="store_true")
    p.set_defaults(func=cmd_snowball)

    p = sub.add_parser("fetch-reviews", help="headless OA full-text fetch of top reviews")
    p.add_argument("--review-pool", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--max-reviews", type=int, default=3)
    p.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
    p.add_argument("--offline", action="store_true")
    p.set_defaults(func=cmd_fetch_reviews)

    p = sub.add_parser("match-passages", help="BM25 per-question paragraph recall")
    p.add_argument("--questions", required=True)
    p.add_argument("--main", required=True)
    p.add_argument("--si", default=None)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--top-k", type=int, default=5)
    p.add_argument("--max-words", type=int, default=1500)
    p.set_defaults(func=cmd_match_passages)

    p = sub.add_parser("render", help="programmatic scoring and markdown reports")
    p.add_argument("--landscape", required=True)
    p.add_argument("--exam-results", required=True)
    p.add_argument("--peer-pool", default=None)
    p.add_argument("--review-corpus", default=None)
    p.add_argument("--out-dir", required=True)
    p.set_defaults(func=cmd_render)

    p = sub.add_parser("verify-doi", help="Crossref -> DataCite DOI verification")
    p.add_argument("--doi", action="append", default=[])
    p.add_argument("--doi-json", default=None)
    p.add_argument("--out", default=None)
    p.set_defaults(func=cmd_verify_doi)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

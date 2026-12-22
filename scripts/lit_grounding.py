#!/usr/bin/env python3
"""Offline-safe literature grounding using OpenAlex and Crossref (stdlib only)."""

import argparse
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

OPENALEX_WORKS = "https://api.openalex.org/works"
CROSSREF_WORKS = "https://api.crossref.org/works/"
DEFAULT_TIMEOUT = 15
MAX_DOIS_PER_BATCH = 25
DOI_PATTERN = re.compile(r"10\.\d{4,9}/[^\s<>\[\]{}\"']+", re.IGNORECASE)
PARAGRAPH_PATTERN = re.compile(r"\[P\d+\]")


def normalize_doi(value):
    """Return a normalized DOI or an empty string."""
    if value is None:
        return ""
    value = urllib.parse.unquote(str(value)).strip()
    value = re.sub(r"^(?:https?://)?(?:dx\.)?doi\.org/", "", value, flags=re.IGNORECASE)
    value = re.sub(r"^doi\s*:\s*", "", value, flags=re.IGNORECASE)
    match = DOI_PATTERN.search(value)
    if not match:
        return ""
    doi = match.group(0).rstrip(".,;:")
    while doi.endswith(")") and doi.count(")") > doi.count("("):
        doi = doi[:-1]
    return doi.lower()


def extract_dois(markdown_text):
    """Extract unique normalized DOIs in first-seen order."""
    found = []
    seen = set()
    for match in DOI_PATTERN.finditer(markdown_text or ""):
        doi = normalize_doi(match.group(0))
        if doi and doi not in seen:
            seen.add(doi)
            found.append(doi)
    return found


def map_doi_paragraphs(markdown_text):
    """Map each DOI to paragraph markers such as [P012]."""
    mapping = {}
    for paragraph in re.split(r"\n\s*\n", markdown_text or ""):
        tags = PARAGRAPH_PATTERN.findall(paragraph)
        if not tags:
            continue
        for match in DOI_PATTERN.finditer(paragraph):
            doi = normalize_doi(match.group(0))
            if doi:
                refs = mapping.setdefault(doi, [])
                for tag in tags:
                    if tag not in refs:
                        refs.append(tag)
    return mapping


def chunked(values, size):
    for index in range(0, len(values), size):
        yield values[index:index + size]


def build_openalex_doi_urls(dois, mailto=None):
    """Build OpenAlex DOI-filter URLs with at most 25 DOIs per request."""
    urls = []
    for batch in chunked(list(dois), MAX_DOIS_PER_BATCH):
        filters = "|".join("https://doi.org/" + doi for doi in batch)
        params = {"filter": "doi:" + filters, "per-page": str(MAX_DOIS_PER_BATCH)}
        if mailto:
            params["mailto"] = mailto
        urls.append(OPENALEX_WORKS + "?" + urllib.parse.urlencode(params))
    return urls


def reconstruct_abstract(abstract_inverted_index, limit=600):
    """Restore OpenAlex's position-indexed abstract into readable text."""
    if not isinstance(abstract_inverted_index, dict) or not abstract_inverted_index:
        return ""
    positioned = {}
    for word, positions in abstract_inverted_index.items():
        if not isinstance(positions, list):
            continue
        for position in positions:
            try:
                position = int(position)
            except (TypeError, ValueError):
                continue
            positioned[position] = str(word)
    if not positioned:
        return ""
    text = " ".join(positioned[position] for position in sorted(positioned))
    return text[:limit].strip()


def _user_agent(mailto=None):
    agent = "TheoreticalResearchReview-LiteratureGrounding/1.0"
    if mailto:
        agent += " (mailto:{})".format(mailto)
    return agent


def _http_get_json(url, user_agent, timeout=DEFAULT_TIMEOUT):
    """Return (payload, status, error, retries); retry HTTP 429 exactly once."""
    retries = 0
    while True:
        request = urllib.request.Request(url, headers={"User-Agent": user_agent, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
            return payload, "ok", None, retries
        except Exception as exc:
            code = getattr(exc, "code", None)
            if code == 429 and retries < 1:
                retries += 1
                time.sleep(1)
                continue
            if isinstance(exc, (urllib.error.URLError, TimeoutError, ConnectionError, OSError)) and code is None:
                status = "offline"
            else:
                status = "error"
            message = "{}: {}".format(type(exc).__name__, exc)
            return None, status, message, retries


def new_api_status(offline=False, timeout=DEFAULT_TIMEOUT):
    initial = "offline" if offline else "not_used"
    return {
        "offline_mode": bool(offline),
        "timeout_seconds": timeout,
        "openalex": {"status": initial, "requests": 0, "successes": 0, "retries": 0, "errors": []},
        "crossref": {"status": initial, "requests": 0, "successes": 0, "retries": 0, "errors": []},
    }


def _api_get(source, url, api_status, mailto=None, timeout=DEFAULT_TIMEOUT):
    stats = api_status[source]
    stats["requests"] += 1
    payload, status, error, retries = _http_get_json(url, _user_agent(mailto), timeout)
    stats["retries"] += retries
    if payload is not None:
        stats["successes"] += 1
        if stats["status"] not in ("offline", "error"):
            stats["status"] = "ok"
        return payload
    stats["status"] = status
    if error:
        stats["errors"].append(error)
    return None


def _first(value):
    if isinstance(value, list):
        return value[0] if value else ""
    return value or ""


def _openalex_venue(work):
    location = work.get("primary_location") or {}
    source = location.get("source") or {}
    if source.get("display_name"):
        return source.get("display_name")
    host = work.get("host_venue") or {}
    if host.get("display_name"):
        return host.get("display_name")
    return ""


def openalex_to_evidence(work):
    return {
        "title": _first(work.get("title")) or "",
        "year": work.get("publication_year"),
        "doi": normalize_doi(work.get("doi")),
        "venue": _openalex_venue(work),
        "cited_by_count": work.get("cited_by_count", 0) or 0,
        "abstract_snippet": reconstruct_abstract(work.get("abstract_inverted_index")),
        "work_type": work.get("type") or "",
        "openalex_id": work.get("id") or "",
    }


def _crossref_year(message):
    for key in ("published-print", "published-online", "issued", "created"):
        date = message.get(key) or {}
        parts = date.get("date-parts") or []
        if parts and parts[0]:
            try:
                return int(parts[0][0])
            except (TypeError, ValueError):
                pass
    return None


def _strip_markup(text):
    text = re.sub(r"<[^>]+>", " ", str(text or ""))
    return re.sub(r"\s+", " ", text).strip()


def crossref_to_evidence(message):
    abstract = _strip_markup(message.get("abstract", ""))
    return {
        "title": _first(message.get("title")) or "",
        "year": _crossref_year(message),
        "doi": normalize_doi(message.get("DOI")),
        "venue": _first(message.get("container-title")) or "",
        "cited_by_count": message.get("is-referenced-by-count", 0) or 0,
        "abstract_snippet": abstract[:600],
        "work_type": message.get("type") or "",
        "openalex_id": "",
    }


def _crossref_url(doi, mailto=None):
    url = CROSSREF_WORKS + urllib.parse.quote(doi, safe="/()")
    if mailto:
        url += "?" + urllib.parse.urlencode({"mailto": mailto})
    return url


def _lookup_openalex_dois(dois, api_status, mailto=None, timeout=DEFAULT_TIMEOUT, offline=False):
    results = {}
    if offline:
        return results
    for url in build_openalex_doi_urls(dois, mailto):
        payload = _api_get("openalex", url, api_status, mailto, timeout)
        if not payload:
            continue
        for work in payload.get("results", []) or []:
            doi = normalize_doi(work.get("doi"))
            if doi:
                results[doi] = openalex_to_evidence(work)
    return results


def audit_citations(markdown_text, api_status, mailto=None, timeout=DEFAULT_TIMEOUT, offline=False):
    dois = extract_dois(markdown_text)
    paragraph_map = map_doi_paragraphs(markdown_text)
    openalex_records = _lookup_openalex_dois(dois, api_status, mailto, timeout, offline)
    audit = []
    unresolved = []
    current_year = time.localtime().tm_year
    recent_count = 0

    for doi in dois:
        evidence = openalex_records.get(doi)
        resolution_source = "openalex" if evidence else ""
        lookup_failure = None
        if evidence is None and not offline:
            payload = _api_get("crossref", _crossref_url(doi, mailto), api_status, mailto, timeout)
            if payload:
                message = payload.get("message") or {}
                if normalize_doi(message.get("DOI")) == doi:
                    evidence = crossref_to_evidence(message)
                    resolution_source = "crossref"
            else:
                crossref_status = api_status["crossref"]["status"]
                if crossref_status in ("offline", "error"):
                    lookup_failure = crossref_status
        if evidence is None:
            evidence = {
                "title": "", "year": None, "doi": doi, "venue": "",
                "cited_by_count": 0, "abstract_snippet": "", "work_type": "", "openalex_id": "",
            }
            if not offline and not lookup_failure:
                unresolved.append(doi)
        year = evidence.get("year")
        is_recent = bool(year and year >= current_year - 2)
        if is_recent:
            recent_count += 1
        row = {
            "doi": doi,
            "resolved": bool(resolution_source),
            "resolution_source": resolution_source or None,
            "resolution_status": "resolved" if resolution_source else ("offline" if offline else (lookup_failure or "unresolved")),
            "title": evidence.get("title", ""),
            "year": year,
            "venue": evidence.get("venue", ""),
            "cited_by_count": evidence.get("cited_by_count", 0),
            "abstract_snippet": evidence.get("abstract_snippet", "")[:600],
            "reference_paragraphs": paragraph_map.get(doi, []),
        }
        audit.append(row)

    denominator = len(dois)
    return {
        "total_dois": denominator,
        "resolved_count": sum(1 for row in audit if row["resolved"]),
        "unresolved_dois": unresolved,
        "recent_3yr_share": round(recent_count / denominator, 4) if denominator else 0.0,
        "records": audit,
    }


def _work_identity(work):
    doi = normalize_doi(work.get("doi"))
    if doi:
        return "doi:" + doi
    return work.get("id") or "title:" + str(work.get("title") or "").strip().lower()


def _query_openalex_url(query, max_results, mailto=None, recent_only=False):
    params = {"search": query, "per-page": str(max_results)}
    if recent_only:
        params["filter"] = "from_publication_date:{}-01-01".format(time.localtime().tm_year - 4)
        params["sort"] = "cited_by_count:desc"
    if mailto:
        params["mailto"] = mailto
    return OPENALEX_WORKS + "?" + urllib.parse.urlencode(params)


def retrieve_query(query, kind, api_status, max_results=8, mailto=None, timeout=DEFAULT_TIMEOUT, offline=False):
    if offline:
        return {"query": query, "status": "offline", "results": []}

    relevant_payload = _api_get("openalex", _query_openalex_url(query, max_results, mailto), api_status, mailto, timeout)
    recent_payload = _api_get("openalex", _query_openalex_url(query, max_results, mailto, True), api_status, mailto, timeout)
    relevant = (relevant_payload or {}).get("results", []) or []
    recent = (recent_payload or {}).get("results", []) or []

    merged = {}
    for rank, work in enumerate(relevant):
        item = openalex_to_evidence(work)
        item["_relevance_rank"] = rank
        merged[_work_identity(item)] = item
    for rank, work in enumerate(recent):
        item = openalex_to_evidence(work)
        key = _work_identity(item)
        if key in merged:
            merged[key]["_recent_citation_rank"] = rank
        else:
            item["_recent_citation_rank"] = rank
            merged[key] = item

    recent_cutoff = time.localtime().tm_year - 4
    records = list(merged.values())
    records.sort(key=lambda item: (
        0 if item.get("year") and item["year"] >= recent_cutoff else 1,
        item.get("_recent_citation_rank", 10 ** 6),
        item.get("_relevance_rank", 10 ** 6),
        -(item.get("cited_by_count") or 0),
    ))
    records = records[:max_results]
    citation_counts = sorted((item.get("cited_by_count") or 0 for item in records), reverse=True)
    high_cutoff = citation_counts[max(0, (len(citation_counts) - 1) // 4)] if citation_counts else 0
    for item in records:
        tags = []
        if item.get("year") and item["year"] >= recent_cutoff:
            tags.append("recent_5yr")
        if item.get("cited_by_count", 0) >= high_cutoff and item.get("cited_by_count", 0) > 0:
            tags.append("highly_cited_in_result_set")
        if str(item.get("work_type", "")).lower() == "review":
            tags.append("review")
        item["evidence_tags"] = tags
        item.pop("_relevance_rank", None)
        item.pop("_recent_citation_rank", None)

    status = "ok" if records else (api_status["openalex"]["status"] if api_status["openalex"]["status"] != "not_used" else "no_results")
    return {"query": query, "status": status, "selection_note": "OpenAlex relevance search merged with a recent-five-year cited_by_count ranking.", "results": records}


def retrieve_query_group(queries, kind, api_status, max_results=8, mailto=None, timeout=DEFAULT_TIMEOUT, offline=False):
    output = []
    for query in queries or []:
        result = retrieve_query(query, kind, api_status, max_results, mailto, timeout, offline)
        result["retrieval_type"] = kind
        output.append(result)
    return output


def _md(value):
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def build_markdown_report(evidence):
    lines = ["# Literature grounding evidence", "", "Generated from OpenAlex/Crossref metadata. This is discovery evidence, not a substitute for reading the cited papers.", ""]
    citation = evidence.get("citation_audit", {})
    lines.extend(["## Citation audit", "", "DOIs: {total} · resolved: {resolved} · unresolved: {unresolved} · recent 3-year share: {share:.1%}".format(
        total=citation.get("total_dois", 0), resolved=citation.get("resolved_count", 0),
        unresolved=len(citation.get("unresolved_dois", [])), share=citation.get("recent_3yr_share", 0.0)), ""])
    lines.extend(["| DOI | Year | Cited by | Title / venue | Core abstract snippet |", "|---|---:|---:|---|---|"])
    for item in citation.get("records", []):
        lines.append("| {doi} | {year} | {cited} | {title} ({venue}) | {abstract} |".format(
            doi=_md(item.get("doi")), year=item.get("year") or "—", cited=item.get("cited_by_count", 0),
            title=_md(item.get("title") or "Unresolved"), venue=_md(item.get("venue") or "—"),
            abstract=_md(item.get("abstract_snippet") or "—")))
    if citation.get("unresolved_dois"):
        lines.extend(["", "Unresolved DOIs: " + ", ".join(citation["unresolved_dois"])])

    for key, heading in (("prior_art_checks", "Prior-art checks (L1/L2)"), ("rival_mechanisms", "Rival mechanisms / counter-examples (L3)")):
        lines.extend(["", "## " + heading, ""])
        for query_result in evidence.get(key, []):
            lines.extend(["### " + query_result.get("query", ""), "", "| DOI | Year | Cited by | Title / venue | Core abstract snippet | Tags |", "|---|---:|---:|---|---|---|"])
            for item in query_result.get("results", []):
                doi = item.get("doi") or "—"
                lines.append("| {doi} | {year} | {cited} | {title} ({venue}) | {abstract} | {tags} |".format(
                    doi=_md(doi), year=item.get("year") or "—", cited=item.get("cited_by_count", 0),
                    title=_md(item.get("title") or "Untitled"), venue=_md(item.get("venue") or "—"),
                    abstract=_md(item.get("abstract_snippet") or "—"), tags=", ".join(item.get("evidence_tags", [])) or "—"))
            if not query_result.get("results"):
                lines.append("| — | — | — | No records returned ({}) | — | — |".format(query_result.get("status", "no_results")))
            lines.append("")

    lines.extend(["## API status", "", "| Source | Status | Requests | Successes | Retries |", "|---|---|---:|---:|---:|"])
    api_status = evidence.get("api_status", {})
    for source in ("openalex", "crossref"):
        item = api_status.get(source, {})
        lines.append("| {source} | {status} | {requests} | {successes} | {retries} |".format(source=source, **{
            "status": item.get("status", "not_used"), "requests": item.get("requests", 0),
            "successes": item.get("successes", 0), "retries": item.get("retries", 0)}))
        if item.get("errors"):
            for error in item["errors"]:
                lines.append("|  | Error: {error} |  |  |  |".format(error=_md(error)))
    lines.append("")
    return "\n".join(lines)


def run_grounding(preflight_dir, prior_art_queries=None, rival_queries=None, out_dir=None,
                  max_results=8, mailto=None, offline=False, timeout=DEFAULT_TIMEOUT):
    preflight_path = Path(preflight_dir)
    extracted_path = preflight_path / "extracted_main.md"
    markdown_text = extracted_path.read_text(encoding="utf-8")
    destination = Path(out_dir) if out_dir else preflight_path
    destination.mkdir(parents=True, exist_ok=True)
    api_status = new_api_status(offline, timeout)

    citation_audit = audit_citations(markdown_text, api_status, mailto, timeout, offline)
    prior_art_checks = retrieve_query_group(prior_art_queries or [], "prior_art", api_status, max_results, mailto, timeout, offline)
    rival_mechanisms = retrieve_query_group(rival_queries or [], "rival_mechanism", api_status, max_results, mailto, timeout, offline)
    evidence = {
        "citation_audit": citation_audit,
        "prior_art_checks": prior_art_checks,
        "rival_mechanisms": rival_mechanisms,
        "api_status": api_status,
    }

    json_path = destination / "literature_evidence.json"
    markdown_path = destination / "literature_evidence.md"
    json_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(build_markdown_report(evidence), encoding="utf-8")
    return evidence, json_path, markdown_path


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Verify citations and retrieve prior-art / rival-mechanism literature.")
    parser.add_argument("--preflight-dir", required=True, help="Directory containing extracted_main.md")
    parser.add_argument("--prior-art-query", action="append", default=[], help="L1/L2 prior-art query; repeatable")
    parser.add_argument("--rival-query", action="append", default=[], help="L3 rival-mechanism query; repeatable")
    parser.add_argument("--out-dir", help="Output directory (defaults to --preflight-dir)")
    parser.add_argument("--max-results", type=int, default=8, help="Maximum works returned per query (default: 8)")
    parser.add_argument("--mailto", help="Contact email; also opts OpenAlex requests into its polite pool")
    parser.add_argument("--offline", action="store_true", help="Skip all network requests and emit offline status")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    if args.max_results < 1:
        raise SystemExit("--max-results must be at least 1")
    try:
        evidence, json_path, markdown_path = run_grounding(
            args.preflight_dir, args.prior_art_query, args.rival_query, args.out_dir,
            min(args.max_results, 100), args.mailto, args.offline)
    except FileNotFoundError as exc:
        raise SystemExit("preflight input not found: {}".format(exc))
    print(json.dumps({
        "status": "offline" if args.offline else "completed",
        "citation_dois": evidence["citation_audit"]["total_dois"],
        "resolved_dois": evidence["citation_audit"]["resolved_count"],
        "prior_art_queries": len(evidence["prior_art_checks"]),
        "rival_queries": len(evidence["rival_mechanisms"]),
        "json": str(json_path),
        "markdown": str(markdown_path),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

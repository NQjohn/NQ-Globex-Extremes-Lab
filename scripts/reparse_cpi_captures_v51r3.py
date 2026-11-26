"""Reparse immutable rendered CPI captures with the frozen layout-only revision.

Offline only; no transport, daily features, masks or fitting. Existing outputs
are immutable: reruns refuse to overwrite them.
"""
from __future__ import annotations

from collections import Counter
from datetime import date, datetime, timezone
from decimal import Decimal
import hashlib
import json
import re
from pathlib import Path

from src.data.cpi_headline_v51r3 import parse_snapshot, release_date

ROOT = Path(__file__).resolve().parents[1]
FREEZE = "bc99bee6e33232465f0ab76b9e52c50b5bc09efe"
EXPECTED = {
    "src/data/cpi_headline_v51r3.py": "721af1af64392eb6da8c3c1100b6735a13f541e31653d7abb1a1925d62f5a7d8",
    "data/manifests/cpi_capture_extraction_2016_2024_v51r2.json": "b58f94259870ca95ab9c68af437b7570e2b7c716053a1021405d2e5236d481da",
    "src/data/cpi_headline_v51r2.py": "ee167b92e72bc1119766eceb4bde733eec949cc6d9afce3b90445c04a37e5b07",
    "data/manifests/cpi_capture_extraction_2016_2024_v51r1.json": "ecbe6f6e2df5cc2d9930a0cd47e161fafe9742fe581bebd0dd8da7b4d380e130",
    "src/data/cpi_headline_v51r1.py": "3a05d2473cd0364c7f1f82d82b419b63acb5c2587912d2cbf9614c3857970190",
    "src/data/cpi_headline_v51.py": "3af62d3c94f902e1bf3bbf8dc0fce307ce024595c02fde05a5c3c5ff3e4e856f",
    "scripts/collect_cpi_release_metadata_v51.py": "734b24d5a7f811bab6e598656f8584c4e191ac187676a6210a7bccd730fdfe1f",
    "docs/CPI_HEADLINE_EXTRACTION_V51R3_PROTOCOL.md": "8e8091c01bf2b5689feedeea18f56c0e16872dfa45a50a32081a8f447c7c242c",
    "data/manifests/cpi_capture_extraction_2016_2019_v51.json": "dee3409e85066611513fbf162e236ac6ecb9a33ab7ed422a1a1621ac21cb830c",
    "data/manifests/cpi_capture_extraction_2020_2024_v51.json": "9b963968368e01d355c8466a16e5523c457d9214a2035c88fec76d3e0e47d9d3",
}
PRIVATE = "data/processed/cpi_release_candidates_2016_2024_v51r3.json"
PUBLIC = "data/manifests/cpi_capture_extraction_2016_2024_v51r3.json"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError(type(value).__name__)


def normalized(value):
    return json.loads(json.dumps(value, default=encode))


def main():
    assert not (ROOT / PRIVATE).exists() and not (ROOT / PUBLIC).exists(), "Immutable output already exists"
    for path, expected in EXPECTED.items():
        assert sha((ROOT / path).read_bytes()) == expected, f"Frozen artifact mismatch: {path}"
    early = json.loads((ROOT / "data/manifests/cpi_capture_extraction_2016_2019_v51.json").read_text(encoding="utf-8"))
    late = json.loads((ROOT / "data/manifests/cpi_capture_extraction_2020_2024_v51.json").read_text(encoding="utf-8"))
    assert sha((ROOT / early["private_candidates_file"]).read_bytes()) == early["private_candidates_sha256"]
    assert sha((ROOT / late["private_candidates_path"]).read_bytes()) == late["private_candidates_sha256"]
    prior = json.loads((ROOT / late["private_candidates_path"]).read_text(encoding="utf-8"))
    original_v51_success = {r["url"]: r["parsed"] for r in prior["records"] if r["status"] == "parsed_pending_global_audit"}
    assert len(original_v51_success) == 32
    prior_manifest = json.loads((ROOT / "data/manifests/cpi_capture_extraction_2016_2024_v51r2.json").read_text(encoding="utf-8"))
    prior_path = ROOT / prior_manifest["private_candidates_file"]
    assert sha(prior_path.read_bytes()) == prior_manifest["private_candidates_sha256"]
    prior_candidates = json.loads(prior_path.read_text(encoding="utf-8"))
    prior_success = {r["url"]: r["parsed"] for r in prior_candidates["records"] if r["status"] == "parsed_pending_global_audit"}
    assert len(prior_success) == 106
    r1_manifest = json.loads((ROOT / "data/manifests/cpi_capture_extraction_2016_2024_v51r1.json").read_text(encoding="utf-8"))
    r1_path = ROOT / r1_manifest["private_candidates_file"]
    assert sha(r1_path.read_bytes()) == r1_manifest["private_candidates_sha256"]
    r1_candidates = json.loads(r1_path.read_text(encoding="utf-8"))
    r1_success = {r["url"]:r["parsed"] for r in r1_candidates["records"] if r["status"] == "parsed_pending_global_audit"}
    assert len(r1_success) == 98
    r1_metadata = {r["url"]:r for r in r1_manifest["records"]}
    prior_metadata = {r["url"]: r for r in prior_manifest["records"]}
    # Validate ALL existing raw hashes and date budgets before parsing any payload.
    inputs = []
    for r in early["rows"] + late["records"]:
        url = r["url"]
        release_date(url)
        path = r.get("capture_file", r.get("raw_snapshot_path"))
        raw = (ROOT / path).read_bytes()
        assert sha(raw) == r["wrapper_file_sha256"], f"Wrapper drift: {url}"
        envelope = json.loads(raw)
        assert envelope["url"] == url and isinstance(envelope["result"], str)
        assert sha(envelope["result"].encode("utf-8")) == r["snapshot_string_sha256"], f"String drift: {url}"
        original_error = r.get("parse_error", r.get("error"))
        inputs.append((url, path, raw, envelope["result"], r, original_error))
    assert len(inputs) == 108 and len({i[0] for i in inputs}) == 108
    private_rows, public_rows = [], []
    parity = 0
    original_parity = 0
    r1_parity = 0
    for url, path, raw, snapshot, original, original_error in inputs:
        meta = {
            "url": url, "capture_file": path,
            "wrapper_file_sha256": sha(raw),
            "snapshot_string_sha256": sha(snapshot.encode("utf-8")),
            "original_wrapper_hash_unchanged": True, "original_string_hash_unchanged": True,
            "original_parse_status": "failed" if original_error else "passed",
            "original_parse_error": original_error,
            "prior_v51r2_parse_status": prior_metadata[url]["parse_status"],
            "prior_v51r2_parse_error": prior_metadata[url].get("parse_error"),
            "prior_v51r1_parse_status": r1_metadata[url]["parse_status"],
            "prior_v51r1_parse_error": r1_metadata[url].get("parse_error"),
            "contiguous_prefix_from_L0": (lambda nums: bool(nums) and nums[0] == 0 and all(b == a + 1 for a,b in zip(nums,nums[1:])))([int(m.group(1)) for m in re.finditer(r"^L(\d+):", snapshot, re.MULTILINE)]),
            "readiness": False, "pit_version_proven": False,
            "publisher_html_sha256": None, "publisher_http_headers_known": False,
            "historical_receipt_known": False,
        }
        try:
            parsed = normalized(parse_snapshot(snapshot, url))
            assert parsed["readiness"] is False
            if url in prior_success:
                assert {k: parsed[k] for k in prior_success[url] if k != "parser_revision"} == {k:v for k,v in prior_success[url].items() if k != "parser_revision"}, "Prior v51r2 successful semantics changed"
                parity += 1
                meta["original_success_all_fields_exact_parity"] = True
            if url in r1_success:
                assert {k:parsed[k] for k in r1_success[url] if k != "parser_revision"} == {k:v for k,v in r1_success[url].items() if k != "parser_revision"}, "Prior v51r1 successful semantics changed"
                r1_parity += 1
            if url in original_v51_success:
                assert {k: parsed[k] for k in original_v51_success[url]} == original_v51_success[url], "Original v51 successful semantics changed"
                original_parity += 1
            private_rows.append({"url": url, "status": "parsed_pending_global_audit", "parsed": parsed})
            meta.update(
                parse_status="parsed_pending_global_audit",
                reference_month=parsed["reference_month"], printed_release_date=parsed["printed_release_date"],
                printed_time=parsed["printed_time"], printed_timezone=parsed["printed_timezone"],
                usdl=parsed["usdl"], line_locators=parsed["line_locators"],
                title_separator=parsed["title_separator"],
                title_separator_codepoints=parsed["title_separator_codepoints"],
                layout_warning=parsed["layout_warning"],
                correction_literal_present=parsed["correction_literal_present"],
                correction_notice_sha256=sha(parsed["correction_notice"].encode("utf-8")),
                preamble_sha256=sha(parsed["header_and_notice_preamble"].encode("utf-8")),
                version_event_date=None, version_admissible_at=None,
                identity_route=parsed["identity_route"], usdl_source=parsed["usdl_source"],
                corroboration_line_locators=parsed["corroboration_line_locators"],
                usdl_line_locators=parsed["usdl_line_locators"],
                correction_notice_present=bool(parsed["correction_notice"]),
                preamble_line_range=[0, parsed["line_locators"]["opening"][0] - 1],
                correction_literal_line_locators=[int(m.group(1)) for m in re.finditer(r"^L(\d+):.*(?:correct|reissu)", snapshot, re.MULTILINE | re.I) if int(m.group(1)) < parsed["line_locators"]["opening"][0]],
                reissued_literal_present=bool(re.search(r"reissued|re-issued", parsed["header_and_notice_preamble"], re.I)),
                correction_scope_literals=[literal for literal in ("CPI-W", "CPI-U", "all items", "tables", "hospital", "originally", "text") if literal.lower() in parsed["correction_notice"].lower()],
                correction_notice_line_locators=[int(m.group(1)) for m in re.finditer(r"^L(\d+):", snapshot, re.MULTILINE) if parsed["line_locators"]["opening"][0] > int(m.group(1)) >= next((int(n.group(1)) for n in re.finditer(r"^L(\d+):.*\(NOTE:", snapshot, re.MULTILINE)), parsed["line_locators"]["opening"][0])],
            )
        except Exception as exc:
            # Keep failures; never repair source or emit payload values.
            meta.update(parse_status="parse_failed_global_pending", parse_error_type=type(exc).__name__, parse_error=str(exc))
            private_rows.append({"url": url, "status": "parse_failed_global_pending", "error_type": type(exc).__name__, "error": str(exc)})
        public_rows.append(meta)
    semantic_parity_passed = parity == 106 and r1_parity == 98 and original_parity == 32
    passed = sum(r["parse_status"] == "parsed_pending_global_audit" for r in public_rows)
    failures = Counter(r.get("parse_error") for r in public_rows if "parse_error" in r)
    # Source bytes are checked again after parsing; no hidden cache rewriting.
    assert all(sha((ROOT / p).read_bytes()) == sha(raw) for _, p, raw, *_ in inputs)
    for path, expected in EXPECTED.items():
        assert sha((ROOT / path).read_bytes()) == expected
    private = {"version": "cpi_release_candidates_2016_2024_v51r3", "freeze_commit": FREEZE,
               "readiness": False, "records": private_rows}
    (ROOT / PRIVATE).write_text(json.dumps(private, indent=2) + "\n", encoding="utf-8")
    report = {
        "version": "cpi_capture_extraction_2016_2024_v51r3",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "freeze_commit": FREEZE, "frozen_artifact_hashes": EXPECTED,
        "reparse_script": "scripts/reparse_cpi_captures_v51r3.py",
        "reparse_script_sha256": sha(Path(__file__).read_bytes()),
        "prior_freeze_commit": "f4bb94c4d46e0dd4eee15882b0af40b9bff66143",
        "prior_v51r1_freeze_commit": "6bee846fae8cc38d5f99cf89d7106806f4948375",
        "original_freeze_commit": "46960a89a83e78ac099e642cde0ffa311073e8ca",
        "prior_manifest": "data/manifests/cpi_capture_extraction_2016_2024_v51r2.json",
        "prior_private_candidates_sha256": prior_manifest["private_candidates_sha256"],
        "semantic_parity_passed": semantic_parity_passed,
        "notice_capture_policy": "Exact (NOTE: slice may be empty for other notice styles. Full private preamble and its public line range/hash preserve all prefix content; correction literal locations are metadata, not scope/version certification.",
        "parity_exclusion": "Deliberate parser_revision change; newly added metadata excluded. All other pre-existing fields compared exactly.",
        "counts": {"captures_reused": 108, "new_fetches": 0, "parsed": passed, "parse_failed": 108-passed,
                   "prior_v51r2_successes_exact_parity": parity, "prior_v51r1_successes_exact_parity": r1_parity, "original_v51_successes_exact_parity": original_parity,
                   "original_failures_preserved_in_provenance": 76, "prior_v51r1_failures_preserved_in_provenance": 10,
                   "prior_v51r2_failures_preserved_in_provenance": 2,
                   "wrapper_hashes_unchanged": 108, "string_hashes_unchanged": 108,
                   "layout_warnings": sum(bool(r.get("layout_warning")) for r in public_rows),
                   "correction_literal_cases": sum(bool(r.get("correction_literal_present")) for r in public_rows),
                   "identity_routes": dict(Counter(r.get("identity_route") for r in public_rows if "identity_route" in r)),
                   "usdl_sources": dict(Counter(r.get("usdl_source") for r in public_rows if "usdl_source" in r))},
        "parse_error_counts": dict(failures),
        "private_candidates_file": PRIVATE, "private_candidates_sha256": sha((ROOT / PRIVATE).read_bytes()),
        "readiness": False, "status": "GLOBAL_ALL_MIDNIGHT_PIT_AUDIT_PENDING",
        "source_limitations": [
            "Parse success and a decoded separator are not positive historical daily-version proof.",
            "Full applicable errata catalog and every needed terminal daily target version require independent global audit.",
            "Rendered excerpts, local string/wrapper hashes and printed dates are not publisher HTML hashes or historical receipts.",
            "Unknown required versions block the whole candidate; no retroactive quarantine, features or partial-year scoring."],
        "features_built": 0, "masks_created": 0, "fits": 0, "scores": 0,
        "NQ_price_rows_read": 0, "NQ_2025_plus_opened": False,
        "records": public_rows,
    }
    (ROOT / PUBLIC).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"counts": report["counts"], "parse_error_counts": dict(failures), "readiness": False}))


if __name__ == "__main__":
    main()






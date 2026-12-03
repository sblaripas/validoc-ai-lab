# Review Findings: Branvatic Documentation Set

Reviewed: 13 markdown files + 7 JSON inventories (36,982 files, 19.99 GB). `manifest.csv` was **not** uploaded, so manifest-derived numbers (SHA-256 duplicate counts, widths, DPI) are checked only indirectly, through filenames and byte sizes.

Severity: **P0** = will produce wrong data or break a script. **P1** = will cause rework. **P2** = clarity/hardening.

## A. Findings from the inventory vs. the docs

| # | Sev | Finding | Evidence | Fix (applied in `docs_v2`) |
|---|---|---|---|---|
| A1 | P0 | **679 pages likely land in an `UNKNOWN` book.** Two books use irregular filenames: Maputo 1972 L1 (`B41_0001.jpg`, 379 pages, city/year/book only in folder names) and Nampula 1998 L1D (298 pages, filename `Nampula__1998_L1D`, missing `C1`). Add the 2 `B41_*` files in `Imagens 2/`. README city counts (7,084 + 6,913 + 3,809 = 17,806) are **679 short** of 18,485, which matches exactly. | Filename regex check | Book metadata is now parsed from the **folder** name, with the filename as fallback. Manifest script fails loudly if any `UNKNOWN` remains. |
| A2 | P0 | **Book count is 64, not 62** by folder name (62 regular + the two above). | Folder parse | README/03 corrected; verify against manifest. |
| A3 | P0 | **Beira 1970 L6 is the source of ~165 of the duplicate groups.** It was delivered twice: `..._deolinda.chissano` (205 pages, all with XML) and `..._almerindo.pacule` (165 pages). Filenames inside both carry operator `emilia.socovinho`. | 205 unique page numbers, 165 collisions | Canonical rule now prefers the **complete** copy (more pages, XML present), not the shorter path (the old rule would keep the *incomplete* copy). |
| A4 | P0 | **Beira 1970 L6 p.0165 differs between copies** (1,835,008 B vs 2,178,666 B). 1,835,008 = exactly 1.75 MiB, which looks like a **truncated copy**. It is not an exact SHA duplicate, so it survives dedup and creates two canonical pages with the same book + page number. It also lacks an XML sidecar. This explains why the manifest reports 175 groups / 178 surplus rows while filenames give 176 / 179. | Size mismatch | Conflict detector: same book + page_no + different SHA gets flag `page_conflict`; the larger/complete file is preferred; human check. |
| A5 | P1 | **`Sample/` does not exist.** The folder is `Imagens 2/` (12 copies of pages from three books + 2 `B41_*` files). Also `Imagens 2/2001/` and `Imagens 2/2005/` hold the same three Maputo 2005 L3B pages, and the 2001 folder name does not match the book year. The old `rank()` tests for `"Sample/"` and never fires. | Directory list | Rank uses the real root names; `Imagens 2/` is always last. |
| A6 | P1 | **Sidecar XML files are ignored.** There are 18,470 `.xml` files, one per page (257 bytes each for the sampled file). Likely scanner/indexing metadata. Contents unknown: could provide free metadata, or could contain prior transcriptions/indexing (benchmark-leakage and privacy implications). | Inventory | New step "Inspect sidecar XML" in 03 before benchmarking. |
| A7 | P1 | **Sidecar anomalies:** 2 real pages lack XML (Nampula 1972 L2B p.0222, Beira 1970 L6 p.0165 almerindo copy); 1 XML lacks its image (Nampula 1972 L2B p.0153). | Inventory | Flagged in `quality_flags`. |
| A8 | P1 | **Nampula 1972 L2B is partial** (pages 153/156 to 222; 67 unique), Nampula 1935 L1 has only 34 pages, 1947 L1 has 67, 2007 L43B has 128. The old script hard-codes `coverage_status="complete"` for every book. | Page ranges | Coverage computed from page range; first page > 1 means `partial_start`. |
| A9 | P2 | Non-corpus files inside the tree: 15 `Thumbs.db`, 3 `.DS_Store`, the 6.4 GB `images 2.zip`, and the inventory JSONs themselves. | Inventory | Manifest builder must filter on `.jpg` and ignore the zip. |
| A10 | P2 | "High-resolution" priority list is based on bytes/page: Beira 1961 (1.94 MB), Beira 1970 (2.19), Nampula 1935 (2.18), 1947 (1.85), 1965 (1.57) are clearly high-res. **Beira 1963 L1 is only 1.13 MB/page**, similar to Nampula 2007 L43B (1.13) and Nampula 2016 L29 (1.11). Confirm by width. | Size stats | 04 now says "confirm by measured width". |
| A11 | P2 | Corrupt page confirmed (Nampula 1998 L2C p.0069, 1,722 B). It is the only JPG under 20 KB. | Inventory | No change; flag retained. |

## B. Bugs in the scripts

| # | Sev | Script | Bug |
|---|---|---|---|
| B1 | P0 | `select_benchmark.py` | **Does not produce 100 pages.** The stratified loops have no size cap: roughly 3 pages x ~60 books gives ~180+ pages, and the random and reserve loops then never run. |
| B2 | P0 | `select_benchmark.py` | Output path is hard-coded to `v1` even with `--version v2`. |
| B3 | P0 | `select_benchmark.py` | Quotas (25/45/10/10/10) and selection rules (25/50/75%) in the doc are not implemented. Mixed-tier books are silently dropped from every stratum. |
| B4 | P1 | `make_canonical_manifest.py` | Writes `pages.csv`, but 11 and 04 refer to `manifest_canonical.csv`. Rows with empty city/year/book collapse into `UNKNOWN_UNKNOWN_LUNKNOWN`. `coverage_status` is hard-coded. |
| B5 | P1 | `make_duplicate_review.py` | Rule 3 ("earliest page number") not implemented; selected path depends on string length, not completeness (see A3). |
| B6 | P1 | all | `select_benchmark` is O(n^2) (rebuilds a set per call). Harmless at 18k rows but trivial to fix. |
| B7 | P2 | 03 | Example `PG_1a2b3c4d5e6f7g8h` is not valid hex (`g`, `h`); other docs use `PG_000123`. |

## C. Design and methodology issues

| # | Sev | Issue | Recommendation |
|---|---|---|---|
| C1 | P0 | **The 99% gate is ambiguous.** It is stated as gold-label quality and as model quality. A VLM reading 1935 handwritten colonial entries will not reach 99% field accuracy; "do not scale if any gate fails" would block the project indefinitely. | Separate **gold-quality gates** (annotator agreement) from **model gates** that are tiered by era/script, and use **selective automation**: auto-accept only above a calibrated confidence threshold whose measured precision is >= 99%; route the rest to humans. Report a risk-coverage curve. |
| C2 | P0 | **Privacy/legal.** Records through 2017 (Maputo 2017, Nampula 2016) concern living people, including minors. Sending images to cloud APIs needs an explicit authorization from the registry/data owner. Redacting before OCR is not possible, so the doc's "mask names when possible" is not actionable. | Add a go/no-go **authorization gate** before any cloud call; zero-retention terms; consider restricting cloud benchmarking to older books or to a subset approved by the data owner; log every call. Seek local legal advice on applicable Mozambican data-protection rules. |
| C3 | P1 | **Benchmark size vs. selection rules conflict.** "First/last/25/50/75%" = 5 pages per book x 64 books = 320 pages, but the benchmark is 100 pages and 45 standard slots. | Choose ~30 books and 3 pages each, or 1-2 pages per book across all books. Documented in 04. |
| C4 | P1 | **Reserve counted inside the 100** means 90 usable pages, yet acceptance says 100/100. | 90 core + 10 reserve held separately, 100 once finalised. |
| C5 | P1 | **Leakage by book.** Benchmark pages come from nearly every book; training on the other pages of the same books leaks hand, layout and operator. The doc splits training by book but not the benchmark. | Report **seen-book** and **held-out-book** scores separately; or exclude benchmark books from training. |
| C6 | P1 | **Fast verification invites rubber-stamping** when two models agree (correlated errors, same plausible hallucination). | Blind double-annotation on >= 20 pages; report inter-annotator agreement; random audit of "agreed" fields. |
| C7 | P1 | **Field names are inconsistent** (`person_full_name` vs. `child_full_name`); schema nests `person` while required-fields list is flat; `null` vs `status: absent/illegible` both used; partial dates have no home in the schema. | One canonical field list + `status` and `date_precision`. See 02. |
| C8 | P1 | **`source_span: "line 4"` is not traceable.** | Store bounding boxes (`bbox`) plus line index. |
| C9 | P1 | Data model lacks runs/versioning: no `run_id` on transcriptions/records, no `extraction_runs`, no `human_corrections`, no extraction status in `record_fields`. | Added. |
| C10 | P1 | **Formulas in 10 are corrupted:** `\times` became a tab + `imes` ("2 	imes"). | Rewritten as plain text. |
| C11 | P1 | Metrics under-specified: record matching algorithm, hallucination definition, CER normalisation (Unicode NFC, diacritics, hyphenation, line breaks), null-vs-null handling, confidence intervals with 100 pages. | Added to 10. |
| C12 | P1 | **Runbook re-runs `select_benchmark` daily**, which could silently change a frozen benchmark. | One-time vs repeatable steps; `benchmark_v1.lock` (SHA list) and read-only. |
| C13 | P1 | 14 of 16 scripts are listed but have no I/O contract. | Table in 11. |
| C14 | P1 | **Preprocessing is referenced but undefined** (audit lists `preprocessing_parameters`). VLMs downscale ~1,600 x 2,300 px pages, which hurts handwriting. | Added tiling/deskew spec and a preprocessing ablation to 08. |
| C15 | P2 | Retrieval design: no embedding model, no hybrid search, no retrieval eval set. Historical names have spelling variants. | Added FTS5 + phonetic/trigram + vectors, and a 100-200 query eval set. |
| C16 | P2 | Active-learning formula depends on self-reported VLM confidence, which is typically poorly calibrated; `quality_risk` and `historical_rarity` undefined. | Calibrate on validation; define terms. |
| C17 | P2 | No effort/throughput estimates. Human validation is the bottleneck (~800-1,250 pages across all benchmarks and training). | Planning table in 09 (assumptions explicit, replace with pilot measurements). |
| C18 | P2 | Provider terms may restrict using cloud outputs to train models. | Check before using cloud drafts as training data (only human-approved gold is planned, but state it). |
| C19 | P2 | Prompt typo ("inferia" to "infira"); prompts promise a schema "fornecido" that isn't defined; model asked to emit `page_id`/`model_id`/`raw_model_response` (pipeline should fill). | Fixed in 05. |
| C20 | P2 | Gold example `approved_at: 2026-11-30` is a future date; "corrupt" listed as a metrics segment. | Placeholder; removed. |

## D. What the docs get right (kept)
Cloud = drafts, humans = truth; immutable originals; versioned outputs; split by book; frozen benchmark never trained on; evaluation by segment; hardware roles.

## E. Open questions for you
1. What is inside the XML sidecars? (Paste one.)
2. Do you have written permission to send pages to cloud providers?
3. Who annotates, and how many hours are available?
4. Can you upload `manifest.csv` (or its first 20 rows + header)? I'd like to verify column names and the 175/178 duplicate counts.

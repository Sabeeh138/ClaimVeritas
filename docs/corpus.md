# G1 source snapshot and coverage

Edition: **original English Official Journal**, Regulation (EU) 2024/1689,
CELEX **32024R1689**, OJ L 2024/1689, **12 July 2024**. This is not the current
consolidated law and must not be presented as such. Publication text:
https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng

The full **1,262,391-byte XHTML** is retained unchanged in
`data/raw/oj-l-202401689-en.xhtml`, with SHA-256:
`8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a`.
`.gitattributes` disables text/EOL conversion for that file. It is intentionally
tracked so a clean checkout supports offline parsing/tests. Failed requests and
exploration caches stay ignored. `data/source_manifest.json` records acquisition
time, requested/resolved URLs, byte count, source identity, parser version, every
selected section ID, attribution and derived-artifact checksums.

## Acquisition and authority

EUR-Lex HTML/ELI/text requests returned HTTP 202 empty/browser-verification pages.
Those responses were rejected as corpus material. The official Publications Office
CELLAR SPARQL service identified work `dc8116a1-3fe6-11ef-865a-01aa75ed71a1`, English
expression `.0006`, XHTML manifestation `.0006.03`. Its metadata response is retained
in `data/raw/cellar-english-metadata.json`. Both the CELLAR item URI and standard
Publications Office download handler returned identical XHTML bytes. The successful
handler request and timestamp are recorded in the manifest. Some other official
item/alias requests returned 400/404/500; these are not hidden or treated as evidence.

CELLAR describes the official work/expression/manifestation/item relationships:
https://op.europa.eu/en/web/cellar/cellar-data
The original OJ XHTML technical converter comment is dated October 2024; the pinned
representation is not claimed to be the exact HTML bytes served on 12 July 2024.
Edition identity comes from the original work/OJ metadata, English filename and
original inventory of 113 articles/13 annexes; exact bytes are fixed by checksum.
No consolidated version, third-party transcription, PDF/OCR or additional corpus
was substituted. Referenced directives/regulations are not downloaded.

Attribution: European Parliament and Council of the European Union; published by
the Publications Office of the European Union. Source text retains its attribution
and official identifiers; no logos, stylesheets or linked assets are copied. This
is regulatory source text, not a software package to which we assign an MIT license.
The EUR-Lex legal-notice URL is recorded; it returned a browser-verification page
in this session, so no claim is made that its current reuse terms were read.

## Selected coverage

The full raw publication is an acquisition/audit artifact. The **indexable subset**
contains only these **20 roots**, yielding **347 sections**:

| Roots | Purpose |
|---|---|
| Articles 1, 2, 3 | Subject matter, scope and source-defined numbered definitions |
| Article 6 | High-risk classification, conditions and exceptions |
| Articles 8–15 | Compliance requirements, risk/data management, documentation, logging, transparency, oversight, accuracy/security |
| Articles 16–17 | Provider obligations and quality management |
| Article 43 | Conformity assessment and annex procedures |
| Annexes I, III, IV, VI, VII | Product legislation list, high-risk categories, documentation and assessment procedures |

Counts: 15 article roots, 5 annex roots, 69 paragraphs, 223 points, 35 items.
All remaining **98 articles**, **8 annexes**, recitals, footnotes outside selected
roots and third-party legislation are excluded from the derived corpus. An omitted
provision is out of scope even though its bytes occur in the archival XHTML. Do not
infer that the selected subset answers every regulatory question. It offers enough
direct/contradictory and linked provision structures for the later 20-case benchmark;
the benchmark is **not authored or scored in G1**. Coverage may be revised only by
an explicit versioned change before benchmark freeze.

## Text, identifiers and locations

Parser: **oj-xhtml-1.0.0**, Python standard-library ElementTree (no new dependency).
External DTDs are not fetched; entity declarations and oversized sources are rejected.
`raw_text` is the concatenation of XML-decoded text and internal tail nodes in source
order, preserving NBSP, punctuation, Unicode and formatting whitespace. It is not
HTML markup and is not browser-rendered/normalized text. Offsets are Python Unicode
code points, exclusive end. Hash each section's UTF-8 encoding. No search whitespace
normalization or embedding chunking is performed in G1.

Examples: `ART_6`, `ART_6_P2`, `ART_3_POINT_1`, `ART_16_POINT_C`,
`ANNEX_III_ITEM_1`, `ANNEX_VII_ITEM_3_1`. The last denotes the actual source label
3.1., directly under the annex; no artificial parent item 3 is invented. Full IDs
are prefixed by `EU_2024_1689_OJ_2024_07_12_EN:`. Child sections retain parent label,
source order, root offsets, source text hash, real anchor and child-index locator.
An article without numbered paragraphs does not receive a fabricated `P1`.

Some paragraph fragment IDs occur more than once in the full XHTML (including
amending text). Use a **unique ancestor anchor plus a child-index locator** when
necessary. URLs never use invented point fragments. Annex I has independently
numbered lists in Sections A/B, so this parser keeps it whole rather than inventing
ambiguous item IDs. Article 43(1) repeats `(a)`/`(b)` in separate lists: both ambiguous
point labels are omitted, while their original text remains in the paragraph.
The omission is explicit in diagnostics. Root and descendant texts overlap by
design; G2 must choose search/indexing units without double-counting parent text.

## References and review

`data/parsed/references.json`: **127 resolved occurrences**, including explicit
article/paragraph/point targets, article lists/ranges, annex lists and same-article
paragraph mentions. References are extracted once from each selected root and
assigned to its smallest unambiguous containing section. Mention offsets reconstruct
the exact source substring. Resolution checks actual selected IDs, never creates a
target section. Repeated occurrences remain distinct; no DB duplication is involved.

**12 occurrences** are marked verified after Codex source inspection of the source
context, structural label and destination heading. The audit is explicit in
`data/qa/source_review.json`, tied to the raw checksum and exact mention offset.
This is mechanical source-reference review, **not independent human legal review**
and not evidence entailment validation. The other **115** resolved occurrences are
unreviewed candidates (`verified=false`); future traversal must ignore them until
reviewed. Inspected paths include Article 16(f) → Article 43, Article 43(2) → Annex VI
and Annex VI(2) → Article 17. The Article 6(2)/Annex III cycle is preserved as source
data; bounded traversal/visited sets belong to G3, not G1.

`data/parsed/diagnostics.json`: **54 unresolved occurrences** (49 outside subset,
5 explicit external-instrument references), plus the two ambiguous Article 43 point
labels. Malformed ranges, missing subdivisions and ambiguous relative context also
produce typed diagnostics when encountered; regression tests exercise these cases.
Extraction is intentionally conservative, not a complete legal citation grammar:
implied references, chapters/sections, relative point-only phrases, complex mixed
citations and every external-instrument context are not fully resolved. Unreviewed
candidates can still require correction; only reviewed edges may be traversed.

## Commands and reproducibility

From the repository root, after the existing locked backend install:

```powershell
.\backend\.venv\Scripts\python.exe scripts/ingest.py
.\backend\.venv\Scripts\python.exe scripts/ingest.py --check
.\backend\.venv\Scripts\python.exe -m pytest backend/tests/unit/test_ingestion.py
```

Default build and `--check` require no network, DB, key or weights. Build replaces
only changed derived files, using temporary files; repeated builds preserve bytes
and modification times. `--check` validates the committed source, inventory and all
derived hashes without writing. If the raw file is missing, restore it from Git or
explicitly use `--fetch-missing`; this fetches the fixed official URL with a size cap
and timeout and validates identity/hash **before** caching. Changed upstream bytes
fail closed: create a separately reviewed source version instead of updating hashes
automatically. Test downloads are mocked; normal tests block external network access.

The 12 curated section samples span articles/definitions/annexes. Tests independently
compare all sections against actual source anchors/locators and root substrings,
check hashes/order/hierarchy, inspect reviewed edges, and cover a compact **synthetic**
Unicode/nested-table fixture. The fixture is not legal evidence or evaluation gold.

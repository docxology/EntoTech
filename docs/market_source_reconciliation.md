# Market-Source Reconciliation (2026-12-09)

> Advisory register of the external publisher claims that the EntoTech corpus
> cites. Each row records where a figure was read, whether the page was actually
> reachable from this machine on 2026-12-09, and how the cited text was
> reconciled. These are advisories, not facts: **no vendor claim in this report
> was promoted to FACT.**

## Purpose

The corpus leans on syndicated market-research pages whose editions, base years,
and claim windows move without notice. This pass re-checked the 15 citation keys
that carry vendor market sizes, an investment total, and a capacity claim, so a
reader can see which numbers still match their source, which source strings were
corrected, and which pages could not be confirmed live. The machine-readable
rows live in `data/source_reconciliation.yaml` and are loaded by
`src/entotech/source_reconciliation.py`; this document is the human-readable
companion.

## Method

- **Live fetch first:** each `source_url` was requested from this machine on
  2026-12-09 and the cited block was read directly when the page returned HTTP
  200.
- **Wayback fallback for 403s:** where the live page returned HTTP 403
  (Cloudflare or bot wall), the most recent Wayback Machine capture was read
  instead. Those rows are marked `blocked` even though archived content was
  inspected; `http_status: 403` records the live result.
- **`partial`** marks a page that loaded but supports only part of the citation.
- Only claims already present in the corpus were checked. No new vendor value
  was introduced, and no blocked page was described as if it had been fetched
  live.

## Advisory table (15 rows)

| Key | Publisher | Edition | Claim | Access | Disposition |
| --- | --- | --- | --- | --- | --- |
| FEED-MARKET | Mordor Intelligence | 2026–2031 live edition | USD 1.28B 2025; 1.46B 2026; 2.84B 2031; 14.18% 2026–2031; BSF 61.62% of 2025 | accessible (200) | Claim matches; CAGR window is 2026–2031; prior 2025–2030 edition had 2.54B/14.69%; no value change. |
| BSF-MARKET | Meticulous Research | press release 2024-04-24 | USD 3.96B by 2033; 31% 2024–2033; 8.23 Mt by 2033 | accessible (200) | Static page; no base-year value; matches. |
| EDIBLE-FOOD | Grand View Research | 2025–2030 edition (Wayback 2025-10-13) | USD 1.35B 2024; 1.43B 2025; 4.38B 2030; 25.1% 2025–2030 | blocked (403) | Live Cloudflare block; archive matches cited base; terminal/rate added; no value change. |
| BIOCONTROL | MarketsandMarkets | 2023–2028 edition (Wayback 2026-09-14) | USD 877M 2023; 1,630M 2028; 13.2% 2023–2028 | blocked (403) | Live 403; archive matches; the additional Mordor biological-control page now reads 4.25B 2026/6.01B 2031/7.18%, superseding the old 4.01B 2025/5.63B 2030; no value change. |
| POLLINATION-MKT | Business Research Insights | 2024–2033 edition (Wayback 2025-06-24) | USD 2.52B 2024; 3.59B 2033; 4.02% 2024–2033 | blocked (403) | Base year/level differ from the earlier “~2.5–2.7B 2025–26” text; terminal and CAGR match; source string corrected to 2.52B 2024. |
| SILK | Fortune Business Insights | 2025–2034 edition (Wayback 2026-06-12) | USD 24.09B 2025; 26.30B 2026; 53.19B 2034; 9.20% | blocked (403) | Live 403; archive matches; meta description partially re-based to 2026; no value change. |
| FIBROIN | DataIntelo | live 2025–2035, report 517927, updated 2026-12-03 | USD 54.0M 2025; 200.19M 2035; 14.0% | accessible (200) | Live magnitude is tens of millions, not the cited 320–490M; older 2025–2033 snippet (487.5M/11.2%) is unopenable and has no Wayback capture; reference text corrected and the biomedical-fibroin allocation lowered 300→60 (ESTIMATE, low confidence); do not promote. |
| CHITOSAN | Precedence Research | live, last updated 2026-09-09 | USD 19.15B 2025; 116.19B 2035; 19.76% | accessible (200) | Broad figure matches; the narrow 2–3B product-scope cluster is absent and untraceable; reference text corrected. |
| MDT | Mordor Intelligence | 2026–2031 live edition, published 2025-08-21 | USD 15.51M 2025; 25.47M 2031; 8.62% 2026–2031 | accessible (200) | Prior 23.5M/2030 endpoint is a superseded edition; no Wayback capture; reference text corrected. |
| VECTOR | MarketsandMarkets | 2024–2029 edition (Wayback 2026-06-17) | USD 21.72B 2024; 29.80B 2029; 6.5% | blocked (403) | Live 403; archive matches; page FAQ also prints 21.11B/28.58B/6.2%; cite the headline block; no value change. |
| TERMITE | Mordor Intelligence | 2026–2031 live edition, published 2025-08-26 | USD 5.89B 2025; 8.54B 2031; 6.39% 2026–2031 | accessible (200) | Matches; CAGR window is 2026–2031. |
| SMART-PEST | Precedence Research | live, last updated 2026-09-28 | USD 960.06M 2025; 1.631B 2034; 6.07% | accessible (200) | Prior 905.5M/2024 figure is a superseded 2025-10-12 archive; page stat cards mislabel Mn/Bn; source string corrected to 960.06M 2025. |
| APICULTURE-TECH | GrowthMarketReports | fixed 2024-base edition, published Aug 2025 | USD 186.2M 2024; 573.8M 2033; 13.4% | accessible (200) | All four figures exact; TOC still says 2023–2032. |
| INSECT-FARMING-INVEST | Rethink Priorities | 2024-12-05 | ~USD 2B publicly disclosed to end-June 2024; $745M/36% stopped or restructured | accessible (200) | Evidence record `rethink_insect_farming_investment_2024`; publicly disclosed, not total capital deployed; page also says 37% in one summary; no value change. |
| BSF-CAPACITY | SalmonBusiness | 2020-11-20 article | Nesle 15,000 t/yr; Decatur 60,000 t/yr planned; EUR 140M raise, EUR 200M total | partial (200) | Article does not mention Ynsect; the 200,000 t/yr and >$600M claims were misattributed and removed from [BSF-CAPACITY]; Ÿnsect >$600M is now cited under TECHCRUNCH-YNSECT-2025; no market value change. |

## Resolved vs unresolved

- **Access:** 9 accessible, 5 blocked, 1 partial. The register summary therefore
  reports `total = 15` and `unresolved_count = 6` (blocked plus partial).
- **Claim disposition:** all 15 cited texts now match a retained live or archived
  source. Fourteen kept their market value unchanged; FIBROIN additionally
  lowered its low-confidence biomedical-fibroin allocation 300→60. Six citations
  needed a source-string or reference-text correction: POLLINATION-MKT, FIBROIN,
  CHITOSAN, MDT, SMART-PEST, and BSF-CAPACITY.
- **Blocked is an access status, not an unreconciled number:** all five blocked
  pages were reconciled against a Wayback capture. The single partial row
  (BSF-CAPACITY) is partial because the article supports the capacity and finance
  figures but not the removed Ÿnsect / 200,000 t/yr attribution.

## The 36-advisory caveat

The research pass that produced this register also produced a row-level Template
Stage 04 advisory report covering 36 advisories. That report is **not retained in
this repository**, so only the 15 citation keys and their 16 URLs above (the 15
`source_url` entries plus the single `additional_urls` entry for BIOCONTROL) can
be reconciled against retained repo artifacts. The remaining advisory rows are
not reproducible from this repository and are not asserted here.

## Corrections applied to the corpus

- `data/sectors.yaml`, managed pollination: source now reads
  “$2.52B (2024) -> $3.59B (2033), 4.02% CAGR; archive 2025-06-24; live 403”.
- `data/sectors.yaml`, smart-trap monitoring: source now reads
  “Precedence smart-pest-monitoring $960.06M (2025)”, keeping the Dataintelo
  clause.
- `data/claim_ledger.yaml`, maggot debridement: source now reads
  “Mordor $15.51M (2025) to $25.47M (2031), 8.62% CAGR; Grand View $14.3M (2024)”.

No vendor market-size, growth-rate, capacity, or investment claim was promoted to
FACT. The linked investment record keeps its existing `ESTIMATE` tag in
`data/evidence_register.yaml`.

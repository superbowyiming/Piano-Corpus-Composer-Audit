# Saved sources, 2026-11-28

Pages and API responses fetched on 2026-11-28 (UTC) to give checkable sources for the manual judgements that change the result data (purpose A). Every request is listed in `manifest.csv` (file, url, retrieved_utc, http_status, bytes, sha256), including the failed ones. The source files built from these responses are:

- `validation/region_map_sources.csv` (M49 code, region and sub-region for every label of `validation/region_map.csv`; a quote from a saved page for the 24 labels that need outside knowledge)
- `validation/imslp_category_map_sources.csv` (the same for `validation/imslp_category_map.csv`)
- `overrides/composer_overrides_sources.csv` (IMSLP work pages for the 16 MAESTRO roles without a recorded reason)
- `validation/review_extra_sources.csv` (IMSLP person pages for two judgements without a source)

Hosts: unstats.un.org (the M49 overview page; its table is embedded in the HTML, there is no separate CSV or Excel file), en.wikipedia.org (intro extracts through the API), imslp.org (MediaWiki API: search, page wikitext), piano-midi.de (refused both requests with HTTP 418 and an empty body; no MAPS source could be taken).

`scripts/fetch.py` made the requests (at least 1.5 s apart, a generic User-Agent, a URL already in the manifest is not fetched again); `scripts/build_sources.py` builds the four source files from the saved responses only and checks that every quote is a literal substring of a saved file and at most 30 words. The pages are third-party content (Wikipedia text under CC BY-SA; IMSLP and UN pages under their own terms).

# Workflow: Competitor Analysis & Market Intelligence Report

## Objective

Produce a branded PDF report for Eirene that identifies competitors in its
market, surfaces what's working well for them, finds gaps Eirene can exploit,
and gives an ongoing way to keep tabs on the market. Runs on-demand or on a
weekly schedule.

## Required inputs

- `data/business_profile.json` — static business context (name, description,
  target market, positioning). Update this file directly if the business
  changes; don't ask the user to repeat it each run.
- `assets/brand/brand.json` — colors, fonts, logo path. Update via the brand
  guidelines process, not per-report.

## Steps (agent-executed)

1. **Load business context.** Read `data/business_profile.json`.

2. **Research competitors.** Use WebSearch/WebFetch directly (this step is
   exploratory and judgment-heavy, so the agent does it rather than a rigid
   script) to find businesses competing for the same customers described in
   the business profile. For Eirene: cafes/coffee chains/roasters serving
   Bangalore's working professionals, students, and locals. Aim for 4-8
   competitors that meaningfully compete, not an exhaustive list. For each
   competitor gather:
   - `name`
   - `summary` (1-2 sentences on what they are / how they position themselves)
   - `price_point` (rough range if discoverable)
   - `strengths` (2-4 bullets)
   - `weaknesses` (2-4 bullets, be honest — thin research is itself a weakness
     to note, don't invent detail you can't support)
   - `notable_offerings` (menu items, formats, loyalty programs, etc.)
   - `source_url` (at least one link backing the summary)

3. **Synthesize patterns and opportunities.**
   - `whats_working`: cross-competitor patterns (e.g. "most offer app-based
     ordering", "co-working-friendly seating is common near tech parks")
   - `opportunities`: gaps between what competitors do and what the business
     profile's target market wants, framed as actionable ideas for Eirene

4. **Check for market changes (weekly/re-runs only).** Build a snapshot dict
   `{"competitors": [{"name", "price_point", "notable_offerings"}, ...]}` from
   the research above, then run:
   ```
   python3 tools/market_tracker.py diff --business Eirene --data <snapshot.json>
   ```
   Use the returned list as `market_changes` in the report data (omit the key
   entirely on a first run with no prior snapshot — the tool returns `[]`).
   Then persist the new snapshot:
   ```
   python3 tools/market_tracker.py save --business Eirene --data <snapshot.json>
   ```

5. **Assemble the report data JSON** matching the schema `tools/generate_brand_report.py`
   expects (see its template `tools/templates/report.html.j2` for the exact
   fields): `business`, `report_date`, `executive_summary`, `competitors`,
   `whats_working`, `opportunities`, `market_changes` (optional),
   `market_tracker` (optional `{"watchlist": [...], "next_review_date": ...}`
   — signals worth tracking going forward and when the next scheduled run is).

6. **Generate the PDF:**
   ```
   python3 tools/generate_brand_report.py --data <data.json> --output <path>.pdf
   ```

7. **Deliver the PDF** to the user (send the file directly, don't just
   describe it).

8. **Commit and push the snapshot update.** `data/market_snapshots/` changes
   are real state, not disposable — commit them (`git add data/market_snapshots
   && git commit -m "..."`) and push with:
   ```
   python3 tools/push_to_github.py
   ```
   This pushes straight to github.com using `GITHUB_PUSH_TOKEN` from `.env`
   because the harness's own GitHub App connection currently lacks write
   access. If `.env` has no `GITHUB_PUSH_TOKEN` set, leave the commit local and
   tell the user a push is pending.

## Tools used

- `tools/generate_brand_report.py` — deterministic HTML→PDF rendering with
  brand styling. Don't hand-roll PDF output elsewhere; extend this template if
  the report needs a new section.
- `tools/market_tracker.py` — deterministic snapshot storage/diffing under
  `data/market_snapshots/`. This is what makes "keep tabs on the market"
  possible across runs instead of re-researching from scratch every time.
- `tools/push_to_github.py` — deterministic push fallback reading a PAT from
  `.env`. Remove once the harness's own GitHub connection has write access.

## Edge cases

- **Sparse web data on a competitor:** say so in `weaknesses`/`summary`
  rather than fabricating specifics. A competitor with no discoverable online
  presence is itself a data point (either irrelevant to this market or worth
  flagging as an opportunity).
- **No prior snapshot exists:** skip the "What's Changed" section entirely
  (omit `market_changes` from the data JSON) rather than showing an empty
  section.
- **Business profile changes:** update `data/business_profile.json` first,
  then re-run — don't hardcode business details into the workflow steps.

## Learnings

(Update this section as the workflow is used — rate limits hit, search
queries that worked well, competitors that turned out to be irrelevant, etc.)

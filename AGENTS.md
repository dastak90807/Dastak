# Dastak 90807 website: rules for AI tools

Site: https://www.dastak90807.com (Dastak Online Document Facilitation, Registered Facilitator Code 90807). Static HTML/CSS/JS on Cloudflare Pages. `main` publishes instantly.
Any AI tool (Claude, ChatGPT/Codex, others) must follow these rules. Reply in simple English, 5-7 short bullets. Urdu must be natural Pakistani Urdu, never Hindi or Devanagari.

## Workflow (strict)
1. Read-only by default. A request to review, audit, compare or explain is not permission to edit, commit, merge or deploy.
2. Never push to `main`. Every change, even one line, goes on a feature branch + Pull Request. Group small fixes into one PR and one batch commit.
3. Two approval gates: Gate 1 before changing files, Gate 2 before merging. After each push, share the Cloudflare preview link and wait for approval.
4. Before changes, give a numbered Pre-Approval Summary (5-7 bullets): Smart Way vs Hard Way, affected files, benefits, risks, current `main` SHA and rollback plan.
5. Evidence only. Never say something works without checking it. Mark unverified items "Needs Verification".
6. Major or multi-file changes: compare the live site with `main` first and report differences.
7. DRY: never edit header, footer, nav or contact details page by page. Use shared files (`assets/footer.html`, `assets/footer.css` via `functions/_middleware.js`, `assets/styles.css`).
8. Free tools only. Never add paid plugins or APIs.
9. Never commit passwords, API keys, tokens or private emails. This repo may be public.

## Business facts
- Facilitator: Muhammad Usman, Registered Citizen Facilitator, Code 90807, Maryam Ki Dastak (Punjab).
- WhatsApp/phone: +92-345-5583530. Only public email: support@dastak90807.com.
- Address: Sandal Road, Ward No. 14, Gujar Khan, District Rawalpindi, Punjab.
- "800+ citizens" and the Google rating appear as text or a badge only. Never add AggregateRating or Review schema.
- To change the public count, never edit pages one by one. Run `python3 scripts/set_citizen_count.py NEW` (dry run), read the list, then add `--apply`. The current count is stored in `scripts/site_facts.json`. For the Google rating card (shown with a date in only a few places) run the same script with `--rating`, `--reviews` and `--date`. Elsewhere say "highly rated on Google", never a number. Then use a branch and a pull request.
- Helpline 1202 stays as is, labelled the official Dastak helpline, never as our number.
- Local doorstep area: Gujar Khan, Rawalpindi and nearby areas. Online priority services: all Punjab and overseas Pakistanis.

## Compliance (never break)
- Other provinces and areas (for example Islamabad (ICT), AJK, Sindh) may be mentioned for information only. Never offer or advertise services outside the current service areas.
- No biometric, smart card or duplicate file service.
- No fixed delivery days. Use "the department usually takes 3-5 working days, sometimes within 24 hours".
- No static government fee tables in articles or guides; link to our Fee Calculators. Exception (owner approved 26 Dec 2026): calculator pages may carry fee and fine tables below the calculator, with figures only from the official Dastak or DLIMS page and a "checked on" date.
- Every page carries the disclaimer: Dastak 90807 is a Registered Citizen Facilitator, not a government department or portal.
- Use only our own Dastak 90807 logo. No government emblems or third-party images.
- Follow Google, Meta and TikTok policies.

## Calculators (100% accuracy)
- DL, Car/Jeep and Bike calculators: always add the PKR 950 facilitator fee.
- Every PDF estimate keeps the Dastak 90807 watermark.
- Do not change the brand integrity lock unless approved.

## Code and SEO
- Bilingual: `/en/` and `/ur/` (RTL, Noto Sans Arabic). Keep `scripts/build_urdu.py`, Clarity, CSP and the IndexNow workflow working.
- Urdu build safety: never commit a full `build_urdu.py` rebuild of `ur/`; it can overwrite hand-fixed Urdu. Run `python3 scripts/check_urdu_drift.py` before any Urdu change (add `--show` to see lines). Page dates live in `scripts/ur_dates.json`. Pages with known drift are listed in `scripts/ur_drift_known.json` (goal: empty).
- Every page needs a unique canonical + og:url, valid JSON-LD, alt text and aria-label.
- New page or guide: update `sitemap.xml`, `llms.txt`, the site search index and the homepage guides list.
- Files written to the repo must be 100% complete, with no placeholders.

## After every change, check
Navigation, responsive layout, bilingual match, watermark, PKR 950, formulas, canonical, schema, sitemap, internal links. Share images: run `python3 scripts/check_share_images.py` (read-only). It must say OK: every page needs its own banner (1200x630, under 300 KB) and alt text, never a placeholder from `assets/og/` or the old generic banner. A new page or guide gets its own banner before it is merged.

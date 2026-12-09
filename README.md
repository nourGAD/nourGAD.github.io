# nourgad.github.io

Personal site of **Nour Gad** — Senior RAN Engineer, Technical Project Manager, and app builder.

Live at **https://nourgad.github.io**

The full source, plus the Docker / Kubernetes / Terraform / CI setup ("Portfolio-as-Code"), lives in [nourGAD/portfolio](https://github.com/nourGAD/portfolio). App privacy policies are served from https://nourgad.github.io/portfolio/.


## Portfolio V2 — review branch

V2 is a static, dependency-free website. It adds a shared responsive light/dark
design, Arabic RTL overview and localized app detail pages, a delivery dashboard,
a schematic country map, expandable timeline, five product pages, interactive
architecture components, search, and a local recruiter FAQ. The original four
pages, internal anchors, original case study images and three existing PDF CVs
are retained.

### Run and validate

```sh
python -m http.server 8765 --bind 127.0.0.1
python tests/check_site.py
node --check assets/v2.js
# optional: external links (status report, private/testing URLs may require access)
python tests/check_site.py --external
# optional: install Playwright and its browser for visual/interaction tests
pip install playwright==1.52.0
python -m playwright install chromium
python tests/browser_test.py
```

The PR workflow runs static and browser checks and reports external link status.
It has read-only permissions and contains no publishing/deployment step.
The separate Portfolio-as-Code source repository is not changed by this PR;
sync the accepted changes with that upstream before any future automated export.

### Privacy and security

- No remote scripts, fonts, or trackers. Metadata includes a restrictive CSP
  (self-only scripts, media and images, no connections or objects; the original
  inline CSS requires `unsafe-inline` styles). GitHub Pages controls HTTP-level
  headers; a hosting-level frame-ancestors policy cannot be added via meta.
- Theme choice uses local storage. Local analytics is opt-in and only counts
  views in the current tab's session; there is no collection of visitor counts
  or personal data by the site.
- The contact form opens a draft in the visitor's email client; it does not post
  to a server or send on its own. The local recruiter assistant uses documented
  keyword-based facts and source links, not an LLM or remote model.
- App repositories are private. Links are labeled accordingly. Store closed
  testing links require eligibility; no production availability is implied.
- Certification issuer links are not individual credential verification. Add
  official public credential URLs or certificate identifiers when supplied.
- Product media: Qetaatak images are supplied Play marketing screenshots,
  resized as WebP, with a silent screenshot slideshow; CV Match includes a
  sample template preview (not an app screenshot). Original app icons are used
  where available. Other app pages have labeled illustrative feature
  walkthroughs, not fabricated screens or live video. Add approved screenshots
  and recordings for those apps when supplied.
- Arabic coverage is a localized overview and complete localized app detail
  pages; long original English testimonials, case studies and cloud evidence
  remain linked rather than being silently replaced or mistranslated.
- Current statuses and impact figures are sourced from the original site; no
  invented performance numbers, releases, certification IDs or credentials.

### Review before deployment

Verify issuer links and public eligibility of testing links, supply missing
app screenshots/recordings, decide on an approved backend if generative AI,
server-delivered contact or aggregate analytics are required, and complete any
additional full-text Arabic localization. No production deploy or merge is
part of this upgrade.

# Parth Barahate — Portfolio

A responsive, static portfolio focused on backend engineering and applied AI. Built with HTML, CSS, and a small JavaScript enhancement layer; no build step, dependencies, external fonts, analytics, or runtime GitHub requests.

## Preview locally

From this directory, run:

```sh
python3 -m http.server 4173 --bind 127.0.0.1
```

Open http://127.0.0.1:4173. Stop the server with Ctrl+C. You can also open `index.html` directly.

## Files

- `index.html`: all experience, project descriptions, skills, education, and contact content. Content and native project-detail disclosures remain available without JavaScript.
- `styles.css`: palette, layout, project diagrams, responsive rules, and reduced-motion support.
- `script.js`: mobile navigation, project filters, current-section navigation state, sticky-header offset tracking, and entrance animations.
- `assets/Resume_ParthBarahate.pdf`: the supplied latest resume, available from each resume link.
- `assets/favicon.svg` and `site.webmanifest`: site identity.
- `profile.jpg`: the original profile photo, retained as requested.

## Content sources and boundaries

Resume source: the latest resume supplied for this redesign, reviewed on 19 December 2026. Current contact details are Pune, Maharashtra, India; open to relocate; +91 9146526579; parthbarahate221@gmail.com. Past role locations remain attached to the corresponding jobs.

The experience section covers both platforms at Our National Conversation (April 2025–August 2026) and the SMB low-code SaaS work at Commous (September 2021–January 2023). Performance figures are from the supplied resume, not new portfolio benchmarks. The SQL improvement retains its “under test load” qualifier.

Projects are the six repositories pinned on https://github.com/parthob12 at review time:

- https://github.com/parthob12/DistNotification-EventProcessing
- https://github.com/parthob12/Multi_Tenant_App
- https://github.com/parthob12/SearchRankingEngine
- https://github.com/parthob12/AnomalyDetectionSystem
- https://github.com/parthob12/Snippet-Application
- https://github.com/parthob12/DrowsinessDetectionSystem

Descriptions were checked against repository READMEs and selected source files. The snippet project's Vue implementation is described rather than its README's MERN label. Drowsiness detection is described as OpenCV/dlib, consistent with its repository. Project illustrations show conceptual structure, not live application output or measured results. The professional persona application is presented under ONC experience, with no invented public repository link.

## Updating content

Edit the static entries in `index.html`. Project category values are `backend`, `ml`, and `fullstack`. If adding or removing projects, update the All work badge, initial count, and all-project count string in `script.js`. Replace the PDF in `assets/` to update the downloadable resume. No API credentials or email service are needed; email and phone links open the visitor's configured apps.

## Scrolling and animation

- Each main section uses native CSS scroll snapping with `scroll-snap-stop: always` to prevent passing over the next section in a single scroll operation.
- Sections have a viewport-based minimum height, with no maximum height or nested scroll areas. Long experience/project content remains scrollable within its section. The sticky-header offset follows the actual header height.
- Entrance effects use IntersectionObserver and the Web Animations API. Content is visible by default; elements animate once when entering view. Reduced-motion preferences disable entrance effects, and changing that preference cancels active effects.
- These are local HTML/CSS/JavaScript features. The effects need no external animation library or CDN; deployment uses the artifact workflow below. Browser-specific scroll physics still need testing on the target browser/device.
- The displayed copyright is fixed at 2027 and is not overwritten by the system year.

## Safe GitHub Pages deployment

`deploy-gh-pages.sh` now prepares a verified static artifact. It does not change branches, stage files, create commits, push, or deploy. This replaces the unsafe branch-publishing approach found in remote `main`.

```sh
bash deploy-gh-pages.sh
```

The command prints a fresh temporary artifact directory. Only reviewed public files are copied, including the downloadable resume. Git metadata, environment files, README, tests, scripts, and unused images are excluded. Missing assets, broken section anchors, root-relative asset URLs, and symlinks fail validation. A failed copy cleans up only that run's new output directory.

`.github/workflows/deploy.yml` validates pull requests. On a push to `main`, or a manual run on `main`, it tests and packages the static site, uploads the artifact, and deploys it using the `github-pages` environment. The build job has read-only repository access. Only the deploy job receives Pages write and OIDC permissions. Official actions are pinned to immutable commits. This workflow does not install npm packages or use the remote repository's old Node 18/Vite build.

Repository setup: in **Settings → Pages**, select **GitHub Actions** as the source, enforce HTTPS, and restrict the `github-pages` environment to `main` with any required reviewers. Repository branch protections and environment settings are server-side controls and are not configured by this script.

The legacy React/Vite implementation and branch-publishing scripts are retained in Git history. The current site uses the static artifact workflow. Publish reviewed commits through a normal, non-force push to `main`; GitHub Actions handles deployment.

Run deployment safety checks with:

```sh
bash -n deploy-gh-pages.sh
python3 -B -m unittest discover -s tests -v
```

## Verification

Completed checks:

- `node --check script.js` and `git diff --check` passed.
- Static HTML audit passed: six project entries, unique IDs, working section anchors, local asset targets, external-link attributes, and current resume contact details.
- Local HTTP checks returned 200 for the page, stylesheet, script, manifest, favicon, photo, and resume.
- The copied resume matches the supplied PDF by SHA-256.
- Offline script checks with a minimal DOM fixture passed for project filter counts/state, menu open/close, navigation close, Escape/focus return, outside click, desktop reset, and footer year. These do not substitute for browser tests.

Browser automation was unavailable in this session (browser access host unavailable). Desktop/mobile visual inspection and real-browser interaction checks remain to be done before publication. The page includes responsive and reduced-motion rules, but their rendering has not been visually verified.

A successful source push does not by itself prove deployment succeeded. Check the GitHub Actions deployment result before treating a release as live.

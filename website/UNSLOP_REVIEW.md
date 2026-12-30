# Unslop review

Initial audit dated 1 December 2026. Screens reviewed then: qa/screenshots/desktop-home.png, tablet-text-200.png and phone-text-250.png. The current screenshots and checks are documented below.

## Signs checked

- Surfaces and color: no gradients, glows, blobs or glass. One neutral ramp with a plum tint; the claret accent appears only as the cluster rule, links, focus ring, the selected pair edge and the chart margin line. No sign found.
- Type: headings at weight 400, sentence case, no uppercase tracked labels, no italic emphasis. p-values in one mono format with tabular figures. No sign found.
- Icons: none used, no emoji. No sign found.
- Spacing: all margins, paddings and gaps are 4px steps (8, 16, 20, 24, 32, 48, 64). No sign found.
- Copy: no greeting, no exclamation marks, no hype words, no trailing periods on buttons. No sign found.
- Components: one chart, one series, one highlight color, no pills or badges. No sign found.
- Hero: asymmetric split, one action. No sign found.
- Motion: one user-started, finite playback; no hover scale, no load animation. No sign found.

## Found and fixed

- The cluster-rule rows in the hero example and the pair explorer were broken: the rule was a pseudo-element inside a flex row, which pushed the second system name to the right edge and left the rule floating on its own line (desktop-home.png). Rebuilt as a separate list item between the two system rows, names left aligned, the decision and p-value on one muted line below.
- At 250% text on a phone, long system names (CUNI-DocTransformer) widened the page to 410px on a 390px viewport. Names now wrap anywhere; the probe and the QA overflow check both pass.
- At 250% text the 40px headline squeezed to a few words per line. Headline and section sizes are now capped by viewport width.

## Not checked in the 1 December run

- The fixed rows were not reopened as a screenshot (the 3-image budget was spent); the final QA run (40 of 40 checks) covers overflow, squeeze and axe but not visual alignment.
- Right-to-left: not applicable, the site is English only.

## 30 December 2026 refresh

The default phone capture was 6,718px tall and included an old development-credit line that no longer appeared in the live HTML. I rebuilt the opening around the saved reproduction, moved the paper walkthrough behind a native disclosure, shortened repeated results prose and kept the interval, pair explorer and a direct limitation in the visible path. Validation and control details remain available under Methods and checks. The obsolete screen captures were replaced from the current build.

At 390px, 768px and 1440px, the refreshed page rendered without horizontal overflow or console errors. At 250% text on 390px and 200% on 768px it remained within the viewport. Axe reported no WCAG A/AA violations at phone, tablet, desktop, dark mode, expanded details and selected-pair states. The paper and validation disclosures opened, the en-de selector and all-pairs filter returned 171 pairs, comparison changed the verdict, playback started and paused, and JSON export passed `tools/check_export.py`. Reduced-motion emulation hid playback. Keyboard Tab reached the skip link. A missing favicon caused one failed check; a small cluster-rule SVG was added and the complete pass then succeeded.

Local Lighthouse lab scores were mobile performance 100, accessibility 100, best practices 100 and SEO 54. Desktop scores were 94, 100, 100 and 54. LCP was 1.4s and CLS 0.01 on both runs. Mobile TBT was 20ms and desktop TBT was 0ms. SEO reflects the retained `noindex`. These are local lab runs with no field data.

The npm lockfile first failed `npm ci` because two optional Rollup platform packages were missing. A lockfile sync fixed the clean install. `npx vite build` and the saved-data projection check pass. `npm run build` remains blocked by a pre-existing mismatch between `PROTOCOL.md` and the saved extension-validation input hash. The scientific files and saved outputs were not changed to work around it. Python tests were not run to completion because the system Python lacks SciPy.

No VoiceOver session or hosted performance measurement was made in this refresh. The website remains directly viewable at its public URL. Its `noindex` setting was left intact.

# Unslop review

Audit list: Unslop signs.md by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screens looked at as images: qa/screenshots/desktop-home.png, tablet-text-200.png and phone-text-250.png (3 of the 3 allowed), from the QA run before the last one.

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

## Not checked

- The fixed rows were not reopened as a screenshot (the 3-image budget was spent); the final QA run (40 of 40 checks) covers overflow, squeeze and axe but not visual alignment.
- Right-to-left: not applicable, the site is English only.

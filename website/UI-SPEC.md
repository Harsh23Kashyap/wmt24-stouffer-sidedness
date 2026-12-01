# UI spec: study-024 site

Written before the markup. Source of the direction: the WMT24 human ranking table (Section 7.4), where systems are listed by human score and a rule is drawn between clusters that the significance test separates.

## Audience and job

A reader who knows machine translation evaluation (Philipp Koehn's group, a WMT organiser or a student reviewer). In under a minute they should learn what the paper ranked and how, that our reimplementation reproduced it on a development slice, and then, in the study section, what changes when one combination step is made direction-aware. The page's one job: let them pick a real system pair and see both significance decisions side by side, with the evidence and an export they can check.

## Direction

- Product: an independent reading and replay of one statistical step in the WMT24 human ranking, for MT evaluation researchers.
- Character: exact, unhurried, a little bookish.
- World: a printed findings paper and its ranking tables: paper-white sheets, black text, a ruled line where a cluster ends, p-values set in a fixed-width face.
- Moments: the pair explorer, where the selected pair's two decisions sit side by side with the cluster rule drawn or not drawn; and one interval chart of the measured flip share against the 2% margin.
- Signature: the cluster rule. A short claret line (3px, 40px wide) marks "these two systems are separated at 0.05". It appears in the ranking excerpt on the first screen, in the explorer next to each decision, and as the margin line in the chart. Nowhere else.

## Type pairing

- Headings: Hoefler Text (Apple system face), fallback Georgia, serif. Weight 400 and 600 only, sentence case.
- Text: Avenir Next, fallback "Segoe UI", system-ui, sans-serif. 17px base, line height 1.55.
- Figures and p-values: "SF Mono", Menlo, ui-monospace, tabular figures. Never used for labels or headings.
- Scale: 14, 17, 21, 28, 40 px. No uppercase tracked labels.

## Palette with contrast

Light (default) and dark (prefers-color-scheme). Every text and line pair is declared in palette.json and checked by `prt contrast`.

- Paper #f8f6f7, sheet #ffffff, ink #241d23, muted ink #5b525a, rule and accent claret #6a053b, hairline #8c828a for control borders.
- Dark: ground #18141a, sheet #221d24, ink #eee8ec, muted #b8aeb5, accent #f29ac4, control border #8f8590.
- The accent is used for the cluster rule, the focus ring, links and the one selected state. Buttons are ink on sheet with a hairline border.

## Spacing

4px grid: 8, 16, 24, 32, 48, 64. Sheet padding 24 (16 under 40rem). Section gap 48. Inside a group 8 to 16. Text column capped at 68ch; the explorer may use the full content width (72rem).

## Layout archetype

Ranking-table split. First screen: left column with the question, what the paper did, and our reproduction result; right column a short excerpt of a ranking table (system pairs from the selected language pair would be live data, so the excerpt is drawn from the explorer's data after load). Below: "The paper" (method in plain terms, what we reproduced), "Our study" (the direction-aware step, its result, the chart, the limits), "Pair explorer" (one application view), then disclosures for methods, evidence, sources and licenses. Columns stack under 56rem and at 200% text.

## Signature visualisation

The pair explorer draws the two systems of the chosen pair as two rows of a ranking table, once under the released step and once under the signed step. When the step separates them, the claret cluster rule sits between the rows; when it does not, the rows sit in one block with no rule. A reader sees a flip as a rule that appears or disappears.

## Control states

- Select (language pair), radio group (all pairs / pairs that change), list of pair buttons, Step through button, Export button.
- Every control: 44px minimum, hairline border, sheet fill; hover darkens the border to ink; pressed state for the selected pair uses aria-pressed and a 3px claret left edge; focus is a 3px claret outline with 2px offset; disabled is muted ink with no hover.

## Motion

One user-started playback: "Step through changed pairs" walks the changed pairs of the selected language pair, one every 1.6 s, then stops at the last one. Pause button, and it pauses when the tab is hidden. Under reduced motion the button is hidden and the list itself is the static path. No other animation; selection changes are instant.

## Copy tone

Plain and specific. Numbers carry denominators. Every claim sits under a heading that names its own setting: paper results under "The paper", our reproduction under "What we reproduced", the extension under "Our study". The differing result is framed as a difference in setup (sidedness of the Stouffer input), never as an error in the paper. No exclamation marks, no hype, no em or en dashes.

## References used

1. Kocmi et al. 2024, Section 7.4 ranking tables: the cluster rule as the signature and the row layout of the explorer.
2. Unslop by Damir Sokolovsky (signs.md, commit 620163e, CC BY 4.0): the audit list; it decided one accent used in one role, no uppercase labels, one chart with one highlight colour.
3. The /ui skill design-thinking section: earthy, non-default palette and one place for boldness, which decided the claret on paper-white and a serif plus humanist sans pairing instead of Inter.
4. Tufte-style range plots in statistics papers: the interval chart is a single dot and whisker on a bare axis with the margin as a line, no gridlines.

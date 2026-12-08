# UI spec: IDG deletion substrate study

## Audience and job

A reader who knows attribution methods (the paper's author, a student in his lab) wants to know in one screen whether Integrated Decision Gradients keeps its deletion lead over Integrated Gradients when the deleted pixels are blurred instead of filled with the baseline colour. Second job: open any of the 70 cohort images, read its four deletion scores, compare it with another image or the cohort mean, and export a case card that a bundled checker accepts.

## Direction

- Product: a study page that reruns one claim from the IDG paper and tests it under a second deletion setup.
- Character: exact, cool, patient.
- World: the deletion test itself. Pixels are removed in saliency order and the class score fades, like an exposure strip in cyanotype printing where blue depth records how long a patch was exposed. The neutrals are tinted toward cold paper and Prussian blue.
- Moment: the exposure strip, and the slope chart on the bench.
- Signature: the exposure strip. Each image gets four tiles (zero fill and blur fill, by IG and IDG). A tile's blue depth is its deletion AUC, so a lower score (better attribution) reads as a paler tile. The number always sits beside the tile in text colour, never on the tile.

## Type pairing

Big Caslon for headings at weight 400 to 500, Seravek for text and controls, SF Mono (Menlo fallback) for figures and image file ids with tabular numerals. All system stacks, no web fonts. Scale: 15, 17, 21, 27, 34 px at 100%, line height 1.55 for text and 1.2 for headings. Sentence case everywhere, no tracked uppercase labels.

## Palette and contrast

Declared in `palette.json` and checked by `prt contrast`. Light: page #f3f6f8, raised #ffffff, text #17232d, muted text #46566a, accent #0d68a5 (text and focus), chart line #7b8a97. Dark: page #0f171e, raised #17222b, text #e4ebf0, muted #a9b6c1, accent #63a9de, chart line #6c7b88. The accent marks only the selected image and the focus ring; the compared image is drawn in the text colour.

## Spacing

4 px grid: 8 inside groups, 16 between rows, 24 card padding, 48 between sections. Page edge 24 on phones, 32 on wider screens; reading column 68 characters.

## Layout archetype

Exposure-strip split. First screen: the question and the paper's result on the left; our finding with its denominator, the IG control under both setups and one saved image's strip on the right, with one action (open that image on the bench). Then the paper half beside our half, each claim under a heading that names its setting (paper setup with zero fill; our 70-image cohort with zero fill; the same cohort with blur fill). Then the image bench: class filter, image list, evidence strip, compare picker, export, around one measured slope chart of D from zero fill to blur fill per image. Then closed disclosures: methods and limits, checks, what failed, evidence labels, sources and licenses. `.stack-grid` and `.pair-list` from the starter keep the layout readable at 200% and 250% text.

## Signature visualisation

The slope chart: 70 thin lines, each from an image's D under zero fill (left) to its D under blur fill (right), with a zero line. The selected image is the accent line, the compared image is the text-colour line, all others are the muted chart line. It is the one measured chart on the page.

## Control states

Buttons and selects at least 44 px tall. Hover: raised surface step. Focus: 3 px accent outline with 2 px offset. Pressed image in the list: accent left rule and `aria-pressed="true"`. Disabled is not used. Loading: status line with `aria-busy`; error: plain sentence and a Retry button.

## Motion

None beyond a 120 ms colour transition on hover, removed under reduced motion. No playback: the study has no time axis worth stepping through.

## Copy tone

Plain and specific, numbers with denominators, every number taken from claims.json at run time or from the projected per-image rows. The blur result is framed as a difference in test setup, not a contradiction.

## References used

1. Cyanotype exposure test strips: the four-tile strip and the blue depth scale.
2. Edward Tufte's slopegraphs: one line per image between two setups, labels only at the ends.
3. The RISE deletion plots in Petsiuk et al. 2018: the score-fades-as-pixels-go framing in the method text.
4. Unslop by Damir Sokolovsky, references/signs.md (CC BY 4.0): the audit list used for the review in UNSLOP_REVIEW.md.

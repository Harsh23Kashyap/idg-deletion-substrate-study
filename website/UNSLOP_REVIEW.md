# Unslop review

Checklist: Unslop by Damir Sokolovsky, `references/signs.md` (CC BY 4.0, commit 620163e). Screenshots looked at: 3 of the QA set (desktop-home, phone-text-250, tablet-text-200, the last cropped to the first screen).

## Audit after the first passing QA

- Surfaces and color: no gradients, glows, blobs or glass. One accent (#0d68a5 light, #63a9de dark), used on the lead figure, the primary button, the selected chart line and focus. No sign found.
- Type: headings at 500, sentence case, no tracked uppercase labels, no italics for emphasis. Sign found: numbers in mixed formats. Figures in the hero prose were set in mono while the same figures inside claim sentences were in the text face. Fix: figures inside running text now use the text face with tabular numerals; mono stays for the control table, the strip values and image ids.
- Icons: none used. No sign.
- Spacing: one 4 px scale, one padding per card, list rows share one height. Sign found: the control table headers for IG and IDG sat left while their values sat right. Fix: numeric headers right-aligned.
- Copy: no greetings, exclamation marks or hype words. One grammar slip in the paper sentence ("deletion scores 0.181 for IG") rewritten as "the mean deletion score is".
- Components: one chart, one series colour plus the accent and the text colour for selection and comparison; no rainbow, no badges, no pills.
- Landing and hero: asymmetric split, one primary action, no badge above the headline, no social proof.
- Visuals: no stock or decorative imagery; the exposure strip is the one visual moment.
- Motion: only a 120 ms colour change on hover, removed under reduced motion.
- Template look: neutrals tinted toward cold paper, not pure grey; the headline names this study's own nouns.

## Enlarged text

At 200% (tablet) and 250% (phone) the page reads in one column with no overflow. A first version capped body text by viewport width, which kept the 250% screenshot readable but stopped the text from growing; the cap was removed so text scales with the user's setting, and only heading sizes keep a viewport cap. Long image ids wrap inside the case list.

## Result

QA reruns after each fix: 39 of 39 checks passed on the final build (report in `qa/qa-report.json`, earlier reports in `qa/history/`).

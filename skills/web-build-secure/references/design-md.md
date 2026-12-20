# DESIGN.md convention

<!-- Moved verbatim from the original SKILL.md §3. Section numbers (§n) in this text refer to that layout; see the router's section map. -->

Keep `DESIGN.md` at the repo root. Read it before writing any UI. Never invent a color, font, or spacing value that is not in it; if something is missing, add it to the file first, then use it.

```markdown
# DESIGN.md
## Brand: one-sentence positioning, audience, 3 adjectives
## Color tokens: name → hex, with usage (bg, surface, text, accent, danger)
## Typography: families, scale (px/rem), weights, line heights
## Spacing & layout: base unit, container width, breakpoints, radius, shadows
## Components: button, input, card, nav — variants and states (hover, focus, disabled, error)
## Motion: durations, easing, what animates; respect prefers-reduced-motion
## Voice: tone, banned words, CTA wording
## Don'ts: things the model must not do (e.g. no gradients, no stock emoji)
```

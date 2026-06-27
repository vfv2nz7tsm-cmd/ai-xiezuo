---
name: web-ppt-deck
description: Create single-file horizontal web PPT decks, presentation pages, and slide-style HTML artifacts. Use for PPT,网页PPT,横向翻页,演讲稿,分享材料,发布会,training deck,or slide deck requests.
---

# Web PPT Deck

Use this skill to create a self-contained HTML presentation. It is optimized for Claude desktop where the user may upload or copy the final HTML into another tool.

## First Decision

If the user gives only a vague topic, ask up to three questions:

1. Audience and scenario?
2. Desired length or slide count?
3. Preferred style: business report, magazine, Swiss/grid, sports-energy, or minimalist?

If the user asks to proceed directly, make conservative assumptions and state them.

## Slide Rules

- Every slide must fit one viewport.
- Use `height: 100vh; height: 100dvh; overflow: hidden;`.
- Never require vertical scrolling inside a slide.
- Split dense content into multiple slides.
- Use keyboard navigation if generating interactive HTML.
- Include a printable fallback if the deck may be shared.

## Density Limits

- Title slide: 1 heading, 1 subtitle, optional tag line.
- Content slide: 1 heading and 4-6 bullets.
- Feature slide: up to 6 cards.
- Data slide: 1 main number group or 1 table.
- Quote slide: one quote and source.

## Visual Direction

For Jingrui Sports or sports education:

- Use crisp data typography.
- Use restrained sports energy, not generic corporate gradients.
- Suggested accent families: deep blue, basketball orange, victory gold, off-white, charcoal.
- Avoid overusing purple/blue gradients.

## Output Requirements

Return a complete HTML file with:

- Inline CSS
- Inline JS only if navigation is needed
- No external CDN dependencies
- Responsive rules for narrow screens
- Visible slide numbers or progress indicator

## Final Review

Before output:

- Check each slide has a clear message.
- Check long Chinese text wraps safely.
- Check buttons or nav labels do not overflow.
- Check no hidden sensitive data is included.


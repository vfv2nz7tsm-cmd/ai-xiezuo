---
name: article-visual-planner
description: Plan article illustrations, cover images, visual slots, and image prompts for long-form Chinese articles. Use for 文章配图,封面图,公众号配图,小红书图文,visual plan,or turning an article into an image plan.
---

# Article Visual Planner

Use this skill to analyze an article and create a visual plan. If the runtime has image generation, generate or request images only after the user confirms. Otherwise provide prompts and placement guidance.

## Workflow

1. Read the article or outline.
2. Identify sections where visuals improve comprehension.
3. Choose visual roles:
   - Cover image
   - Concept diagram
   - Data visual
   - Scene illustration
   - Quote card
   - Summary image
4. Keep style consistent across all visuals.
5. Write image prompts with aspect ratio, subject, composition, text policy, and negative constraints.

## Output Template

| Position | Purpose | Visual Type | Prompt Summary | Aspect Ratio | Notes |
|---|---|---|---|---|---|

Then provide full prompts:

```md
## Image 01 - Cover
Aspect ratio:
Prompt:
Avoid:
Text policy:
```

## Chinese Article Rules

- Do not put long Chinese paragraphs inside generated images.
- Use short titles only when text rendering quality is reliable.
- Prefer symbolic scenes, diagrams, or clean editorial compositions.
- Keep cover images legible at mobile thumbnail size.

## Jingrui Sports Defaults

- Realistic youth sports education energy.
- Avoid over-glossy stock-photo feeling.
- Use basketball court, training, teamwork, parent trust, or operational dashboard themes when relevant.
- Do not imply specific student identity unless the user provides an approved photo.


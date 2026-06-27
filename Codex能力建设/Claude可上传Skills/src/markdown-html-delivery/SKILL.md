---
name: markdown-html-delivery
description: Convert Markdown or structured text into a polished, browser-ready single-file HTML deliverable with inline CSS. Use when the user asks for HTML交付,浏览器可打开,报告页面,方案页面,Markdown 转 HTML,or shareable business documents.
---

# Markdown HTML Delivery

Use this skill to turn Markdown or structured content into a polished single-file HTML deliverable. This is a Claude desktop-safe version: no local file writes are required unless the runtime offers a file artifact.

## Default Output

Produce:

1. A complete HTML document.
2. Inline CSS only.
3. No external CDN dependencies.
4. Responsive layout for desktop and mobile.
5. Clear print styling if the content is report-like.

## Design Rules

- Keep business pages restrained, readable, and dense enough for decisions.
- Use cards only for repeated items, not for every section.
- Avoid one-hue theme overuse.
- Avoid decorative blobs/orbs.
- Use strong hierarchy: title, summary, sections, tables, callouts.
- Tables must be readable on mobile: wrap or scroll horizontally.
- Use ASCII hyphens in code and technical labels.

## Required Sections for Reports

When the content is a report, plan, checklist, review, or strategy, include:

- Title and subtitle
- Executive summary
- Key findings
- Action list
- Risks
- Validation or evidence
- Next steps

## HTML Skeleton Requirements

- Set `lang="zh-CN"` unless the user asks for English.
- Include `meta viewport`.
- Use semantic tags: `header`, `main`, `section`, `table`, `footer`.
- Keep CSS inside `<style>`.
- Do not include hidden tracking, remote fonts, or external scripts.

## Completion Checklist

Before finalizing, inspect the HTML mentally for:

- Broken tags
- Unescaped special characters inside code blocks
- Tables too wide without overflow handling
- Low color contrast
- Missing mobile behavior
- Sensitive data accidentally included


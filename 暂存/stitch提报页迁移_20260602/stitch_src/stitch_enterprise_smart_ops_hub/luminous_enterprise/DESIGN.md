---
name: Luminous Enterprise
colors:
  surface: '#fbf8fc'
  surface-dim: '#dbd9dc'
  surface-bright: '#fbf8fc'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#f5f3f6'
  surface-container: '#efedf0'
  surface-container-high: '#e9e7eb'
  surface-container-highest: '#e4e2e5'
  on-surface: '#1b1b1e'
  on-surface-variant: '#44474e'
  inverse-surface: '#303033'
  inverse-on-surface: '#f2f0f3'
  outline: '#75777f'
  outline-variant: '#c5c6cf'
  surface-tint: '#4e5e81'
  primary: '#031635'
  on-primary: '#ffffff'
  primary-container: '#1a2b4b'
  on-primary-container: '#8293b8'
  inverse-primary: '#b6c6ef'
  secondary: '#5c5f61'
  on-secondary: '#ffffff'
  secondary-container: '#e0e3e5'
  on-secondary-container: '#626567'
  tertiary: '#231400'
  on-tertiary: '#ffffff'
  tertiary-container: '#3e2700'
  on-tertiary-container: '#b08d5b'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#d8e2ff'
  primary-fixed-dim: '#b6c6ef'
  on-primary-fixed: '#081b3a'
  on-primary-fixed-variant: '#364768'
  secondary-fixed: '#e0e3e5'
  secondary-fixed-dim: '#c4c7c9'
  on-secondary-fixed: '#191c1e'
  on-secondary-fixed-variant: '#444749'
  tertiary-fixed: '#ffddb1'
  tertiary-fixed-dim: '#e8c08a'
  on-tertiary-fixed: '#291800'
  on-tertiary-fixed-variant: '#5d4217'
  background: '#fbf8fc'
  on-background: '#1b1b1e'
  surface-variant: '#e4e2e5'
  success-green: '#10B981'
  warning-amber: '#F59E0B'
  error-red: '#EF4444'
  surface-white: '#FFFFFF'
  border-subtle: '#E2E8F0'
  text-muted: '#64748B'
typography:
  display-metric:
    fontFamily: Inter
    fontSize: 32px
    fontWeight: '700'
    lineHeight: 40px
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: Inter
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
  headline-md:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '600'
    lineHeight: 24px
  body-lg:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  body-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  label-sm:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '500'
    lineHeight: 16px
    letterSpacing: 0.01em
  caption:
    fontFamily: Inter
    fontSize: 11px
    fontWeight: '400'
    lineHeight: 14px
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  container-margin: 2rem
  gutter-md: 1.5rem
  element-gap-sm: 0.5rem
  element-gap-md: 1rem
  section-padding: 1.25rem
---

## Brand & Style

The brand personality is **Reliable, Efficient, and Futuristic**. This design system is engineered for high-stakes operational environments where clarity and data density are paramount. It evokes a sense of "command and control" through a sophisticated, immersive interface that balances technical authority with user-centric approachability.

The visual style is **Modern Enterprise**. It utilizes a "glassmorphism-lite" approach—combining crisp, high-contrast typography with subtle translucent layers and soft depth. This creates a highly organized, layered hierarchy that manages complex information without overwhelming the user. The aesthetic is clean and professional, using whitespace and thin structural lines to define relationships between data points.

## Colors

The palette is anchored by a **Deep Navy Primary** (`#1A2B4B`), providing a stable, professional foundation for navigation and key actions. The background uses a **Subtle Off-White** (`#F8FAFC`) to provide contrast against the **Pure White Surface** containers.

Data visualization and status indicators rely on a refined "traffic light" system: 
- **Success Green** for active connections and positive growth.
- **Warning Amber** for soft alerts and pending validations.
- **Error Red** for critical failures or missing reports.

Depth is achieved through tonal layering rather than heavy shadows, using a very light border (`#E2E8F0`) to define container boundaries on the off-white canvas.

## Typography

This design system uses **Inter** exclusively to ensure maximum legibility across dense data tables and complex dashboards. The scale is designed to prioritize "Data Metrics" (32px Bold) for high-level scanning, while secondary metadata uses smaller, muted captions.

Hierarchy is reinforced through weight and color: titles use the Primary Navy color, while supporting labels and metadata use a Muted Gray. Tracking (letter-spacing) is tightened slightly on large metrics to maintain a "technical" and compact feel.

## Layout & Spacing

The layout follows a **Fluid 12-Column Grid** designed for 1440px+ screens, reflowing into a single column for mobile. 

- **Desktop:** 24px (1.5rem) gutters and 32px (2rem) page margins.
- **Mobile:** Margins reduce to 16px (1rem), and metrics stack vertically.

The spacing rhythm is strictly mathematical, utilizing 4px increments. High-density areas (like data tables) use `element-gap-sm`, while top-level navigation and section headers use `element-gap-md` to allow the layout to breathe.

## Elevation & Depth

Visual hierarchy is conveyed through **Tonal Layering and Glassmorphism-lite**. 

- **Level 0 (Background):** The subtle off-white base layer.
- **Level 1 (Cards/Surfaces):** Pure white backgrounds with a 1px subtle border and a "Soft Ambient" shadow (Y: 2px, Blur: 4px, 4% Opacity).
- **Level 2 (Overlays/Popovers):** Increased backdrop blur (8px-12px) and a more pronounced shadow (Y: 8px, Blur: 16px, 8% Opacity) to denote temporary focus.

Separators should be used sparingly, primarily using whitespace or very thin (`1px`) lines in the border-subtle color.

## Shapes

The design system employs a **Rounded** language to soften the industrial feel of a data-heavy dashboard. 

- **Standard Elements:** Buttons, input fields, and small cards use a **0.5rem (8px)** radius.
- **Large Containers:** Main dashboard widgets and sections use **1rem (16px)** to create a distinct frame.
- **Special Elements:** Status chips and search bars may use **Pill-shaped** (full round) corners to differentiate them from functional inputs.

## Components

### Buttons & Inputs
Buttons feature a solid fill for primary actions and a "ghost" style with subtle borders for secondary actions. Input fields use a white background with a 1px border that shifts to Primary Navy on focus.

### Data Chips
Small, low-contrast capsules used for status tagging (e.g., "Active," "v2.1"). Text inside chips should be uppercase or semibold for clarity at small sizes.

### Metric Cards
The most critical component. They feature a "Headline-lg" label, a "Display-metric" value, and a small "Caption" for period-over-period comparisons.

### Lists & Tables
Rows should have a subtle hover state (`#F1F5F9`) and maintain high vertical alignment. Vertical dividers are avoided; instead, use horizontal alignment and strategic whitespace.

### Alerts
Inline alerts for "Warnings" and "Errors" use a light tinted background of their respective semantic color with a slightly darker text to ensure accessibility.
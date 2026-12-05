---
name: Grid Accord
description: An inspectable energy and EV charging simulation dashboard.
colors:
  canvas: "#f2f5f9"
  surface: "#fff"
  ink: "#162433"
  muted: "#4a5c6d"
  action: "#245ea8"
  action-hover: "#194b89"
  rule: "#cbd5df"
  solar: "#925a10"
  teal: "#147d79"
  error: "#a12218"
typography:
  headline:
    fontFamily: "Source Sans 3 Variable, Source Sans 3, sans-serif"
    fontSize: "32px"
    fontWeight: 650
    lineHeight: 1.2
    letterSpacing: "-0.02em"
  title:
    fontFamily: "Source Sans 3 Variable, Source Sans 3, sans-serif"
    fontSize: "24px"
    fontWeight: 650
    lineHeight: 1.25
  section-title:
    fontFamily: "Source Sans 3 Variable, Source Sans 3, sans-serif"
    fontSize: "20px"
    fontWeight: 600
    lineHeight: 1.3
  body:
    fontFamily: "Source Sans 3 Variable, Source Sans 3, sans-serif"
    fontSize: "18px"
    fontWeight: 400
    lineHeight: 1.5
  table:
    fontFamily: "Source Sans 3 Variable, Source Sans 3, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.35
  label:
    fontFamily: "Source Sans 3 Variable, Source Sans 3, sans-serif"
    fontSize: "14px"
    fontWeight: 400
rounded:
  control: "6px"
  panel: "12px"
spacing:
  space-4: "4px"
  space-6: "6px"
  space-8: "8px"
  space-12: "12px"
  space-16: "16px"
  space-20: "20px"
  space-24: "24px"
  space-28: "28px"
  space-32: "32px"
  space-40: "40px"
  space-48: "48px"
components:
  button-primary:
    backgroundColor: "{colors.action}"
    textColor: "{colors.surface}"
    rounded: "{rounded.control}"
    padding: "10px 20px"
  button-primary-hover:
    backgroundColor: "{colors.action-hover}"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "10px 20px"
  panel:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.panel}"
    padding: "24px"
  select:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "10px 30px 10px 12px"
  tag:
    backgroundColor: "#edf2f7"
    textColor: "{colors.muted}"
    rounded: "{rounded.control}"
    padding: "4px 8px"
---

# Design System: Grid Accord

## Overview

**Creative North Star: "Conventional engineering dashboard"**

The conventional dashboard uses a light grey canvas, white panels and a navy header. Blue identifies actions and grid import, ochre identifies solar and teal identifies EV charging. The presentation prioritises readable measurements, clear controls and visible assumptions.

A single Source Sans 3 family and tabular numerals keep the interface consistent. Panels group related information without shadows; charts, tables and status messages carry the detail. There are no production raster assets.

**Key Characteristics:**
- Light canvas and flat white panels.
- Explicit engineering units and tabular measurements.
- Native controls with visible keyboard focus.

## Colors

### Primary

Action blue marks primary buttons, links, focus outlines, bus connections and the solid grid-import series. The darker action tone is the hover state.

### Secondary

Ochre solar marks solar measurements and the dashed solar series. Teal marks the dotted EV series; a darker teal supports small battery and legend text.

### Neutral

Canvas grey surrounds white panels. Navy provides body text and the header background; muted blue-grey supplies supporting text. Pale rules divide table rows and building columns. Error red is reserved for failed requests, paired with a pale red surface and written explanation.

**The Series Identity Rule.** Preserve the existing grid, solar and EV colour assignments together with their line styles.

## Typography

Source Sans 3 Variable is loaded locally through the font package, with Source Sans 3 and sans-serif fallbacks. All measurements inherit tabular numerals.

The headline role is the page heading; title is the panel heading; section-title introduces subsections. Body copy uses the body role and a maximum width of 75ch. Tables use the table role. Supporting labels, captions, legends and chart axes use the label size. Controls and field labels use semibold text. On narrow screens, the page heading becomes 28px and panel headings become 22px.

## Layout

The main container has a maximum width of 1600px, centred with 40px horizontal padding and 32px top padding. The header uses the same horizontal inset. Primary controls wrap with 20px gaps. The workspace uses a larger results column and a comparison column (1.8fr and at least 340px), separated by 24px. Secondary panels use an equal two-column grid.

At 1100px, the workspace narrows its ratio and comparison padding. At 900px, both grids become one column. At 600px, the header stacks, controls become a single column, horizontal main padding becomes 16px, panels use 20px by 16px padding and building columns become rows. Wide data tables scroll inside their own containers.

The chart plot stays 180px tall while its width follows the panel. Axis and endpoint labels are separate CSS-sized text at 14px; they do not scale with the SVG. The interval range control sits below its legend and drives the selected chart cursor and exact-values row.

## Elevation & Depth

The implemented system has no box shadows. White surfaces against the grey canvas establish grouping; pale contextual fills, thin dividers and the navy header establish hierarchy. Buttons change fill on hover and active states. Their background transition lasts 180ms with ease-out easing. Reduced-motion preference removes transitions and smooth scrolling.

## Shapes

Panels use gently rounded corners from the panel token. Buttons, selects, tags and contextual notices use the smaller control radius. Tables have square cells and thin horizontal rules. The shared bus has a blue bottom edge and short vertical branch connectors.

## Components

### Buttons

Primary actions use blue fills with white semibold text and 10px by 20px padding. Secondary actions use white fills, navy text and a neutral border; their hover and active fills are pale blue. Buttons and selects have a minimum height of 44px. Disabled controls use 0.55 opacity and a not-allowed cursor. Keyboard focus uses a 3px action-blue outline with a 4px offset.

### Inputs / Fields

Native selects retain their platform affordance, with a white surface, blue-grey border and visible label above. Range input uses the action accent and a minimum height of 32px. Do not substitute a custom control without preserving keyboard behaviour and labels.

### Cards / Containers

White panels contain related content with 24px default padding. Comparison panels use slightly tighter horizontal padding. Context notices use a pale blue fill; failure notices use a pale red fill, red border and Retry action. Loading, ready and completion text occupies a reserved status line.

### Chips

The synthetic-network tag is a passive muted label on a pale grey fill with compact padding. It is not an interactive filter.

### Navigation

White text links sit in the navy header beside the wordmark. Hover adds an underline and a pale blue text tone. The header's prototype descriptor disappears below 900px. At 600px the navigation moves below the wordmark. A focus-revealed skip link leads to the main simulation region.

### Data visualisation and tables

Grid import is solid blue, solar is dashed ochre and EV charging is dotted teal. Non-scaling strokes retain their thickness as plot width changes. The selected interval has a dashed navy cursor, a labelled range input and a pale blue exact-values table row. Exact values remain available in a native disclosure. Tables use captions, row headings, thin dividers and unwrapped numeric cells.

## Do's and Don'ts

### Do:
- **Do** retain explicit units beside measurements and in table headings.
- **Do** pair chart colour with solid, dashed or dotted line styles and a text legend.
- **Do** keep labels outside the scaled SVG so chart text remains readable.
- **Do** preserve visible keyboard focus and reduced-motion handling.

### Don't:
- **Don't** use a colour change alone to distinguish chart series.
- **Don't** add decorative shadows to the existing flat panel system.
- **Don't** shrink chart labels with the SVG viewport.

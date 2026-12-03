---
name: avery-design-system
description: Unified design system skill for Avery agent. Covers FigCraft MCP connection, design analysis from reference image, layout patterns, color palette, and component templates. Always ready to use.
---

# Avery Design System

## FigCraft MCP
- Server: figcraft (headless mode, stdio transport)
- Command: /home/kiki/.local/bin/figcraft-cli mcp
- 19 tools available
- Saved design: /home/kiki/OpenBot/Shared/avery-design.figcraft

## Color Palette (from reference image)
- Background: #E4E6E8 (light gray)
- Dark: #141414 (text)
- Secondary text: #636262
- Accent teal: #0B9EA9
- Light cyan: #9FD2D9, #77B7C5, #67A0AF
- Dark navy: #324A51
- Footer: #333740
- Muted: #999B9B

## Layout Patterns
- Hero: horizontal auto-layout, character left + content right
- Features: vertical auto-layout, horizontal card row
- Footer: horizontal, space-between

## Design Tokens
- Corner radius: 12px (buttons), 16px (cards), 24px (illustrations)
- Font: Inter
- Heading: 56px Bold
- Subheading: 20px Regular
- Body: 16px Regular
- Button: 18px SemiBold
- Gap: 24px (cards), 60px (hero), 40px (sections)
- Padding: 32px (cards), 60-80px (sections)

## FigCraft Conventions
- Coordinates: page units, y down, x right
- Auto layout: set layout, gap, padding, sizingH/sizingV
- Colors: #RRGGBB or #RRGGBBAA
- Components: component.create + instance.create

# 06: Design system

## 1. Foundations

| Token group | Values |
|---|---|
| Spacing | {{4px base: …}} |
| Radius | {{…}} |
| Elevation | {{…}} |
| Density | {{comfortable / compact row heights}} |
| Breakpoints | {{…}} |

## 2. Typography

| Role | Font | Size / line | Use |
|---|---|---|---|
| UI | {{…}} | {{…}} | {{…}} |

Formatting rules: {{money, numbers, durations, time, IDs}}

## 3. Colour (light / dark)

| Token | Light | Dark | Use |
|---|---|---|---|
| {{--bg}} | {{#…}} | {{#…}} | {{…}} |

**Contrast verified** with `python3 <skill-dir>/scripts/contrast_check.py --pairs <pairs.txt>`. Every text pair is ≥ 4.5:1 and every UI glyph ≥ 3:1. Icon-only tokens get separate names.

**Semantic scales** (each with a redundant encoding: shape, line style or label): {{status, severity, domain categories}}

## 4. Iconography and motion

{{icon set, key icons; motion tokens; reduced-motion behaviour}}

## 5. Components inventory

| Component | Variants / notes |
|---|---|
| {{Button}} | {{…}} |

## 6. Copy and tone

{{rules}}

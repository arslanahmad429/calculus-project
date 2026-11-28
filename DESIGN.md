# Design direction: Calculus in Motion

Identity: a physics teaching lab. Quiet paper surface, one ink colour, and three
quantity colours that always mean the same thing. The page should feel like a
well printed lab notebook that happens to move.

## Dials
ENERGY 2 / RHYTHM 3 / MOTION 3

## Palette (reason for each)
- Paper `#f3f0e8` and ink `#1a1916`: textbook contrast, calm reading surface.
- Secondary typography tone `#9f3318` (light) / `#f29a76` (dark): warm burnt terracotta complementary accent for italic headline emphasis, chapter numerals, and textbook figure numbers (two-tone editorial typography, WCAG AA verified).
- Position blue `#2447c4`: always s(t) and the water level.
- Velocity green `#0b7a55`: always v(t), forward travel, true instantaneous speed.
- Acceleration vermilion `#b83a18`: always a(t), braking, errors, alarms.
- No gradients, no glow, no tinted card backgrounds. Flat fills and hairline rules only.
  Translucent fills appear only where an area under a curve must be read.

## Type
- Instrument Serif (Regular + Italic) for two-tone chapter titles: textbook voice with italic terracotta emphasis.
- Instrument Sans for interface text.
- IBM Plex Mono for numbers, figure indices, and code: tabular figures read like instruments.

## Layout
- Left rail with four numbered chapters. No hero, no eyebrow labels, no capsule badges.
- Each chapter is composed differently around one large stage, because the four
  ideas need different evidence: checklist, gauge, tangent lines, filling area.

## Motion (purpose for each)
- Every moving value is damped toward its target, so needles, water and the car
  have weight instead of snapping.
- Curves draw in once when a chapter opens, to show direction of time.
- Chapter change uses a single clip wipe through the View Transitions API.
- The car pitches under acceleration and braking, because acceleration is the point.
- All non-essential motion stops under prefers-reduced-motion.

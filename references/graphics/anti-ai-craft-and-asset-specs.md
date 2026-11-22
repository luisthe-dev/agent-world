> [!IMPORTANT]
> **MANDATORY DIRECTIVE: ANTI-AI CRAFTSMANSHIP, NEGATIVE SPACE & VECTOR PURITY**
> 1. **Complete Assimilation:** Read this technical reference before generating visual assets, authoring SVG graphics, or formulating image generation prompts.
> 2. **Anti-Crowded Rule:** Maintain at least 40%–50% uninterrupted negative space on every canvas. Avoid visual clutter, competing focal points, and chaotic particle clouds.

# Anti-AI Graphic Craft, Negative Space Rules & Asset Generation Pipelines

---

## 1. The Anti-AI Aesthetic Filter (Strict Negative Rules)

AI-generated imagery often suffers from recognizable synthetic artifacts that instantly degrade brand credibility. The Graphics Designer Agent must enforce this strict filter:

```
┌──────────────────────────────────────┬──────────────────────────────────────┐
│ FORBIDDEN AI TELLS & CLICHÉS         │ CRAFTED HUMAN ALTERNATIVE            │
├──────────────────────────────────────┼──────────────────────────────────────┤
│ Synthetic airbrushed plastic skin    │ High-contrast monochrome photography │
│ Glowing cyan/magenta neon orbs       │ Subtle, physical drop-shadows & glass│
│ Generic 3D pastel clay characters    │ Minimalist vector glyphs & line art  │
│ Floating random geometric shards     │ Clean architectural grid lines       │
│ Uncanny distorted hands/text/teeth   │ Real rendered SVG typography         │
│ Over-saturated fluorescent gradients │ Restrained OKLCH or monochromatic hue│
│ Cluttered "everything-in-one" scene  │ 40%–50% clear negative space         │
└──────────────────────────────────────┴──────────────────────────────────────┘
```

---

## 2. The Negative Space & Anti-Crowded Mandate

Visual sophistication is defined by what you leave out:
1. **The 50% Rule:**
   - At least 40% to 50% of the entire pixel area must remain completely free of text, icons, badges, or illustrations.
   - Whitespace (or dark charcoal canvas) acts as the spotlight that makes the core message unmissable.
2. **Single Focal Point Hierarchy:**
   - **Level 1 (Focal Anchor, 60% visual attention):** One single dominant graphic or massive headline (e.g. `$10M+ Escrow Volume` or an architectural vault illustration).
   - **Level 2 (Support Detail, 30% visual attention):** 1–2 lines of crisp subtext clarifying the value proposition.
   - **Level 3 (Action / Signature, 10% visual attention):** Brand monogram/logo + micro-label or primary button.
3. **Ban Card Fatigue & Nested Boxes:**
   - Avoid putting cards inside boxes inside frames with multiple colored pill badges. Use clean whitespace separation instead of multiple border dividers.

---

## 3. Agency-Tier Typographic Hierarchy

1. **Approved Display & Body Font Pairings:**
   - **Option A (Ultra-Modern Tech):** Display: `Geist` (Bold 700) + Body: `Geist Mono` (Regular 400).
   - **Option B (Editorial Elegance):** Display: `PP Editorial New` or `Playfair Display` + Body: `Plus Jakarta Sans`.
   - **Option C (High-Craft Industrial):** Display: `Clash Display` + Body: `Inter` / `Cabinet Grotesk`.
2. **Micro-Typography Details:**
   - **Micro-Kickers:** `uppercase tracking-[0.2em] text-[11px] font-semibold text-muted-foreground`.
   - **Hero Headlines:** Tight letter tracking (`tracking-tight` or `-0.03em`), line height $1.05\text{--}1.15\times$ font size. Never let headlines wrap awkwardly with orphan words.
   - **Tabular Numerals:** Always set `font-variant-numeric: tabular-nums` on numbers, prices, and stats to prevent uneven text jitter.

---

## 4. Code-to-Asset Generation Pipelines

### A. Pure SVG Vector Graphics (Zero Pixelation)
Deliver vector illustrations as clean, responsive SVG code with CSS custom properties:
```xml
<svg viewBox="0 0 1080 1350" width="1080" height="1350" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="softGlow" cx="50%" cy="30%" r="60%">
      <stop offset="0%" stop-color="#1E293B" stop-opacity="0.8" />
      <stop offset="100%" stop-color="#0B0F17" stop-opacity="1" />
    </radialGradient>
  </defs>
  <!-- Background with 50% clean dark space -->
  <rect width="1080" height="1350" fill="url(#softGlow)" />
  <!-- Crisp architectural grid lines -->
  <line x1="80" y1="120" x2="1000" y2="120" stroke="#334155" stroke-width="1" stroke-dasharray="4 4" />
  <!-- Typography & Assets -->
</svg>
```

### B. HTML/CSS Satori Image Rendering (`@vercel/og`)
Render programmatic, high-DPI social preview banners using Flexbox HTML/CSS:
- Use standard flexbox layouts.
- Load local Google/Custom TTF/WOFF fonts for crisp rendering.
- Export as lossless PNG using headless Playwright or Puppeteer.

### C. In-Conversation Scoped Prompts & Local Render Pipeline (Zero External Generators)
Rather than delegating to external image APIs, all visual creation is kept in-conversation and strictly scoped to the project:
1. **Scope-Faced Prompt Formulation:**
   - Prompts must be explicitly grounded in the active project's domain models and visual tokens (e.g. the product’s salary pacing cards, 3-bucket balances, verified badge pills).
   - Structure prompts to output clean SVG code, HTML/CSS Satori markup, or standalone preview files directly in `<ProjectRoot>/assets/` or `<ProjectRoot>/screens/`.
2. **Local Headless Capture via Playwright/Browser:**
   - Write the semantic HTML/CSS banner to a local file (`assets/<banner-slug>.html`).
   - Use `playwright-skill` or `agent-browser` to capture a pixel-perfect 2x high-DPI `.png` screenshot at the exact target dimensions with zero external network dependencies.
3. **Generative UI Previews:**
   - Use `generative_ui` to render interactive banner previews inline in the conversation chat so the founder can inspect, iterate, and verify visual hierarchy instantly.

---

## 5. UI-to-Graphics Design Rules (Translating Modern UI Craft to Visual Assets)

To eliminate AI-centric tropes and crowded canvases, translate modern UI/UX design discipline directly into graphic and marketing assets:

### A. The 60-30-10 Canvas Spatial Balance
1. **60% Neutral Ground Canvas:** Clean matte background (pristine paper `#F8FAFC` or deep obsidian `#0B0F17`) with generous margins ($\ge 64\text{px}$ on 1080px assets). Zero particle clouds, neon fog, or floating decorative debris.
2. **30% Structural Focus Element (Maximum ONE Focal Anchor):**
   - Anchor the graphic around a single, high-craft subject: a tactile product UI card, a single compelling data visualization, or an architectural typography lockup.
   - Never tile 4–5 equal elements or multi-card sticker packs that overwhelm the viewer.
3. **10% Intentional Accent Signals:**
   - Reserve high-chroma colors strictly for the core metric, status badge, or primary CTA button.

### B. Tactile Micro-UI vs. Abstract AI Art
- **Show Real Product Craft:** When representing a software feature, render an authentic, tactile micro-UI component (e.g. a crisp 3-bucket wallet balance card, an invoice receipt card, a sleek toggle row, or a terminal code block) rather than a cartoonish AI robot, glowing holographic globe, or generic 3D human.
- **Concentric Geometry & 1px Hairlines:**
  - Apply the concentric radius formula: outer card radius = inner element radius + padding.
  - Use 1px subtle hairline borders (`rgba(255,255,255,0.08)` on dark canvases or `rgba(0,0,0,0.06)` on light canvases) to create physical crispness without harsh separation.
  - Replace heavy AI drop-shadows with layered, low-opacity ambient diffusion shadows.

### C. Clean Typographic Hierarchy & Restraint
- **Tight Display Tracking:** Headings must feature tight letter-spacing (`-0.02em` to `-0.03em`) with strict line-height restraint ($1.1\text{--}1.2\times$).
- **Tabular Figures for Metrics:** Always format numbers, stats, and prices using `tabular-nums` so numbers align with mathematical precision.
- **Zero Decorative Noise:** Ban artificial lens flares, starbursts, faux grunge textures, and AI-generated decorative squiggles.

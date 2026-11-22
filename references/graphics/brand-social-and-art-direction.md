> [!IMPORTANT]
> **MANDATORY DIRECTIVE: BRAND SYSTEM DISCIPLINE, SOCIAL SPECS & CAROUSEL ARCHITECTURE**
> 1. **Complete Assimilation:** Read this technical reference before designing social media visual assets, brand identity boards, or promotional banners.
> 2. **Multi-Format Strictness:** Adhere to platform dimensions, aspect ratios, and safe zones. Never place critical typography or logos near feed clipping edges.

# Brand Identity, Social Media Graphics & Art Direction Systems

---

## 1. Brand Identity Systems (`brandkit` & `brand-guidelines`)

Every brand visual asset must derive from an intentional, cohesive design system rather than improvised graphics:

```
Brand Visual DNA (Tactile UI-Derived Minimalism)/
├── Outer Canvas: 60% dominant neutral ground (pristine paper #F8FAFC or deep obsidian #0B0F17)
├── Negative Space: Minimum 40%–50% uninterrupted breathing room; zero floating particle clutter
├── Focal Element: 30% structural focus accent for max ONE hero card or tactile micro-UI component
├── Accent Trigger: 10% high-contrast intentional semantic accent (Emerald, Electric Indigo, Signal Amber)
├── Grid & Hairlines: Concentric geometry, 1px subtle hairline borders, 48px–96px generous outer margins
└── Typographic Voice: Single display family (-0.02em tracking) paired with surgical geometric sans + tabular-nums
```

---

## 2. Social Media Graphic Formats & Dimension Specifications

| Platform | Format / Placement | Dimensions (px) | Aspect Ratio | Safe Zone & Layout Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Instagram / LinkedIn** | Portrait Feed Post | **1080 × 1350** | **4:5** | **Optimal feed format:** captures 25% more screen height than square. Keep content within 1080×1080 center square for profile grid cropping. |
| **Instagram / LinkedIn** | Square Post | 1080 × 1080 | 1:1 | Universal fallback. Minimum 64px padding around all borders. |
| **Twitter / X** | Landscape Post / Summary Card | 1200 × 675 | 16:9 | High-click preview card. Center typography to avoid feed preview cropping. |
| **Stories / Reels / Shorts** | Vertical Video / Graphic | 1080 × 1920 | 9:16 | **Safe Zone:** Keep critical text and CTAs within the vertical center 1080×1420px. Top 250px and bottom 250px are covered by platform UI overlays. |
| **Open Graph (OG) Card** | Twitter / Slack Preview | 1200 × 630 | 1.91:1 | Brand logo top-left, punchy headline center-left, visual accent right. |
| **YouTube** | Thumbnail | 1280 × 720 | 16:9 | Bottom-right 180×60px reserved for timestamp overlay. Never place critical text there. |
| **Display Ads (GDN)** | Medium Rectangle | 300 × 250 | 6:5 | High CTR ad unit. Single headline, single benefit, prominent button. |
| **Display Ads (GDN)** | Large Mobile Banner | 320 × 100 | 16:5 | Ultra-compact mobile hero. Single line hook + micro-CTA. |

---

## 3. The 7-Slide High-Engagement Carousel Framework

For LinkedIn and Instagram multi-slide educational carousels (`social-media-carousel`), use this battle-tested narrative structure:

```
[Slide 1: The Hook]
  ├── Massive contrast headline (64px–80px bold)
  ├── Subtitle specifying target audience (e.g., "For Senior Engineers & Founders")
  └── Subtle swipe affordance ("Swipe →" or micro-arrow)

[Slide 2: The Core Friction]
  ├── Expose the common failure or broken conventional wisdom
  └── Concrete metric or visual before/after contrast

[Slide 3: The Framework Introduction]
  ├── Introduce the 3-part or 5-tier solution architecture
  └── Clean diagram, flow, or visual hierarchy

[Slide 4 & 5: Deep Dive Execution]
  ├── Step-by-step breakdown with actionable code/design snippets
  └── High negative space, single key insight per slide

[Slide 6: The Immediate Action]
  ├── Checklist of what to implement today
  └── Elimination of edge cases or risks

[Slide 7: The Retention Anchor]
  ├── 1-sentence recap of the core principle
  └── Clear call to action: "Save this post for your next sprint" + author avatar/handle
```

---

## 4. Banner Safe Zones & Grid Alignment (`banner-design`)

1. **The Rule of Thirds & Dominant Focal Point:**
   - Anchor the dominant visual (illustration, metric card, or product screenshot) along the right vertical third.
   - Anchor the primary headline and CTA in the left two-thirds.
2. **Padding & Breathing Room:**
   - Outer bounding box margin: $\ge 48\text{px}$ on 1080px assets; $\ge 64\text{px}$ on 1200px+ assets.
   - Never allow text or logos to touch or crowd canvas borders.

# Deep Systems Reference: Frontend Architecture, Component Decomposition & Theme Tokens

This guide establishes the non-negotiable systems engineering standards for modular component architecture, thin view orchestrators, centralized CSS custom properties (theme tokens), custom CSS fallback discipline, and 100% design fidelity.

---

## 1. Modular Component Decomposition & File-Length Ceilings

### A. The Monolithic Anti-Pattern
Large, 500+ line single-file components create cognitive overload, brittle regression surfaces, difficult code reviews, and poor bundle code-splitting.
Every client-side interface must be broken down into small, highly focused, single-responsibility units.

### B. The 3-Tier Component Hierarchy
```
[Route / View Orchestrator]        (page.tsx / View.vue / Screen.svelte)  <= 80-150 lines
          │
          ├── [Feature Sections]   (src/components/features/<domain>/)     <= 150-200 lines
          │         │
          │         ├── [Cards & Tables]
          │         └── [Forms & Filters]
          │
          ├── [Standalone Modals]  (src/components/modals/)               <= 150-200 lines
          │
          └── [Atomic Primitives]  (src/components/ui/ - Buttons, Badges) <= 50-100 lines
```

### C. File-Length Hard Ceilings
1. **View / Page Orchestrators ($\le 80\text{--}150$ lines):**
   - Responsible strictly for data fetching orchestration, reading URL route parameters, passing props down to section components, and handling top-level layout composition.
   - **Prohibited:** Inline SVG paths, complex business calculations, 100-line table templates, or inline modal dialogs inside page orchestrators.
2. **Feature Components ($\le 150\text{--}200$ lines, absolute ceiling $250$ lines):**
   - Represents a cohesive business unit (e.g. `PayoutScheduleTable.tsx`, `WalletBalanceCard.tsx`, `KycVerificationForm.tsx`).
   - If a component exceeds 200 lines, immediately decompose its sub-elements (e.g. split `TableFilters`, `TableRowActions`, and `TablePagination` into separate files).
3. **Standalone Modals & Dialogs:**
   - Every dialog, sheet, drawer, and confirmation modal MUST reside in its own dedicated file under `src/components/modals/`.
   - Modals must expose a strongly typed prop interface:
     ```typescript
     export interface CreateScheduleModalProps {
       isOpen: boolean;
       onClose: () => void;
       onSuccess: (schedule: PayoutSchedule) => void;
       initialWalletId?: string;
     }
     ```
   - Never embed modal markup directly into table row cells or view bodies.

---

## 2. Centralized Theme Configuration in Global CSS

### A. CSS Custom Properties as the Single Source of Truth
Theme tokens must never be hardcoded into arbitrary utility classes or inline style tags. All core colors, typography families, and radius scales must be anchored in Global CSS (`globals.css` or `theme.css`) using CSS Custom Properties:

```css
/* src/styles/globals.css */
:root {
  /* Brand Core Tokens */
  --primary: #10b981;
  --primary-foreground: #ffffff;
  --primary-hover: #059669;
  --primary-muted: rgba(16, 185, 129, 0.12);

  /* Surfaces & Backgrounds */
  --background: #f8fafc;
  --foreground: #0f172a;
  --card: #ffffff;
  --card-foreground: #0f172a;
  --card-border: #e2e8f0;

  /* Accent & Status Tokens */
  --accent: #f59e0b;
  --accent-foreground: #ffffff;
  --success: #10b981;
  --warning: #f59e0b;
  --destructive: #ef4444;

  /* Typography Scales */
  --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  --font-display: 'Plus Jakarta Sans', var(--font-sans);
  --font-mono: 'JetBrains Mono', monospace;

  /* Layout Radii */
  --radius-sm: 0.375rem;
  --radius-md: 0.5rem;
  --radius-lg: 0.75rem;
  --radius-xl: 1rem;
}

.dark {
  --background: #090d16;
  --foreground: #f8fafc;
  --card: #111827;
  --card-foreground: #f8fafc;
  --card-border: #1f2937;
  --primary-muted: rgba(16, 185, 129, 0.2);
}
```

### B. Binding Theme Tokens to Frameworks
When using Tailwind CSS or UI toolkits, bind the CSS custom properties directly so that switching theme tokens in `globals.css` updates all components instantly:
```javascript
// tailwind.config.js or @theme block
module.exports = {
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: 'var(--primary)',
          foreground: 'var(--primary-foreground)',
          hover: 'var(--primary-hover)',
          muted: 'var(--primary-muted)',
        },
        card: {
          DEFAULT: 'var(--card)',
          foreground: 'var(--card-foreground)',
          border: 'var(--card-border)',
        }
      },
      fontFamily: {
        sans: ['var(--font-sans)'],
        display: ['var(--font-display)'],
        mono: ['var(--font-mono)'],
      }
    }
  }
}
```

---

## 3. Framework-First Styling, Zero Inline Styling & Reusable Style Sheets Discipline

When converting designs to code, styling must follow proper frameworks (Tailwind CSS, design system tokens, CSS custom properties).

### A. Absolute Ban on Inline Styling
- **Zero Inline Styles:** Developers must **NEVER use inline styling** (`style={{ ... }}` in JSX / `style="..."` in HTML) for layout, positioning, typography, colors, or visual effects.
- **Why Inline Styling is Prohibited:** Inline styles bypass design tokens, prevent responsive breakpoint overrides, break Content Security Policy (CSP) hashes, cannot be reused, and create unmaintainable visual drift.

### B. Reusable Style Sheets Fallback (When Framework Utilities Don't Suffice)
If custom styling is genuinely required (if!) because designs cannot be achieved through utility classes or component library primitives:
1. **Style Sheets Must Be Utilized:** Custom styles must be declared in shared style sheets (`globals.css` or shared design system CSS modules).
2. **Never Inline:** Custom CSS must never be injected as inline style attributes.
3. **Never Tied to One Component or Page:** Custom styling must never be written as ad-hoc, isolated single-component hacks (e.g. `.dashboard-page-card-override-3`).
4. **Must Be Reusable Across Components:** All custom styles must be structured as reusable, semantic design-system classes that any component across the application can leverage:
   ```css
   /* Reusable Design-System Utility Classes in src/styles/globals.css */
   .mesh-gradient-surface {
     background:
       radial-gradient(at 0% 0%, var(--primary-muted) 0px, transparent 50%),
       radial-gradient(at 100% 100%, rgba(245, 158, 11, 0.12) 0px, transparent 50%),
       radial-gradient(at 50% 50%, rgba(14, 165, 233, 0.08) 0px, transparent 50%);
   }

   .glass-blur-card {
     background: rgba(255, 255, 255, 0.75);
     backdrop-filter: blur(12px);
     -webkit-backdrop-filter: blur(12px);
     border: 1px solid var(--card-border);
   }

   .dark .glass-blur-card {
     background: rgba(17, 24, 39, 0.75);
   }

   .tactile-press-scale {
     transition: transform 180ms cubic-bezier(0.16, 1, 0.3, 1), box-shadow 180ms ease;
   }
   .tactile-press-scale:hover {
     transform: translateY(-2px);
     box-shadow: 0 12px 24px -10px rgba(0, 0, 0, 0.08);
   }
   .tactile-press-scale:active {
     transform: translateY(0);
   }
   ```

---

## 4. Design Fidelity, Layout Preservation & Asset Harmonization

### A. Non-Negotiable Layout Preservation Invariant
- **Layout Must NOT Be Changed:** The layout of the design must **NOT be changed unless explicitly stated by the user**.
- **Frozen Layout Architecture:**
  - If the design in `screens/<ScreenName>/` displays 3 columns, it must stay 3 columns.
  - If a metric card is placed on the left and a chart on the right, they must stay on the left and right.
  - Flex directions, grid templates, section sequences, and spatial hierarchies established in `code.html` and `screen.png` are frozen and non-negotiable.
  - Developers are strictly forbidden from reorganizing layouts, changing section orders, or collapsing multi-column structures into arbitrary single columns for convenience.

### B. The `screens/` Single Source of Truth
When implementing screens:
- Inspect `<ProjectRoot>/screens/<ScreenName>/` containing:
  - `code.html`: Visual HTML/CSS implementation reference.
  - `screen.png`: Visual design reference.
  - `DESIGN.md`: Typography, color palette, and component breakdown notes.
- **Rules:**
  - Preserve the exact layout structure, grid templates, and spatial flow.
  - Preserve the exact font families and weights.
  - Preserve exact padding, margins, and card borders.
  - Copy and render the exact marketing headlines and microcopy from `code.html`.
  - **Authentic Marketing & Legal Copywriting (Verified Pre-Dev):** Static and marketing pages must strictly preserve their exact copywriting from `code.html` and `DESIGN.md`, **especially legal pages** (Terms of Service, Privacy Policy, NDPA 2023 / GDPR Compliance, Cookie Policies, Dispute Disclosures, and FCCPC fee transparency). Preserve exact approved copy; check its project approval record and current evidence before treating legal disclosures as verified. A design file alone does not establish approval. Flag missing approval or conflicting claims to the responsible owner and continue independent work without inventing approval or silently rewriting the disclosure. Never summarize, rewrite, or replace verified copy with generic filler or "Lorem Ipsum".
  - Zero "Lorem Ipsum", zero generic placeholder copy.

### C. Tactile Spring Motion & Zero Layout Shift (CLS = 0)
1. **Zero Cumulative Layout Shift:**
   - Always allocate exact aspect-ratio or dimension placeholders for images, charts, and asynchronous data cards.
   - Render skeleton loaders that match the exact height and width of the target loaded state.
2. **Tactile Spring Physics:**
   - Buttons, cards, and interactive pills must feature smooth hover/active state feedback using reusable `.tactile-press-scale` classes.

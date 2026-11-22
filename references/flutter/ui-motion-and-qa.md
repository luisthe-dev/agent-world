> [!IMPORTANT]
> **MANDATORY DIRECTIVE: CRAFTSMANSHIP, MODULARITY & PERFORMANCE HYGIENE**
> 1. **Complete Assimilation:** Read this technical reference before authoring Flutter UI widgets, designing animations, or structuring automated test suites.
> 2. **File-Length Ceilings:** Screens must not exceed 150 lines. Components target 150–200 lines (250 lines absolute maximum). Extract sub-widgets and modals into dedicated files.

# Flutter UI, Motion, Accessibility & QA Engineering

---

## 1. Component-First Layout & Standalone Modals

1. **Screen Modularization:**
   - Every top-level screen in `presentation/screens/` acts purely as an orchestrator, assembling modular widgets.
   - Extract recurring UI patterns (stat cards, list items, badge pills, search bars) into `presentation/widgets/` or `common_widgets/`.
2. **Standalone Bottom Sheets & Dialogs:**
   - Never define modal dialogs or bottom sheets inline inside screen `build()` methods.
   - Place each modal in `presentation/modals/<feature>_<action>_bottom_sheet.dart` as a standalone `StatelessWidget` or `ConsumerWidget`.
   - Expose a static `show(BuildContext context)` helper method on the modal class for clean invocation.

```dart
class TransferConfirmationBottomSheet extends ConsumerWidget {
  const TransferConfirmationBottomSheet({super.key, required this.request});
  final TransferRequest request;

  static Future<bool?> show(BuildContext context, {required TransferRequest request}) {
    return showModalBottomSheet<bool>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (_) => TransferConfirmationBottomSheet(request: request),
    );
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    // Modular content constrained to < 180 lines
    return Container(
      decoration: const BoxDecoration(
        color: AppColors.surface,
        borderRadius: BorderRadius.vertical(top: Radius.circular(24)),
      ),
      padding: EdgeInsets.only(
        left: 20, right: 20, top: 24,
        bottom: MediaQuery.paddingOf(context).bottom + 20,
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          const DragHandle(),
          const SizedBox(height: 16),
          // Sub-widgets
        ],
      ),
    );
  }
}
```

---

## 2. Screens Folder First & Autonomous Design Drafting Protocol

1. **Source of Truth (`screens/`):**
   - Check `<ProjectRoot>/screens/` before building any UI. If screen designs, mockups, or HTML exports exist, replicate them pixel-faithfully.
2. **Missing Screen Autonomous Drafting:**
   - When a requested screen does not exist in `screens/`, activate the 7-pillar design drafting protocol:
     - **Pillar 1: Design Tokens:** Use semantic tokens from `AppColors` and `AppTypography`. Never hardcode raw hex values (`#10B981`) or pixel font sizes in widget trees.
     - **Pillar 2: Layout Rhythms:** Follow standard 4dp/8dp spacing increments (`8, 12, 16, 24, 32, 48`).
     - **Pillar 3: Visual Polish & Micro-interactions:** Add tactile spring animations on tap and subtle haptic feedback (`HapticFeedback.selectionClick()`).
     - **Pillar 4: Zero AI-Slop Copy:** Ensure all labels, helper texts, and empty states reflect authentic human domain language.
     - **Pillar 5: Zero Test Credentials:** Never display demo/fill buttons or placeholder test passwords on the mobile screen.

---

## 3. High-Craft Motion & Haptic Physics

- **Curves & Durations:** Use `Curves.easeInOutCubic` or `Curves.easeOutBack` with durations between 200ms and 350ms. Never use harsh linear jumps.
- **Micro-tactile Feedback:**
  - Standard button tap: `HapticFeedback.lightImpact()`
  - Critical confirmation (e.g. biometric pass, payment sent): `HapticFeedback.mediumImpact()`
  - Form validation failure: `HapticFeedback.heavyImpact()`
- **Scroll Jank Elimination:**
  - Wrap complex animating widgets in `RepaintBoundary` to isolate paint regions.
  - Const constructors on all immutable subtrees (`const SizedBox(height: 16)`).
  - Use `ListView.builder` or `SliverList.builder` for virtualized infinite lists with proper item keys.

---

## 4. Accessibility (a11y) & WCAG 2.1 AA Compliance

1. **Semantic Announcements:**
   - Wrap icon-only buttons or custom gestures in `Semantics(button: true, label: 'Close dialog', child: ...)`
   - Set `excludeFromSemantics: true` on purely decorative background graphics.
2. **Touch Targets & Contrast:**
   - All interactive touch targets must meet the minimum $48\times 48\text{dp}$ touch bounding box.
   - Maintain minimum 4.5:1 contrast for normal body text and 3:1 for large display headers against background surfaces.
3. **Dynamic Font Scaling:**
   - Use `MediaQuery.textScalerOf(context)` or flexible layouts (`FittedBox`, `Expanded`) so widgets do not overflow (`RenderFlex overflowed`) when users enable large system accessibility fonts.

---

## 5. Automated Testing Suite & QA Discipline

```
test/
├── unit/                       # Pure logic, models, repositories (Mocktail/Mockito)
├── widget/                     # Isolated component rendering & interaction tests
└── integration_test/           # End-to-end device flows with real or sandbox backend
```

### Widget Test Pattern (`test/widget/transfer_button_test.dart`)
```dart
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter/material.dart';

void main() {
  testWidgets('TransferButton renders loading indicator when isLoading is true', (tester) async {
    await tester.pumpWidget(
      const MaterialApp(
        home: Scaffold(
          body: PrimaryButton(
            label: 'Send Funds',
            isLoading: true,
            onPressed: null,
          ),
        ),
      ),
    );

    expect(find.byType(CircularProgressIndicator), findsOneWidget);
    expect(find.text('Send Funds'), findsNothing);
  });
}
```

### Absolute Rules for QA:
- **Production Credential Hygiene:** Isolated test fixtures may supply login credentials in authorized non-production UI tests. Production widgets must not contain credential hints or demo-fill controls; keep credentials out of captured artifacts.
- **Zero Skipped Broken Tests:** Never commit `.skip()` annotations on failed tests.
- **Static Analysis Zero Tolerance:** Run `dart analyze` with zero warnings or lints before completing development sprints.

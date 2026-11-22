> [!IMPORTANT]
> **MANDATORY DIRECTIVE: HIGH-CRAFT MOBILE UX, REANIMATED MOTION & COMPONENT MODULARITY**
> 1. **Complete Assimilation:** Read this technical reference before building React Native views, styling with NativeWind, or configuring automated tests.
> 2. **File-Length Limits:** Route screens must not exceed 150 lines. Components target 150–200 lines (250 lines max). Extract sub-components and modals into dedicated files.

# React Native & Expo UI, Motion, Accessibility & QA Engineering

---

## 1. Component-First Layout & Standalone Modals

1. **NativeWind & Design Tokens:**
   - Use semantic Tailwind classes mapped to `tailwind.config.js` design tokens (`bg-background`, `text-foreground`, `border-border`, `bg-primary`).
   - Never hardcode raw hex values (`#1E293B`) or arbitrary magic paddings in JSX props.
2. **Dedicated Modal Routes (`app/(modals)/`):**
   - Configure modals in Expo Router using stack presentation:
     ```tsx
     <Stack.Screen
       name="(modals)/transfer-confirm"
       options={{
         presentation: 'modal',
         headerShown: false,
         sheetGrabberVisible: true,
         sheetCornerRadius: 24,
       }}
     />
     ```
   - For bottom sheets inside screens, use `@gorhom/bottom-sheet` encapsulated in `src/components/modals/<ModalName>.tsx`.
3. **Screen Deconstruction:**
   - Keep `app/(tabs)/index.tsx` clean ($< 120$ lines), delegating rendering to modular cards and list sections in `src/features/<feature>/components/`.

---

## 2. Screens Folder First & Autonomous Design Drafting Protocol

1. **Source of Truth (`screens/`):**
   - Check `<ProjectRoot>/screens/` before implementing any UI. Replicate existing mockups and layout structures faithfully.
2. **Missing Screen Autonomous Drafting:**
   - When a screen is missing, invoke the 7-pillar Design Drafting Protocol:
     - **Pillar 1: System Tokens:** Use unified typography (`text-xs`, `text-sm`, `text-base`, `text-xl`, `text-2xl`), semantic colors, and border radiuses.
     - **Pillar 2: Layout Rhythms:** 8pt spatial grid (`p-4`, `p-6`, `gap-3`, `gap-4`).
     - **Pillar 3: Micro-interactions:** Press states using `active:scale-[0.98]` and Reanimated spring physics.
     - **Pillar 4: Zero AI Slop:** Authentic, direct copy.
     - **Pillar 5: Zero Test Credentials:** Never display demo credentials or quick-fill buttons on mobile screens.

---

## 3. High-Performance Motion (Reanimated) & Zero Jank

1. **Fluid Springs over Linear Jumps:**
   ```typescript
   import Animated, { useSharedValue, useAnimatedStyle, withSpring } from 'react-native-reanimated';

   const scale = useSharedValue(1);

   const animatedStyle = useAnimatedStyle(() => ({
     transform: [{ scale: scale.value }],
   }));

   const handlePressIn = () => {
     scale.value = withSpring(0.96, { damping: 15, stiffness: 300 });
   };
   const handlePressOut = () => {
     scale.value = withSpring(1, { damping: 15, stiffness: 300 });
   };
   ```
2. **FlashList for Virtualized 60 FPS Lists:**
   - Replace standard `FlatList` with `@shopify/flash-list` for lists exceeding 15 items.
   - Specify accurate `estimatedItemSize` to prevent layout re-computation and scroll stutter.
3. **Fast Image Rendering:**
   - Use `expo-image` with content-fit and disk caching; avoid standard React Native `<Image>` for network assets.

---

## 4. Accessibility (a11y) & WCAG 2.1 AA Compliance

1. **Accessibility Props on Touchables:**
   ```tsx
   <Pressable
     accessible={true}
     accessibilityRole="button"
     accessibilityLabel="Transfer funds to recipient"
     accessibilityHint="Opens the transfer confirmation modal"
     className="min-h-[48px] min-w-[48px] items-center justify-center rounded-xl bg-primary"
   >
     <Text className="text-primary-foreground font-semibold">Confirm</Text>
   </Pressable>
   ```
2. **Minimum Touch Target:** Enforce $\ge 48\times 48$ points on all interactive elements.
3. **Screen Reader Live Regions:** Use `accessibilityLiveRegion="polite"` on dynamic alert badges or wallet balance reveals.

---

## 5. Automated Testing & QA Standards

```
__tests__/
├── unit/                       # Logic, hooks, formatters (Vitest / Jest)
├── component/                  # React Native Testing Library (@testing-library/react-native)
└── e2e/                        # Maestro / Detox user journey flows
```

### Component Test Example (`__tests__/component/TransferButton.test.tsx`)
```tsx
import { render, screen, fireEvent } from '@testing-library/react-native';
import { TransferButton } from '../../src/features/wallet/components/TransferButton';

test('triggers onConfirm when pressed and not loading', () => {
  const onConfirm = jest.fn();
  render(<TransferButton isLoading={false} onConfirm={onConfirm} />);

  fireEvent.press(screen.getByRole('button', { name: /transfer funds/i }));
  expect(onConfirm).toHaveBeenCalledTimes(1);
});
```

### Production QA Guardrails:
- **Zero UI Test Credentials:** Absolute prohibition on pre-filling credentials or demo badges.
- **Zero Skipped Tests:** Never bypass failing tests in test suites.
- **Zero Console Errors:** Eliminate all `YellowBox` or uncaught warning logs.

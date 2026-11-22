> [!IMPORTANT]
> **MANDATORY DIRECTIVE: EXPO ROUTER, MODULAR STATE & OFFLINE ARCHITECTURE**
> 1. **Complete Assimilation:** Read this technical reference before authoring Expo routes, Zustand state stores, or native device integrations.
> 2. **Types & Interfaces Separation:** Data contracts, Zod schemas, and TypeScript interfaces must reside in dedicated `types/` or `contracts/` folders, separate from UI components and TanStack Query fetchers.

# React Native & Expo Architecture, State Management & Offline Resilience

---

## 1. Directory Structure (Expo Router + Feature-Sliced Slices)

```
app/                          # File-based typed routing (Expo Router)
├── (auth)/                   # Authentication route group (sign-in, register, forgot-password)
├── (tabs)/                   # Primary bottom tab navigation (dashboard, wallet, activity)
├── (modals)/                 # Standalone stack modal routes (presentation: 'modal')
│   ├── transfer-confirm.tsx  # Max 150 lines
│   └── filter-sheet.tsx
├── _layout.tsx               # Root layout, ThemeProvider, QueryClientProvider
└── +not-found.tsx
src/
├── components/               # Global design system components (buttons, inputs, cards)
│   ├── ui/
│   └── modals/               # Bottom sheet and modal components (< 200 lines)
├── constants/                # Colors, typography, spacing tokens, API endpoints
├── features/<feature>/       # Domain slices (e.g. auth, wallet, transactions)
│   ├── api/                  # TanStack Query hooks, Axios/Fetch instances
│   ├── components/           # Feature-specific sub-widgets
│   ├── hooks/                # Domain-specific business hooks
│   ├── stores/               # Zustand state slice
│   └── types/                # Zod validation schemas & TypeScript interfaces
├── services/                 # Native integrations (biometrics, secure-store, notifications)
└── utils/                    # Formatters, currency helpers, logger
```

---

## 2. Strict Type Contracts & Zod Schemas (`features/wallet/types/index.ts`)

```typescript
import { z } from 'zod';

export const TransferRequestSchema = z.object({
  recipientWalletId: z.string().uuid('Invalid wallet identifier'),
  amountMinorUnits: z.bigint().positive('Amount must be positive'),
  currency: z.enum(['USD', 'NGN', 'EUR', 'GBP']),
  narration: z.string().max(100, 'Narration cannot exceed 100 characters').optional(),
});

export type TransferRequest = z.infer<typeof TransferRequestSchema>;

export interface IWalletBalance {
  readonly walletId: string;
  readonly availableBalanceMinorUnits: bigint;
  readonly lockedBalanceMinorUnits: bigint;
  readonly currency: string;
  readonly updatedAt: string;
}
```

---

The types above describe domain values. JSON request/response DTOs encode minor-unit values as validated decimal integer strings; parse balance strings to bigint at the API boundary before arithmetic, and serialize request bigint explicitly. Backend validators/OpenAPI and all clients must use the same wire contract. Never use Number to carry the full signed 64-bit range.

## 3. State Management: Zustand + TanStack Query

### Persistent Zustand Store (`features/wallet/stores/walletStore.ts`)
```typescript
import { create } from 'zustand';
import { persist, createJSONStorage } from 'zustand/middleware';
import * as SecureStore from 'expo-secure-store';

interface WalletState {
  activeCurrency: string;
  setActiveCurrency: (currency: string) => void;
  isBalanceHidden: boolean;
  toggleBalanceVisibility: () => void;
}

export const useWalletStore = create<WalletState>()(
  persist(
    (set) => ({
      activeCurrency: 'USD',
      setActiveCurrency: (activeCurrency) => set({ activeCurrency }),
      isBalanceHidden: false,
      toggleBalanceVisibility: () => set((state) => ({ isBalanceHidden: !state.isBalanceHidden })),
    }),
    {
      name: 'wallet-preferences',
      storage: createJSONStorage(() => ({
        getItem: (key) => SecureStore.getItemAsync(key),
        setItem: (key, value) => SecureStore.setItemAsync(key, value),
        removeItem: (key) => SecureStore.deleteItemAsync(key),
      })),
    }
  )
);
```

### Server State & Optimistic Mutation (`features/wallet/api/useTransferMutation.ts`)
```typescript
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { TransferRequest, IWalletBalance } from '../types';
import { apiClient } from '../../../services/apiClient';

export function useTransferMutation() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (payload: TransferRequest) => {
      const response = await apiClient.post('/api/v1/transfers', {
        ...payload,
        amountMinorUnits: payload.amountMinorUnits.toString(),
      });
      return response.data;
    },
    onMutate: async (newTransfer) => {
      await queryClient.cancelQueries({ queryKey: ['wallet-balance'] });
      const previousBalance = queryClient.getQueryData<IWalletBalance>(['wallet-balance']);

      if (previousBalance) {
        queryClient.setQueryData<IWalletBalance>(['wallet-balance'], {
          ...previousBalance,
          availableBalanceMinorUnits: previousBalance.availableBalanceMinorUnits - newTransfer.amountMinorUnits,
        });
      }
      return { previousBalance };
    },
    onError: (err, newTransfer, context) => {
      if (context?.previousBalance) {
        queryClient.setQueryData(['wallet-balance'], context.previousBalance);
      }
    },
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ['wallet-balance'] });
      queryClient.invalidateQueries({ queryKey: ['transactions'] });
    },
  });
}
```

---

## 4. Hardware, Biometrics & Secure Storage

1. **Biometric Guardrails (`expo-local-authentication`):**
   - Check hardware support: `hasHardwareAsync() && isEnrolledAsync()`.
   - Authorize with clear localized prompt: `authenticateAsync({ promptMessage: 'Authorize payment transfer' })`.
2. **Encrypted Token Management (`expo-secure-store`):**
   - Refresh tokens and biometric unlock keys must reside in `SecureStore` (iOS Keychain / Android Keystore).
   - Never place JWT access/refresh tokens in unencrypted `@react-native-async-storage/async-storage`.
3. **Tactile Haptic Feedback (`expo-haptics`):**
   - Trigger `Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light)` on button clicks.
   - Trigger `Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success)` on transaction confirmation.

---

## 5. Environment Configuration, Key Management & Zod `env.ts`

1. **Exhaustive `.env.example` Template:**
   ```ini
   # Expo Public Variables (EXPO_PUBLIC_ prefix)
   EXPO_PUBLIC_APP_ENV=development
   EXPO_PUBLIC_API_URL=http://localhost:8000/api/v1
   EXPO_PUBLIC_WS_URL=ws://localhost:8000/ws
   EXPO_PUBLIC_PAYSTACK_KEY=pk_test_xxxxxxxx
   EXPO_PUBLIC_SENTRY_DSN=
   ```
2. **Runtime Zod Validation (`src/constants/env.ts`):**
   ```typescript
   import { z } from 'zod';

   const envSchema = z.object({
     EXPO_PUBLIC_APP_ENV: z.enum(['development', 'staging', 'production']).default('development'),
     EXPO_PUBLIC_API_URL: z.string().url(),
     EXPO_PUBLIC_WS_URL: z.string().url(),
     EXPO_PUBLIC_PAYSTACK_KEY: z.string().min(1),
   });

   const parsed = envSchema.safeParse({
     EXPO_PUBLIC_APP_ENV: process.env.EXPO_PUBLIC_APP_ENV,
     EXPO_PUBLIC_API_URL: process.env.EXPO_PUBLIC_API_URL,
     EXPO_PUBLIC_WS_URL: process.env.EXPO_PUBLIC_WS_URL,
     EXPO_PUBLIC_PAYSTACK_KEY: process.env.EXPO_PUBLIC_PAYSTACK_KEY,
   });
   if (!parsed.success) {
     console.error('Invalid environment variables:', parsed.error.format());
     throw new Error('Invalid environment configuration');
   }

   export const Env = parsed.data;
   ```
3. **Storage Security:** Auth tokens, refresh tokens, and encryption keys must reside exclusively in `expo-secure-store`.

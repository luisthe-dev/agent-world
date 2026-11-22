> [!IMPORTANT]
> **MANDATORY DIRECTIVE: FEATURE-FIRST CLEAN ARCHITECTURE & OFFLINE RESILIENCE**
> 1. **Complete Assimilation:** Read this technical reference before scaffolding Flutter feature directories, configuring Riverpod/BLoC state providers, or designing local cache persistence.
> 2. **Types & Interfaces Separation:** Abstract repository interfaces and domain value models must reside exclusively in `domain/`, isolated from Dio/HTTP data sources and UI widgets.

# Flutter Architecture, State Management & Offline-First Resilience

---

## 1. Feature-First Clean Directory Structure

Flutter codebases must organize by feature rather than layer type to prevent spaghetti dependencies and maintain modular scalability:

```
lib/
├── src/
│   ├── app.dart                   # MaterialApp.router, theme configuration
│   ├── common_widgets/           # Shared buttons, form fields, cards, dialogs
│   ├── constants/                # App colors, typography, breakpoints, asset paths
│   ├── exceptions/               # AppException hierarchy, failure mappings
│   ├── routing/                  # GoRouter configuration, auth guards, routes enum
│   ├── utils/                    # Formatters, currency parsers, logger
│   └── features/                 # Modular domain slices
│       └── <feature_name>/       # e.g., authentication, wallet, transactions
│           ├── data/             # Remote & local data sources, concrete repositories
│           │   ├── datasources/  # Dio HTTP clients, Drift/Isar database DAOs
│           │   └── repositories/ # Concrete repository implementations
│           ├── domain/           # Pure business logic, models, interfaces
│           │   ├── models/       # Freezed immutable entities, enums, value objects
│           │   └── repositories/ # Abstract repository contracts (i_<feature>_repo.dart)
│           └── presentation/     # UI screens, controllers, widgets, modals
│               ├── controllers/  # AsyncNotifierProvider / Cubits
│               ├── screens/      # Top-level screen widgets (max 150 lines)
│               ├── widgets/      # Feature-specific sub-widgets (max 200 lines)
│               └── modals/       # Bottom sheets and standalone dialogs
```

---

## 2. Strict Type & Interface Contracts (Domain Layer)

### Abstract Repository Contract (`domain/repositories/i_wallet_repository.dart`)
```dart
import 'package:fpdart/fpdart.dart';
import '../../../../exceptions/app_exception.dart';
import '../models/wallet_balance.dart';
import '../models/transfer_request.dart';

abstract interface class IWalletRepository {
  Future<Either<AppException, WalletBalance>> getBalance({required String walletId});
  Future<Either<AppException, TransactionRecord>> transferFunds({required TransferRequest request});
  Stream<WalletBalance> watchBalance({required String walletId});
}
```

### Immutable Domain Entity (`domain/models/wallet_balance.dart`)
```dart
import 'package:freezed_annotation/freezed_annotation.dart';

part 'wallet_balance.freezed.dart';
part 'wallet_balance.g.dart';

@freezed
class WalletBalance with _$WalletBalance {
  const factory WalletBalance({
    required String walletId,
    required String currency,
    required BigInt availableBalanceMinorUnits,
    required BigInt lockedBalanceMinorUnits,
    required DateTime lastUpdatedAt,
  }) = _WalletBalance;

  factory WalletBalance.fromJson(Map<String, dynamic> json) => _$WalletBalanceFromJson(json);
}
```

---

## 3. State Management: Riverpod Architecture

Riverpod with code generation (`@riverpod`) is the default state management solution. BLoC/Cubit is acceptable when specified by project conventions.

### AsyncNotifier Pattern with Optimistic Mutation
```dart
import 'package:riverpod_annotation/riverpod_annotation.dart';
import '../domain/models/wallet_balance.dart';
import '../data/repositories/wallet_repository.dart';

part 'wallet_controller.g.dart';

@riverpod
class WalletController extends _$WalletController {
  @override
  FutureOr<WalletBalance> build(String walletId) async {
    final repo = ref.watch(walletRepositoryProvider);
    final result = await repo.getBalance(walletId: walletId);
    return result.fold(
      (failure) => throw failure,
      (balance) => balance,
    );
  }

  Future<void> submitTransfer(TransferRequest request) async {
    state = const AsyncLoading();
    final repo = ref.read(walletRepositoryProvider);
    final result = await repo.transferFunds(request: request);

    result.fold(
      (failure) => state = AsyncError(failure, StackTrace.current),
      (transaction) {
        // Invalidate or update state optimistically
        ref.invalidateSelf();
      },
    );
  }
}
```

---

## 4. Offline-First Resilience & Sync Engine

### Local Persistence Strategy
1. **Engine Selection:**
   - **Drift (SQLite):** For complex relational queries, foreign keys, transaction rollbacks, and reactive streams.
   - **Isar / Hive:** For lightweight key-value stores, session caching, and device settings.
2. **Synchronization Lifecycle:**
   - Write to local database first with a `sync_status = 'pending'` flag.
   - Trigger optimistic UI update immediately.
   - Dispatch background sync job via connectivity stream listener (`connectivity_plus`).
   - If network request succeeds: update `sync_status = 'synced'` and save server timestamp.
   - If network request fails with conflict: resolve using server-wins policy or deterministic revision clock (`revision_id`).

### Connectivity Listener & Outbox Sync Queue
```dart
class OutboxSyncService {
  final DriftDatabase _db;
  final Dio _dio;

  OutboxSyncService(this._db, this._dio);

  Future<void> processPendingMutations() async {
    final pending = await _db.getPendingMutations();
    for (final mutation in pending) {
      try {
        final response = await _dio.post(mutation.endpoint, data: mutation.payload);
        if (response.statusCode == 200 || response.statusCode == 201) {
          await _db.markAsSynced(mutation.id);
        }
      } on DioException catch (e) {
        if (e.response?.statusCode == 409) {
          await _db.markAsConflict(mutation.id);
        }
        break; // Pause outbox queue on network errors
      }
    }
  }
}
```

---

## 5. Native Hardware, Biometrics & Secure Storage

1. **Secure Token Storage:**
   - Use `flutter_secure_storage` configured with `AndroidOptions(encryptedSharedPreferences: true)` and `IOSOptions(accessibility: KeychainAccessibility.first_unlock)`.
   - Never store auth tokens, private keys, or PINs in `SharedPreferences` or unencrypted local databases.
2. **Biometric Guardrails (`local_auth`):**
   - Verify biometric availability via `canCheckBiometrics && isDeviceSupported`.
   - Request biometric authentication prior to unlocking cryptographic wallets, authorizing payments, or viewing sensitive KYC records.
   - Provide a PIN/password fallback path if biometric verification fails 3 consecutive times.

---

## 6. Environment Configuration, Key Management & Typed `EnvConfig`

1. **Exhaustive `.env.example` Template:**
   ```ini
   # Environment Definition
   APP_ENVIRONMENT=development
   API_BASE_URL=http://10.0.2.2:8000/api/v1
   WS_BASE_URL=ws://10.0.2.2:8000/ws
   SENTRY_DSN=
   PAYSTACK_PUBLIC_KEY=pk_test_xxxxxxxx
   ENABLE_ANALYTICS=false
   ```
2. **Compile-Time `--dart-define-from-file` or Typed Singleton:**
   ```dart
   class EnvConfig {
     static const String appEnvironment = String.fromEnvironment('APP_ENVIRONMENT', defaultValue: 'development');
     static const String apiBaseUrl = String.fromEnvironment('API_BASE_URL', defaultValue: 'http://10.0.2.2:8000/api/v1');
     static const String wsBaseUrl = String.fromEnvironment('WS_BASE_URL', defaultValue: 'ws://10.0.2.2:8000/ws');
     static const String paystackPublicKey = String.fromEnvironment('PAYSTACK_PUBLIC_KEY', defaultValue: '');
     static const bool enableAnalytics = bool.fromEnvironment('ENABLE_ANALYTICS', defaultValue: false);

     static void assertConfigured() {
       assert(apiBaseUrl.isNotEmpty, 'API_BASE_URL must be defined');
     }
   }
   ```
3. **Zero Secrets in Code:** Private API keys must never be compiled into the client binary; runtime authentication tokens must be stored strictly in `flutter_secure_storage`.

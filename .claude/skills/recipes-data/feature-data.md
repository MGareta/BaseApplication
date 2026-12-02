# Feature data layer

## Use when
A `[data]` task: the API service, DTOs, app-facing models, the manager and its Hilt modules, and a repository or cache when the design needs one. `design.md` → *Data API surface* and *Cache policy* are binding.

## Steps
1. Follow the *Structure* in the index: `design.md` → *Data API surface* is the component contract, every path is optional, and nothing is created that the design marks `N/A`.
2. **Remote API**, when the design requires a backend API.
   - `api/<Feature>ApiService.kt` is a Retrofit interface; its methods are `suspend` and return `ApiResult<T>`.
   - `di/<Feature>NetworkModule.kt` is an `object` that provides it, annotated `@Module @InstallIn(SingletonComponent::class)`, with `@Singleton @Provides` and `retrofitFactory.create().build(kClass = X::class.java, environment = environmentManager.environment, interceptors = emptyList())`.
3. **Wire DTOs.** For each non-empty request or response body in the API contract, create an `@Serializable` DTO under `model/dto/`, named `<Operation>RequestDto` or `<Operation>ResponseDto`. Omit only the DTO for a direction with no payload. Map response DTOs to app-facing plain models; never expose DTOs from managers.
4. **App-facing models.** Create `model/<Feature><Resource>.kt` only when the feature returns data beyond the data layer. Include the fields the app needs, not an automatic copy of every wire field. Omit a model for void or no-content-only outcomes.
5. **Manager**, when the data capability exposes an operation to presentation or the app.
   - Create `manager/I<Feature>Manager.kt` and `manager/<Feature>ManagerImpl.kt`.
   - Construct the implementation in `di/<Feature>Module.kt`, an `object` annotated `@Module @InstallIn(SingletonComponent::class)` with a `@Singleton @Provides` binding.
   - If there is no app-facing data operation, the design must mark the manager components `N/A` with a reason.
   - Every public result is `ApiResult`; compare `NoContent` with `is`.
6. **Repository and cache**, only when the design needs a separate data-source or cache boundary; a repository is not mandatory. Follow the *Cache policy* and do not add a cache the design does not ask for. Read through the cache with `ICacheManager.repositoryPattern` (see *Variants*); the other cache calls are in `openwiki/core-data/cache.md` (*Usage examples*).
7. **Other core services** (security, session, permissions, activity results, files and downloads, notifications, environment): use one only when the design asks for it, and read its wiki page, including its *Usage examples*, for how it is called. Permissions, activity results and the session warning UI do not work yet in this app, so a design that needs them declares that platform dependency BLOCKED in the proposal instead of implementing it.
8. **Visibility (D-10).** Public: `manager/I<Feature>Manager`, the app-facing classes in `model/` (not `model/dto/`) and the `<Feature>Module` object. Presentation tests replace that module with `@TestInstallIn`, so it stays a public `object`, but its `@Provides` functions are `internal` (a public function cannot expose an internal type). Everything else is `internal`: the API service, every DTO, `ManagerImpl`, any repository or helper, and every other Hilt module (an `internal object` with plain functions).

## Snippet
```kotlin
@Module
@InstallIn(SingletonComponent::class)
internal object OrdersNetworkModule {
    @Singleton
    @Provides
    fun provideOrdersApiService(
        retrofitFactory: RetrofitFactory,
        environmentManager: IEnvironmentManager,
    ): OrdersApiService = retrofitFactory.create().build(
        kClass = OrdersApiService::class.java,
        environment = environmentManager.environment,
        interceptors = emptyList(),
    )
}
```

## Variants
**Repository with a cache** (only when `design.md` → *Cache policy* asks for one). `CacheScope.MEMORY_CACHE` is per process; `DISK_CACHE` survives restarts and is encrypted. `TimeToLiveCacheConfig(key, duration)` refreshes after a time; `ImmortalCacheConfig(key)` keeps until deleted; either takes `bypassCache = true` to force a refresh. The read-through written out by hand (shown to explain what the utility below does; write the utility form):
```kotlin
internal class OrdersRepository @Inject constructor(
    private val api: OrdersApiService,
    private val cacheManager: ICacheManager,
) {
    suspend fun orders(forceRefresh: Boolean = false): ApiResult<OrderListDto> {
        val config = TimeToLiveCacheConfig(key = "orders", bypassCache = forceRefresh, duration = 15.minutes)
        if (!forceRefresh) {
            cacheManager.getData(CacheScope.DISK_CACHE, config.key, OrderListDto::class)
                .getOrNull()?.let { return ApiResult.Success(it) }
        }
        return api.getOrders().onSuccess { cacheManager.cacheData(CacheScope.DISK_CACHE, config, it) }
    }
}
```
**The utility: `ICacheManager.repositoryPattern`** (`com.core.data.cache.utils`) is the same read-through in one call, and the form to write: with `bypassCache` it calls the source; otherwise it returns a fresh cache hit, and on a miss, an expired entry or a cache `Exception` it calls the source and caches a success. `Error`, `Exception` and `NoContent` from the source are returned unchanged and not cached. Its `source` is a `suspend () -> ApiResult<T>` lambda, so the Retrofit call goes straight in:
```kotlin
suspend fun orders(forceRefresh: Boolean = false): ApiResult<OrderListDto> =
    cacheManager.repositoryPattern(
        scope = CacheScope.DISK_CACHE,
        config = TimeToLiveCacheConfig(key = "orders", bypassCache = forceRefresh, duration = 15.minutes),
    ) { api.getOrders() }                 // T (OrderListDto) is inferred and must be @Serializable
```
Cache `@Serializable` classes (wrap lists in one), call `deleteData(CacheScope.DISK_CACHE, key)` before re-caching frequently changing disk data, and invalidate with `deleteData(scope = null, key)`, `deleteScope(scope)` or `clearAll()`.

## Rules
D-1…D-10, L-1, TR-1.

## Reference
`openwiki/core-data/network.md` → *Dependency injection*, `overview.md` → *Architecture conventions*, `cache.md` → *Gotchas and constraints* and *Usage examples*.

# Files

- [Cache](Cache.md) - Explains how the data layer dispatches cache operations to in-memory and encrypted disk scopes, applies TTL or immortal retention, and wraps repository calls with cache-first behavior. Also describes serialization and the scope boundaries exposed to callers.
- [Cache Recipes](recipe.md) - Practical guidance for reading, writing, invalidating, and bypassing cache entries through ICacheManager. Explains cache scopes, expiry configurations, and the repositoryPattern helper for ApiResult sources.

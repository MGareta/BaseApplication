---
type: concept
title: Security and Cryptography
description: Explains the security facade, RSA and AES dispatch, caller-supplied versus Android Keystore key paths, and the result and exception behavior visible to callers.
tags: [security, cryptography, android-keystore, rsa, aes]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-50913bc69e09a08bf83108a3
    resource: repo://core/data/src/main/java/com/core/data/cache/di/CacheModule.kt
  - id: openwiki-source-fd34417357ef8c2de79703f7
    resource: repo://core/data/src/main/java/com/core/data/cache/scopes/disk/CacheDiskScope.kt
  - id: openwiki-source-8bcf26d22c745d267476cff3
    resource: repo://core/data/src/main/java/com/core/data/network/model/ApiResult.kt
  - id: openwiki-source-d361042cd9f6bf36dd832b3f
    resource: repo://core/data/src/main/java/com/core/data/network/utils/Extensions.kt
  - id: openwiki-source-510e61c6cb0b27634a1da969
    resource: repo://core/data/src/main/java/com/core/data/security/cryptography/aes/CryptographyAesType.kt
  - id: openwiki-source-a88d03d637375526ef3dcb1c
    resource: repo://core/data/src/main/java/com/core/data/security/cryptography/ICryptographyType.kt
  - id: openwiki-source-7b4b923002aaebb85dfdb2d4
    resource: repo://core/data/src/main/java/com/core/data/security/cryptography/rsa/CryptographyRsaType.kt
  - id: openwiki-source-06989fd0488e75538fde6e49
    resource: repo://core/data/src/main/java/com/core/data/security/di/SecurityModule.kt
  - id: openwiki-source-7edcab096954afef5daad885
    resource: repo://core/data/src/main/java/com/core/data/security/manager/SecurityManagerImpl.kt
  - id: openwiki-source-b51b07bd2fc0722b3e55c5c9
    resource: repo://core/data/src/main/java/com/core/data/security/model/CipherType.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Security and Cryptography

`ISecurityManager` is the data layer's facade for string encryption and decryption. Callers select `CipherType.RSA` or `CipherType.AES`, provide the data, and optionally pass a key string. A Hilt module maps each cipher type to a singleton `ICryptographyType` implementation, and `SecurityManagerImpl` delegates to that implementation. The map is extensible through DI, but the current enum and bindings contain RSA and AES only ([`CipherType`](../../../../core/data/src/main/java/com/core/data/security/model/CipherType.kt#L1-L6), [`SecurityModule`](../../../../core/data/src/main/java/com/core/data/security/di/SecurityModule.kt#L17-L38), [`SecurityManagerImpl`](../../../../core/data/src/main/java/com/core/data/security/manager/SecurityManagerImpl.kt#L7-L59)).

## Dispatch and key path

For either operation, the manager looks up the chosen cipher. If the optional key argument is non-null, it calls the implementation overload that accepts the string; if null, it calls the overload that uses implementation-managed key material. The selected implementation returns its `ApiResult<String>` directly.

```mermaid
flowchart TD
    C[Caller selects CipherType and optional key] --> M[SecurityManagerImpl selects mapped implementation]
    M -->|key supplied| E[ICryptographyType overload with key string]
    M -->|key absent| K[ICryptographyType overload without key]
    E --> A[Algorithm implementation]
    K --> A
    A --> R[ApiResult string returned]
```

This diagram shows facade dispatch and the two key-argument paths.

The `ICryptographyType` interface exposes both overloads for encryption and decryption. For AES, the key-accepting overload uses the supplied string's UTF-8 bytes as both the AES key material and GCM IV. For RSA, encryption decodes the supplied string as a Base64 X.509 public key; decryption decodes it as a Base64 PKCS#8 private key. The RSA decrypt parameter is still named `publicKey` in the interface and implementation, even though its contents are parsed as a private key ([`ICryptographyType`](../../../../core/data/src/main/java/com/core/data/security/cryptography/ICryptographyType.kt#L5-L24), [`CryptographyAesType`](../../../../core/data/src/main/java/com/core/data/security/cryptography/aes/CryptographyAesType.kt#L34-L88), [`CryptographyRsaType`](../../../../core/data/src/main/java/com/core/data/security/cryptography/rsa/CryptographyRsaType.kt#L33-L116)).

## Algorithm and key-storage paths

| Path | Encryption/decryption behavior | Key source |
| --- | --- | --- |
| AES with supplied string | AES/GCM/NoPadding; the string bytes are used as key material and as the IV. Ciphertext is Base64-encoded. | Caller passes the string on each operation; the facade does not persist it. |
| AES without supplied string | AES/GCM/NoPadding; encryption prefixes the generated IV to the ciphertext before Base64 encoding, and decryption splits that IV back off. | A `SecretKey` is loaded from Android Keystore entry `alias`, or generated there with AES, GCM, no padding, encryption/decryption purposes, and user authentication not required. |
| RSA with supplied string | RSA OAEP with SHA-256 and MGF1 configured with SHA-1; encryption uses a decoded X.509 public key and decryption a decoded PKCS#8 private key. Ciphertext is Base64-encoded. | Caller passes the public or private key representation per operation. |
| RSA without supplied string | Uses the same OAEP configuration and Base64 ciphertext representation. | A key pair is loaded from Android Keystore entry `alias`, or generated there for RSA encryption/decryption. |

Both Android Keystore paths set `setUserAuthenticationRequired(false)` and `setRandomizedEncryptionRequired(true)`. The AES-created key is a secret key; the RSA-created key is a key pair. Their Keystore entries use the same alias text within their respective implementations ([`CryptographyAesType`](../../../../core/data/src/main/java/com/core/data/security/cryptography/aes/CryptographyAesType.kt#L14-L20) and [key creation and IV handling](../../../../core/data/src/main/java/com/core/data/security/cryptography/aes/CryptographyAesType.kt#L49-L149); [`CryptographyRsaType`](../../../../core/data/src/main/java/com/core/data/security/cryptography/rsa/CryptographyRsaType.kt#L14-L22) and [key decoding and creation](../../../../core/data/src/main/java/com/core/data/security/cryptography/rsa/CryptographyRsaType.kt#L114-L190)).

## Results and failures

The facade returns `ApiResult<String>`. The shared result type has `Success`, `Error`, `Exception`, and `NoContent` variants. If no implementation is registered for the requested `CipherType`, `SecurityManagerImpl` returns `ApiResult.Exception` with a `NoSuchElementException`; otherwise it forwards the selected implementation's result unchanged. The AES and RSA implementations construct `ApiResult.Success` on successful completion, but do not catch failures from key decoding, cipher setup, encryption/decryption, or Base64 processing; those failures may be thrown rather than represented as an `ApiResult` by these methods ([`ApiResult`](../../../../core/data/src/main/java/com/core/data/network/model/ApiResult.kt#L1-L19), [`SecurityManagerImpl`](../../../../core/data/src/main/java/com/core/data/security/manager/SecurityManagerImpl.kt#L12-L57), [`CryptographyAesType`](../../../../core/data/src/main/java/com/core/data/security/cryptography/aes/CryptographyAesType.kt#L34-L108), [`CryptographyRsaType`](../../../../core/data/src/main/java/com/core/data/security/cryptography/rsa/CryptographyRsaType.kt#L33-L112)).

## Disk-cache dependency

`CacheDiskScope` uses the security facade with `CipherType.AES` and a null key argument, so its cache data, serialized `CacheEntry`, and preference key all use the Android Keystore-backed AES path. It calls `getOrNull` after encryption and decryption: any returned non-`Success` result becomes `null`. A non-success encryption result stops that write, while a non-success key or entry decryption is treated as no matching/readable cache entry. `getOrNull` does not catch thrown exceptions, so crypto failures that escape the security implementation can also escape these cache operations. Key lookup and deletion decrypt stored preference-key names to compare them with the requested key; the disk-cache provider injects the `ISecurityManager` dependency ([`CacheDiskScope`](../../../../core/data/src/main/java/com/core/data/cache/scopes/disk/CacheDiskScope.kt#L31-L78), [read and delete paths](../../../../core/data/src/main/java/com/core/data/cache/scopes/disk/CacheDiskScope.kt#L84-L160), [`CacheModule`](../../../../core/data/src/main/java/com/core/data/cache/di/CacheModule.kt#L44-L60), [`getOrNull`](../../../../core/data/src/main/java/com/core/data/network/utils/Extensions.kt#L64-L81)). See also [Cache](../cache/Cache.md).

The security tests cover round trips using caller-supplied AES material and an RSA key pair, and verify that a null key selects the keyless overload for both algorithms ([`SecurityManagerTest`](../../../../core/data/src/test/java/com/core/data/security/SecurityManagerTest.kt#L25-L165)).

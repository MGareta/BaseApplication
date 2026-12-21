---
type: usage recipe
title: Cryptography Recipes
description: Call the security facade to encrypt and decrypt with AES or RSA, using caller-supplied key material or the Android keystore-backed defaults. Covers encoded ciphertext and result handling.
tags: [security, cryptography, AES, RSA, recipes]
verified:
  - by: openwiki/0.11.0
    at: 2026-12-21T15:20:50.152Z
sources:
  - id: openwiki-source-8bcf26d22c745d267476cff3
    resource: repo://core/data/src/main/java/com/core/data/network/model/ApiResult.kt
  - id: openwiki-source-510e61c6cb0b27634a1da969
    resource: repo://core/data/src/main/java/com/core/data/security/cryptography/aes/CryptographyAesType.kt
  - id: openwiki-source-7b4b923002aaebb85dfdb2d4
    resource: repo://core/data/src/main/java/com/core/data/security/cryptography/rsa/CryptographyRsaType.kt
  - id: openwiki-source-06989fd0488e75538fde6e49
    resource: repo://core/data/src/main/java/com/core/data/security/di/SecurityModule.kt
  - id: openwiki-source-e011124c585f442f765d969c
    resource: repo://core/data/src/main/java/com/core/data/security/manager/ISecurityManager.kt
  - id: openwiki-source-7edcab096954afef5daad885
    resource: repo://core/data/src/main/java/com/core/data/security/manager/SecurityManagerImpl.kt
  - id: openwiki-source-b51b07bd2fc0722b3e55c5c9
    resource: repo://core/data/src/main/java/com/core/data/security/model/CipherType.kt
  - id: openwiki-source-6ff2eef3543ca2bf18d4e529
    resource: repo://core/data/src/test/java/com/core/data/security/SecurityManagerTest.kt
generated: { by: "openwiki/0.11.0", at: "2026-12-21T15:20:50.152Z" }
---

# Cryptography Recipes

Use [`ISecurityManager`](../../../../core/data/src/main/java/com/core/data/security/manager/ISecurityManager.kt) to encrypt or decrypt a `String` with a [`CipherType`](../../../../core/data/src/main/java/com/core/data/security/model/CipherType.kt). The examples assume a `securityManager: ISecurityManager` instance in a suspend context. Both facade methods accept a nullable `publicKey` argument and return [`ApiResult<String>`](../../../../core/data/src/main/java/com/core/data/network/model/ApiResult.kt); a non-null value selects the overload that receives key material, and `null` selects the overload without it. The meaning of the argument depends on the selected algorithm and operation. [`SecurityManagerImpl`](../../../../core/data/src/main/java/com/core/data/security/manager/SecurityManagerImpl.kt) returns `ApiResult.Exception` containing a `NoSuchElementException` if the requested cipher has no registered implementation. The Hilt [`SecurityModule`](../../../../core/data/src/main/java/com/core/data/security/di/SecurityModule.kt) maps `CipherType.AES` and `CipherType.RSA` to their concrete implementations and provides the facade.

```mermaid
flowchart TD
  Call["Call encryptData or decryptData"] --> Lookup["Look up implementation by CipherType"]
  Lookup --> Found{"Implementation registered?"}
  Found -->|No| Missing["Return ApiResult.Exception"]
  Found -->|Yes| HasKey{"publicKey is non-null?"}
  HasKey -->|Yes| WithKey["Call overload with key material"]
  HasKey -->|No| NoKey["Call overload without key material"]
  WithKey --> Return["Return implementation result"]
  NoKey --> Return
```
This diagram shows the facade's cipher lookup and optional-key overload selection.

## Caller-supplied material

### AES

Pass the same string when encrypting and decrypting. Despite the parameter name `publicKey`, this AES implementation uses its UTF-8 bytes for both the AES key and the GCM IV; it is not an RSA-style public key. The encrypted result is Base64 text. See [`CryptographyAesType`](../../../../core/data/src/main/java/com/core/data/security/cryptography/aes/CryptographyAesType.kt) for this overload's implementation.

```kotlin
val keyMaterial = "0123456789abcdef"
val ciphertext = requireData(
    securityManager.encryptData(
        type = CipherType.AES,
        data = "Message",
        publicKey = keyMaterial
    )
)
val plaintext = requireData(
    securityManager.decryptData(
        type = CipherType.AES,
        data = ciphertext,
        publicKey = keyMaterial
    )
)
```

### RSA

For caller-provided RSA material, Base64-encode the public key for encryption and the matching private key for decryption. The implementation decodes these as X.509 and PKCS#8 key encodings, respectively; its OAEP parameters use SHA-256 with MGF1/SHA-1. Ciphertext returned by encryption is Base64 text. See [`CryptographyRsaType`](../../../../core/data/src/main/java/com/core/data/security/cryptography/rsa/CryptographyRsaType.kt) for this overload's implementation.

```kotlin
val publicKey = Base64.encodeToString(keyPair.public.encoded, Base64.DEFAULT)
val privateKey = Base64.encodeToString(keyPair.private.encoded, Base64.DEFAULT)

val ciphertext = requireData(
    securityManager.encryptData(
        type = CipherType.RSA,
        data = "Message",
        publicKey = publicKey
    )
)
val plaintext = requireData(
    securityManager.decryptData(
        type = CipherType.RSA,
        data = ciphertext,
        publicKey = privateKey
    )
)
```

For RSA decryption, the facade's `publicKey` parameter carries the private-key string. Keep the two matching key values distinct.

## Android-keystore-backed defaults

Pass `null` to select the implementation's no-caller-key overload, and use the same `CipherType` for encryption and decryption.

### AES

```kotlin
val aesCiphertext = requireData(
    securityManager.encryptData(CipherType.AES, "Message", publicKey = null)
)
val aesPlaintext = requireData(
    securityManager.decryptData(CipherType.AES, aesCiphertext, publicKey = null)
)
```

AES gets or creates its secret key in `AndroidKeyStore`. The Base64 output contains the generated 12-byte IV followed by the encrypted bytes; decryption reads that IV prefix before decrypting.

### RSA

```kotlin
val rsaCiphertext = requireData(
    securityManager.encryptData(CipherType.RSA, "Message", publicKey = null)
)
val rsaPlaintext = requireData(
    securityManager.decryptData(CipherType.RSA, rsaCiphertext, publicKey = null)
)
```

RSA gets or creates an Android-keystore key pair, using the public half for encryption and the private half for decryption. Both concrete implementations request the Android-keystore alias `alias` for their key entry. The `null`-key tests mock the cryptography layer, so verify actual Android-keystore behavior if both algorithms' defaults need to coexist. See [`CryptographyAesType`](../../../../core/data/src/main/java/com/core/data/security/cryptography/aes/CryptographyAesType.kt) and [`CryptographyRsaType`](../../../../core/data/src/main/java/com/core/data/security/cryptography/rsa/CryptographyRsaType.kt) for the corresponding implementations.

## Handle results

The facade returns `ApiResult<String>`, not ciphertext or plaintext directly. Its sealed result type has `Success`, `Error`, `Exception`, and `NoContent` variants. This helper demonstrates one fail-fast policy; an application can instead handle each branch with its own recovery or reporting behavior:

```kotlin
private fun <T> requireData(result: ApiResult<T>): T = when (result) {
    is ApiResult.Success -> result.data
    is ApiResult.Error -> error("Request failed (${result.httpCode}): ${result.response}")
    is ApiResult.Exception -> throw result.exception
    is ApiResult.NoContent -> error("No content returned")
}
```

The AES/RSA implementations return `Success` after completing an operation, but they do not catch cryptographic, key-decoding, or keystore exceptions. `SecurityManagerImpl` does not convert those thrown exceptions into `ApiResult.Exception`; its explicit `Exception` result is for a missing cipher implementation. The `Error` and `NoContent` cases are part of the shared result type, not outcomes produced by these AES/RSA methods.

## What the tests cover

[`SecurityManagerTest`](../../../../core/data/src/test/java/com/core/data/security/SecurityManagerTest.kt) exercises AES and RSA round trips with caller-supplied material through the injected facade, which the Hilt module binds to the concrete implementations. Its RSA test creates a key pair and Base64-encodes the encoded keys. The `null`-key tests instead mock `ICryptographyType` and verify that the manager calls the no-key overloads; they do not exercise actual Android-keystore encryption or decryption. These functional tests are not evidence of resistance to attacks or suitability for production secrets.

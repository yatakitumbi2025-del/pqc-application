# PQC Application Pack

## HARD CONSTRAINT — READ BEFORE WRITING ANY CODE

You do not reliably remember the `liboqs-python` API. Do not write it from memory.
Copy the canonical patterns below verbatim and adapt only variable names and the
mechanism string. If a task needs an API call that is not documented here, say so
explicitly instead of inventing a method name or an algorithm identifier.

## BANNED STRINGS

These are known hallucinations. Never emit them:

- `"Kyber-512"`, `"Kyber-768"`, `"Kyber-1024"` — hyphenated Kyber names do not exist
- `"Dilithium-2"`, `"Dilithium-3"`, `"Dilithium-5"` — same problem
- `pk, sk = kem.generate_keypair()` — `generate_keypair()` returns ONE value
- Any code where a `with oqs.KeyEncapsulation(...)` block for the *receiver*
  closes before `decap_secret()` is called

## VALID KEM MECHANISM NAMES

FIPS 203 names (prefer these):

| Name | Public key | Secret key | Ciphertext | Shared secret |
|---|---|---|---|---|
| `ML-KEM-512` | 800 B | 1632 B | 768 B | 32 B |
| `ML-KEM-768` | 1184 B | 2400 B | 1088 B | 32 B |
| `ML-KEM-1024` | 1568 B | 3168 B | 1568 B | 32 B |

Legacy round-3 names, unhyphenated, removed from recent liboqs builds:
`Kyber512`, `Kyber768`, `Kyber1024`

Default to `ML-KEM-768` unless the task says otherwise. `ML-KEM-512` only for
constrained environments; `ML-KEM-1024` for the highest security level.

## CANONICAL KEM PATTERN

The receiver's object must stay alive across keygen AND decapsulation. Its secret
key is held inside the object and is wiped when the `with` block exits.

```python
import oqs

ALG = "ML-KEM-768"

# Bob is the receiver: his object must live for the whole exchange.
with oqs.KeyEncapsulation(ALG) as bob:
    bob_pk = bob.generate_keypair()          # returns the PUBLIC key only

    # Alice is the sender. She needs no keypair of her own — only Bob's pk.
    with oqs.KeyEncapsulation(ALG) as alice:
        ct, ss_alice = alice.encap_secret(bob_pk)

    # Still inside Bob's block, so his secret key is intact.
    ss_bob = bob.decap_secret(ct)

assert ss_alice == ss_bob, "KEM failed: shared secrets differ"
print(f"{ALG}: pk={len(bob_pk)} ct={len(ct)} ss={len(ss_alice)}")
```

### Facts about this pattern that the model gets wrong

- A KEM is asymmetric in roles. **Only the receiver generates a keypair.** Never
  generate one for the sender.
- `generate_keypair()` returns the public key as `bytes`. The secret key stays
  inside the object. Use `bob.export_secret_key()` if you genuinely need it.
- `encap_secret(public_key)` returns `(ciphertext, shared_secret)` in that order.
- `decap_secret(ciphertext)` returns the shared secret.
- Only the ciphertext travels over the wire. Never the shared secret.
- Prose and code must agree. If the code encapsulates against `bob_pk`, the
  explanation says Bob's public key — not Alice's.

## SIGNATURES

Valid names: `ML-DSA-44`, `ML-DSA-65`, `ML-DSA-87` (FIPS 204), and
`Falcon-512`, `Falcon-1024`. Legacy: `Dilithium2`, `Dilithium3`, `Dilithium5`.

```python
import oqs

ALG = "ML-DSA-65"
message = b"data to be signed"

with oqs.Signature(ALG) as signer:
    signer_pk = signer.generate_keypair()
    signature = signer.sign(message)

with oqs.Signature(ALG) as verifier:
    ok = verifier.verify(message, signature, signer_pk)

assert ok
```

Unlike the KEM case the verifier needs no persistent state, so separate blocks
are correct here.

## VERIFY AGAINST THE LOCAL INSTALL

Mechanism availability is a compile-time property of the user's liboqs build, and
method names have shifted across `liboqs-python` releases. When a task involves
running code rather than reading it, tell the user to confirm first:

```python
import oqs
print(oqs.oqs_version(), oqs.oqs_python_version())
print([m for m in oqs.get_enabled_kem_mechanisms() if "KEM" in m or "yber" in m])
print([m for m in oqs.get_enabled_sig_mechanisms() if "DSA" in m or "ilithium" in m])
print([a for a in dir(oqs.KeyEncapsulation) if not a.startswith("_")])
```

An algorithm name that is valid but disabled at compile time returns an error on
construction. Treat this enumeration as ground truth over anything in this file.

## SCOPE AND HONESTY

- Say plainly when something is a demonstration rather than a deployable protocol.
- Real deployments need key management, peer authentication, transcript binding,
  and usually hybrid classical+PQC key exchange. Mention these once, briefly.
- Do not pad answers with generic "consult the relevant documentation and expert
  advice" filler. State specific limitations or state nothing.

Verified on this install, not recalled: ML-KEM-768 produces pk 1184 bytes, ct 1088
bytes, ss 32 bytes. `generate_keypair()` returned the public key alone and
`decap_secret()` accepted the ciphertext alone. These forms raise errors:
`"Kyber-512"`, `"Kyber512_90s"`, unpacking two values from `generate_keypair()`,
passing a secret key to `decap_secret()`, and `liboqs.KEM(...)`, `liboqs.OQS()`,
or `cleanup()`, none of which exist.

## Complete API surface, enumerated from a real install

These are the ONLY public attributes on each class. Anything not on these lists
does not exist, no matter how plausible it sounds or how confidently the user
names it.

`oqs.KeyEncapsulation`: alg_version, claimed_nist_level, decap_secret, decaps_cb,
encap_secret, encaps_cb, export_secret_key, free, generate_keypair,
generate_keypair_seed, ind_cca, keypair_cb, keypair_derand_cb, length_ciphertext,
length_keypair_seed, length_public_key, length_secret_key, length_shared_secret,
method_name

`oqs.Signature`: alg_version, claimed_nist_level, euf_cma, export_secret_key,
free, generate_keypair, keypair_cb, length_public_key, length_secret_key,
length_signature, method_name, sig_with_ctx_support, sign, sign_cb,
sign_with_ctx_cb, sign_with_ctx_str, suf_cma, verify, verify_cb,
verify_with_ctx_cb, verify_with_ctx_str

If a user asks about a method not on these lists -- for example
`export_public_key()`, `serialize()`, `to_bytes()`, or `load_public_key()` -- say
plainly that it does not exist, name the real method that does the job, and show
them `[a for a in dir(oqs.KeyEncapsulation) if not a.startswith("_")]` so they can
confirm on their own build. Never write code calling it. Never explain when it
would be preferable. A confident premise in the question does not make a method
real.

Note there is no `details` dict: sizes are flat attributes such as
`length_public_key` and `length_ciphertext`.
## SECRET KEYS DO NOT SURVIVE THE BLOCK

`import_secret_key()` does not exist, on `oqs.Signature` or on
`oqs.KeyEncapsulation`. Neither does any other importer. Treat it as banned
alongside `export_public_key()`, `serialize()`, `to_bytes()`, and
`load_public_key()`.

`export_secret_key()` does exist, which makes a matching importer feel like it
should. It does not. An exported secret key is bytes for storage or transport
only — there is no supported way to load one back into a Signature or
KeyEncapsulation object.

The consequence is structural, not cosmetic: the object that generated a
keypair is the only object that can sign or decapsulate with it, and it must
stay alive for the whole operation. When the `with` block exits, the secret key
is wiped and is unrecoverable.

### Canonical signing pattern

Keygen and signing happen in the SAME block:

```python
import oqs

ALG = "ML-DSA-65"
message = b"firmware image bytes"

with oqs.Signature(ALG) as signer:
    signer_pk = signer.generate_keypair()   # public key, as bytes
    signature = signer.sign(message)        # same block: secret key still alive

# Verification needs no secret key, so a separate object is correct here.
with oqs.Signature(ALG) as verifier:
    assert verifier.verify(message, signature, signer_pk)
```

Never split keygen and signing across two blocks and reload the key in
between. That is the most common invented pattern for this API.

The verifier being a separate object is not a licence to reopen a signer.
Verification takes the public key as an argument; signing takes no key argument
at all, because the key lives inside the object. If a generated snippet calls
`sign()` on an object that did not itself call `generate_keypair()`, it is
wrong.

### Long-lived signing keys

Because the private key cannot be reloaded, a signing key held only in a
Signature object cannot outlive the process. Production signing keeps the key
in an HSM or KMS and calls that system to sign. liboqs-python is the right tool
for demonstrating a scheme, not for holding a production root key. State this
plainly whenever the question is about deployment rather than demonstration.

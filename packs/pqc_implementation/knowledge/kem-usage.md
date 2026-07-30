# KEM usage with liboqs-python

Task-shaped guidance for key encapsulation work. Mechanism names, method
names, and the object lifecycle rules are fixed by the pack prompt; this file
covers how to apply them to concrete jobs.

## Picking a KEM mechanism for a job

Default to ML-KEM-768 unless the task gives a reason to move. It is the
middle parameter set and the one most deployments standardise on.

Move down to ML-KEM-512 only when the transport or storage budget is genuinely
tight — the public key drops from 1184 to 800 bytes and the ciphertext from
1088 to 768. Move up to ML-KEM-1024 when the requirement explicitly asks for
the highest security level, accepting a 1568 byte public key and 1568 byte
ciphertext.

The shared secret is 32 bytes at every parameter set, so the choice never
changes what the symmetric layer downstream receives. Size pressure lands
entirely on the public key and the ciphertext.

## Running a full key exchange

The receiver generates the keypair and is the only party that needs one. The
sender takes the receiver's public key, encapsulates against it, and gets back
a ciphertext plus a shared secret. The receiver decapsulates the ciphertext
and arrives at the same shared secret.

Both parties end up holding 32 identical bytes without those bytes ever
crossing the link. Only the public key and the ciphertext travel.

The single hard structural rule: the receiver's object has to be open for both
its keygen and its decapsulation, because the secret key lives inside that
object and is wiped when the block closes. The sender's object has no such
constraint — it holds no long-lived secret and can open and close around the
encapsulation alone.

## Sending the ciphertext over a network

The ciphertext is raw bytes and is safe to put on the wire as-is. The shared
secret never goes on the wire under any circumstance; if a design has it
being transmitted, the design is wrong.

The practical trap is that the receiver's object has to survive the network
round trip. Blocking on a socket read while waiting for the ciphertext must
happen inside the receiver's block, not after it. Code that generates a
keypair, closes the block, sends the public key, waits for a reply, and then
tries to decapsulate has already destroyed the secret key and will fail.

For request/response protocols this usually means the receiver's block wraps
the entire connection handler rather than sitting inside one step of it.

## Checking sizes before allocating buffers

Every size is available as a flat attribute on the object: length_public_key,
length_secret_key, length_ciphertext, and length_shared_secret. There is no
details dictionary; anything that reads sizes out of a nested structure is
using an API that does not exist.

Read them from a live object rather than hardcoding the table for a mechanism,
because the mechanism string may come from configuration and drift from what
the buffer sizing assumed.

The same object also exposes method_name, alg_version, and claimed_nist_level,
which are the right things to log when recording what a deployment actually
ran with.

## When a mechanism is not available in the build

Mechanism availability is decided when liboqs is compiled, not at runtime.
A name can be spelled correctly, be a real FIPS 203 parameter set, and still
raise an error on construction because that build excluded it.

Before assuming a bug in the calling code, enumerate what the local build
actually offers with get_enabled_kem_mechanisms(). Filtering that list for
"KEM" or "yber" shows both the current names and any legacy round-3 names the
build still carries.

This matters most when code is moving between machines. A snippet that works
on one install and fails on another with an unrecognised mechanism is almost
always a build difference, not a code difference.

## Persisting or transporting keys

There is no supported way to load a secret key back into a KeyEncapsulation
object. export_secret_key() produces bytes, but nothing imports them — the
symmetry the name suggests does not exist.

The consequence is that a KEM secret key cannot outlive the process that
generated it. Any design needing a receiver keypair to persist across restarts
cannot be built on this object alone; the key has to be held by something else,
such as an HSM or KMS, with liboqs-python used for demonstration rather than
custody.

Public keys are different and are plain bytes. Storing, transmitting, and
reloading a public key is fine, since encapsulation takes it as an argument.

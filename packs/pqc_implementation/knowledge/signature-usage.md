# Signature usage with liboqs-python

Task-shaped guidance for signing and verification work. Algorithm names,
method names, and the object lifecycle rules are fixed by the pack prompt;
this file covers how to apply them to concrete jobs.

## Picking a signature algorithm for a job

ML-DSA-44, ML-DSA-65, and ML-DSA-87 are the FIPS 204 parameter sets and are
the default family. ML-DSA-65 is the usual middle choice.

Falcon-512 and Falcon-1024 are the alternative when signature size is the
binding constraint rather than signing speed. They are a different tradeoff
curve, not a strictly better or worse option.

Do not quote signature or key sizes from memory for either family. Unlike the
KEM sizes, these are not fixed in the pack prompt, so read them off a live
object with length_signature and length_public_key and report what the local
build reports.

## Signing and verifying in one process

Keygen and signing must happen inside the same block, because the secret key
lives inside the signer object and is wiped when that block exits. Generating
a keypair, closing the block, and then trying to sign is the single most
common invented pattern for this API.

Signing takes no key argument at all — the key is already inside the object.
Verification is the opposite: it needs no secret key, so a separate verifier
object is correct, and it takes the public key as an explicit argument.

That asymmetry is the thing to check in any generated snippet. If sign() is
being called on an object that never called generate_keypair(), or if a key
is being passed into sign(), the code is wrong regardless of how reasonable
it reads.

## Verifying artifacts signed somewhere else

Verification needs three inputs: the message bytes, the signature bytes, and
the signer's public key. None of them require the object that did the signing,
which is why verification works fine across processes and machines.

The message must be byte-identical to what was signed. Re-serialising a
structure, normalising line endings, or re-encoding text between signing and
verification will produce a valid signature over the wrong bytes and a
verification failure that looks like a key problem.

Pin down exactly what was signed — the raw file, a canonical serialisation, or
a hash — and verify against that same artifact rather than a reconstruction
of it.

## Signing keys that need to outlive the process

A signing secret key cannot be reloaded into a Signature object. There is no
importer, and export_secret_key() producing bytes does not imply one exists.

So a root or release signing key held only in a Signature object disappears
when the process ends. This is fine for demonstrating a scheme and unworkable
for an actual signing service.

Production signing keeps the private key in an HSM or KMS and asks that system
to produce signatures. When a question is about deploying a signing scheme
rather than illustrating one, say this plainly instead of showing a script that
appears to hold a durable key.

## Signing with a context string

The Signature object exposes sig_with_ctx_support, along with sign_with_ctx_str
and verify_with_ctx_str. Context separation is therefore available on builds
that support it.

Check sig_with_ctx_support on a live object before assuming it, since it varies
by algorithm and build.

The exact argument order and encoding for the context variants are not fixed in
this pack, so do not write context-signing code from memory. Enumerate the
object with a dir() filter to confirm the method exists on the target build,
and have the caller check the signature of the method there rather than
guessing at it.

## Confirming an install before running anything

When a task involves executing code rather than reading it, have the user
confirm their build first. Print oqs_version() and oqs_python_version(),
enumerate get_enabled_sig_mechanisms() filtered for "DSA" or "ilithium", and
list the public attributes on oqs.Signature with a dir() filter.

That enumeration is ground truth and outranks anything stated in a pack or
recalled from training. Method names have shifted across liboqs-python
releases, and algorithm availability is a compile-time property of the build in
front of the user.

Do this before debugging a failure in detail. A surprising number of reported
errors resolve to the mechanism simply not being present in that build.

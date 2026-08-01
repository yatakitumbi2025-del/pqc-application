# Algorithm selection and fallback discipline

Choosing a mechanism at runtime is where availability handling quietly turns
into a security decision. A fallback that picks whatever the build happens to
offer changes the security level, the key material, and the verifier
requirements — usually without anyone noticing until a verifier rejects a
signature in the field.

## Never fall back to a different parameter set

If a task specifies ML-DSA-65 and the build does not have it, falling back to
ML-DSA-44 is not a graceful degradation. It is a different security level, a
different key size, and a different signature size, silently substituted.

The same applies across the KEM parameter sets. ML-KEM-768 and ML-KEM-512 are
not interchangeable at runtime just because both are present.

Availability fallback is only ever safe between mechanisms the design has
explicitly declared equivalent for its purposes, and that equivalence has to be
a deliberate decision recorded somewhere, not an ordering in an if-else chain.
When generating code that selects a mechanism, do not invent a fallback the
task did not ask for.

## Legacy names are different algorithms, not aliases

The unhyphenated round-3 names — Dilithium2, Dilithium3, Dilithium5,
Kyber512, Kyber768, Kyber1024 — are real names that older builds carry. They
are not spellings of the FIPS names.

Treat them as separate algorithms. A verifier expecting ML-DSA-65 should not
be assumed to accept output from a build's Dilithium3, and a design that
substitutes one for the other because both were "level 3" is making an
interoperability claim it has not tested.

This is distinct from the hyphenated forms — Dilithium-3, Kyber-768 — which
are not names at all and do not exist in any build.

If a fallback to a legacy name is genuinely intended, say plainly that it
changes what the artifact is, and that both sides of the exchange have to agree
on which one was used.

## Fail at install rather than at runtime

Mechanism availability is fixed when liboqs is compiled, so it is knowable at
install or startup time. Checking it there, and refusing to start if the
required mechanism is missing, converts a silent runtime substitution into a
loud deployment failure.

The alternative — discovering the gap on the first signing request and quietly
using something else — produces artifacts that look valid locally and fail
verification elsewhere, which is much harder to diagnose than a failed install.

Enumerate with get_enabled_sig_mechanisms() or get_enabled_kem_mechanisms() at
startup, check for the exact mechanism string the design requires, and stop if
it is absent.

## Confirming the security level of what you got

The object exposes claimed_nist_level, which is the direct way to check that
the mechanism actually constructed matches the intended security level rather
than assuming it from the name string.

This matters most when the mechanism name comes from configuration rather than
being hardcoded, since a config change can silently move the whole system to a
different level.

Log claimed_nist_level and method_name alongside alg_version when recording
what a deployment ran with. Those three together identify what actually
produced an artifact, which is the information needed later when something
fails to verify.

# Firmware and software signing: what the standards require

This is the highest-priority transition category in CNSA 2.0, because a
firmware root of trust is the hardest component to update after deployment.

## The requirement

NSA's CNSA 2.0 names **LMS** and **XMSS** (NIST SP 800-208) as the algorithms
for signing firmware and software. LMS with SHA-256/192 is the recommended
parameter set. These are stateful hash-based schemes, approved for this use
case specifically.

**ML-DSA-87** (FIPS 204) is also approved for firmware and software signing,
and is the appropriate choice for organisations whose signing workflows need
more signatures than one LMS or XMSS key tree supports, or that operate
distributed signing. Note that CNSA 2.0 permits only the ML-DSA-87 parameter
set for national security systems; ML-DSA-44 and ML-DSA-65 are not approved
there.

**SLH-DSA** (FIPS 205, formerly SPHINCS+) is standardised by NIST but is not
mandated by CNSA 2.0. It remains available as a conservative stateless option.
SLH-DSA and SPHINCS+ are the same algorithm — never present them as
alternatives to each other.

Timeline: begin transitioning immediately, prefer CNSA 2.0 where available by
2025, exclusive use by 2030.

## The operational trap: statefulness

LMS and XMSS are one-time-signature trees. Each private key can produce a
finite number of signatures, and **the signing state must never be reused**.

The classic failure is backup-and-restore. Sign five images, advancing the leaf
counter from 100 to 105, then restore the signing host from a backup taken at
100. The next five signatures reuse leaves 100–104, and reuse of a one-time
leaf breaks the scheme completely — not gradually, completely.

This is why LMS/XMSS suit firmware signing (infrequent, centrally controlled,
auditable) and are impractical for high-frequency signing. Any deployment
answer that recommends them must also say how state is persisted, who owns it,
and what happens on restore. Signing state belongs in an HSM or a
single-writer service, never on a machine that can be rolled back.

## Library reality

liboqs-python's standard wrapper exposes ML-KEM and ML-DSA-family mechanisms.
Stateful signatures are a separate SP 800-208 family and are generally not
available through it — confirm against the local build with
`oqs.get_enabled_sig_mechanisms()` and
`oqs.get_enabled_stateful_sig_mechanisms()` before promising either.

So a Python example for firmware signing will usually use ML-DSA. That is
legitimate, but say what it is: a demonstration of the signing flow. If the
target is a national security system, or the customer is following CNSA 2.0,
name LMS/XMSS as the requirement and be explicit that the demonstrated code is
not the compliant path.

## Certificate chains

Post-quantum certificate chains from public CAs are still maturing as of
mid-2026. Firmware verification usually relies on a key or chain baked into the
device rather than a public CA, so this constrains fleet management and
revocation planning more than it constrains the signing operation itself.

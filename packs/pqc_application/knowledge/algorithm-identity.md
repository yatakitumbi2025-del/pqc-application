# Algorithm identity in signed artifacts

A signed artifact that does not say which algorithm signed it can only be
verified by a party that already knows. That assumption holds until the day it
does not — a rotation, a parameter set change, a second signing service — and
then there is no way to tell a wrong-algorithm failure from a tampered file.

## Record the algorithm with every artifact

Any signed artifact with a long life should carry, alongside the signature
itself, an identifier for the signature algorithm, an identifier for the key
that signed it, and the signature length.

The algorithm identifier is what lets a verifier select the right verification
path instead of guessing. The key identifier is what makes rotation and
revocation possible — without it, there is no way to say which artifacts a
compromised key touched. The length field is what allows the format to survive
a change in algorithm without a format change.

This is cheap to add at design time and expensive to retrofit, because
retrofitting means every already-deployed verifier has to handle both the old
implicit format and the new explicit one.

## Silent algorithm switching breaks verifiers

The failure mode is asymmetric. The signing side can change algorithms in a
single deployment; the verifying side is often firmware in the field, updated
slowly or never.

So a signer that switches algorithms — because a build changed, because a
config was edited, because a fallback triggered — produces artifacts that
verify fine in the build pipeline and are rejected by devices. The signature is
valid; the verifier simply cannot parse it.

Make the algorithm a property of the key, fixed for that key's lifetime, rather
than something selected per signing operation. Changing algorithm then means
issuing a new key, which forces the rotation process to run and gives verifiers
a defined point at which to start accepting the new form.

## Rotation and dual-signing windows

Verifiers that update slowly cannot be cut over instantly, so rotation needs a
window during which both old and new are acceptable.

The usual shape is dual signing: for a period, artifacts carry signatures under
both the outgoing and incoming keys. Old verifiers check the one they know, new
verifiers check the one they know, and neither needs to be updated in lockstep
with the signing service.

The window closes when the population of verifiers that only understand the old
key has aged out — which is a hardware-lifecycle question, not a security one,
and is usually measured in years for firmware. Plan the window length from the
device refresh cycle rather than from how quickly the signing side is ready.

Dual signing costs artifact size, which interacts with any fixed-size field in
the format. That is another reason for a length-prefixed signature field rather
than a fixed one.

## Sizing fields when the algorithm can change

A fixed-size signature field encodes an assumption about the algorithm that the
format itself does not state. When the algorithm changes, the field is wrong,
and the failure appears as truncation or a parse error rather than as a
mismatch.

Prefer a length-prefixed variable field. Where a fixed field is unavoidable —
a flash layout that cannot move, for instance — size it for the largest
signature the design will ever accept, not for the one currently in use, and
record the intended maximum somewhere a future maintainer will find it.

Read the actual size from the signing implementation rather than from a
remembered figure, and check it against the field at build time so a mismatch
fails the build instead of shipping.

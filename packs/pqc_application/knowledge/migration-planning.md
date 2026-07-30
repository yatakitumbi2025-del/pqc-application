## Inventory first

Migration fails at discovery, not at configuration. Find every place
cryptography is used:

- TLS termination points, load balancers, service mesh, internal service calls
- Certificates and their issuers, key types and expiry dates
- Signed artefacts with long validity: firmware, installers, documents
- Hardcoded key sizes, buffer sizes and pinned certificates in application code
- Embedded and IoT devices that will never receive a firmware update
- Third-party APIs and SaaS dependencies whose timelines you do not control
- Hardware security modules and their firmware support for PQC algorithms

Record for each: data confidentiality lifetime, who owns it, and whether it can
be changed at all. Items that cannot be changed are the real project.

## Ordering

1. **Hybrid key exchange on externally-facing TLS.** Highest value, lowest risk,
   and it addresses the retroactive threat.
2. **Internal service-to-service TLS.** Same change, and you control both ends,
   so you can move faster.
3. **Long-lived signing keys.** Firmware and code signing where artefacts must
   verify a decade out. Consider SLH-DSA here: it is large and slow but rests
   only on hash security, which is the right trade for something that must
   survive an unknown future.
4. **Certificates.** Follow CA and browser support rather than leading it.
5. **Everything discovered in inventory that cannot be changed.** Compensating
   controls, network isolation, or replacement.

## Size consequences

Signatures growing from 64 bytes to roughly 3300 breaks assumptions that were
never written down. Certificate chains exceed buffers in embedded TLS stacks.
Some middleboxes truncate large ClientHello messages. Protocols with fixed
message limits — the 2048-byte ceiling in some financial messaging formats is
the standard example — may not accommodate any lattice signature except
FN-DSA, which is not yet a final standard.

Test with real sizes early. A migration plan that discovers this at rollout is
a migration plan that gets rolled back.

## Crypto-agility

The durable lesson is not "adopt ML-KEM" but "be able to change algorithm
without a rewrite". Algorithm identifiers in configuration rather than code,
no hardcoded key or signature sizes, negotiation rather than assumption, and a
tested rollback path. HQC exists precisely because lattices might fail; a
system that can switch is one that survives that news.

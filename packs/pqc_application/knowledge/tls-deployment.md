## The hybrid group

X25519MLKEM768 is the hybrid key-exchange group deployed by major browsers and
CDNs. It sends both an X25519 share and an ML-KEM-768 share and combines the
two secrets, so the result is at least as strong as the stronger component.
The security argument is straightforward: an ML-KEM implementation bug does not
sink the connection, and neither does a break of X25519.

Cost: roughly 1216 bytes of client key share and 1120 of server share, against
32 each for X25519 alone. Around 2.3 kB extra per handshake. On a fast link this
is invisible. On a lossy mobile link it can exceed the initial congestion window
and add a round trip.

## Version floors

- OpenSSL 3.5 or later for ML-KEM in the default provider
- nginx built against that OpenSSL, which is stricter than merely having it
  installed
- Recent Go and BoringSSL carry the hybrid groups
- Older stacks need the oqs-provider, which is a research bridge and not
  something to put in front of production traffic without deliberation

Checking the version first resolves most PQC deployment problems before any
debugging starts.

## Configuration and verification

```nginx
ssl_protocols TLSv1.3 TLSv1.2;
ssl_ecdh_curve X25519MLKEM768:X25519:secp256r1;
```

Keep the classical groups. Negotiation degrades gracefully only if there is
something to degrade to.

Verify both paths — the new group and the fallback — with `openssl s_client
-groups ...` and check the negotiated group in the output. Testing only the
happy path is how deployments break clients silently.

## What this does and does not protect

Hybrid key exchange protects confidentiality of the session against future
decryption of recorded traffic. It does nothing for authentication: the
certificate is still ECDSA or RSA, and a future quantum adversary could forge
one. That ordering is correct, because confidentiality is retroactively
attackable and authentication is not, but the distinction must be stated
plainly rather than papered over.

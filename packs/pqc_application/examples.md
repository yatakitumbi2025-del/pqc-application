### Q: How do I turn on hybrid post-quantum key exchange in nginx?

Check the version floor first — this is almost always where it fails:

```bash
nginx -V 2>&1 | grep -o 'OpenSSL[^ ]* [0-9.]*'
openssl version
```

You need OpenSSL 3.5 or later, and nginx must be *built against* it, not merely
have it installed. If `nginx -V` reports an older OpenSSL, no configuration will
help.

Then in the server block:

```nginx
ssl_protocols TLSv1.3 TLSv1.2;
ssl_ecdh_curve X25519MLKEM768:X25519:secp256r1;
```

Order matters and the fallbacks are the important part. A client offering the
hybrid group gets it; a client that has never heard of it negotiates X25519 and
connects normally. Removing the classical entries is how you break every older
client at once.

Verify from another machine:

```bash
openssl s_client -connect example.com:443 -groups X25519MLKEM768 </dev/null 2>&1 \
  | grep -i 'Negotiated TLS1.3 group'
```

Then confirm the fallback still works:

```bash
openssl s_client -connect example.com:443 -groups X25519 </dev/null 2>&1 \
  | grep -i 'Negotiated TLS1.3 group'
```

Both must succeed. One consequence to watch: the hybrid key share is roughly
2.3 kB against 64 bytes, which can push the handshake past the initial
congestion window and cost a round trip on slow links. Measure your handshake
latency before and after rather than assuming it is free.

Note what you have and have not done. This protects session confidentiality
against future decryption of captured traffic. Your certificate is still ECDSA
or RSA, so authentication remains classical. That is the correct order to do
this in, but do not describe the result as quantum-safe.

### Q: Is harvest-now-decrypt-later urgent for us?

It depends on one number: how long your data must stay confidential.

The threat is that an adversary records encrypted traffic now and decrypts it
when a capable quantum computer exists. So the question is whether your data is
still sensitive at that point.

- Session cookies, one-time codes, ephemeral API tokens — expire in hours. Not
  urgent.
- Financial records, health records, legal documents, source code, personal
  data under retention obligations — sensitive for years or decades. Urgent.
- Long-lived credentials and root key material — the worst case, because
  compromise is retroactive across everything they protected.

The rule of thumb: add your data's confidentiality lifetime to the remaining
time before capable quantum computers exist. If the sum lands before the
estimated arrival, you are already exposed and hybrid key exchange should be
scheduled now.

Signatures are a different matter. A forged signature in 2035 does not
retroactively invalidate a transaction verified in 2026. Certificate migration
should follow browser and CA support rather than leading it — with one
exception: firmware and code-signing keys that must validate artefacts a decade
from now deserve attention today.

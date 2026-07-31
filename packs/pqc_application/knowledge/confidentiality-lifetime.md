# Confidentiality lifetime and migration priority

How long data must stay secret is what sets the migration clock — not the
sensitivity of the system, not its traffic volume, and not how modern it looks.
Key exchange and signatures fall on opposite sides of this rule, and treating
them as one migration is the most common planning error.

## Why confidentiality lifetime sets the clock

Encrypted traffic can be captured today and stored until decryption becomes
possible later. Anything protected only by classical key exchange and recorded
now is exposed the moment a sufficiently capable quantum computer exists.

This means the deadline for key exchange migration is not the arrival of that
machine. It is today, for any data whose confidentiality requirement extends
past the point where such a machine might exist. Data with a twenty year
requirement is already at risk if it crosses the wire under classical-only key
exchange.

Avoid predicting when capable machines arrive. The prediction is not needed:
the planning input is the confidentiality requirement, which the organisation
already knows and controls, not a forecast it does not.

## Key exchange is urgent, signatures are not

These have opposite urgency and must be planned separately.

Key exchange protects confidentiality, and confidentiality is retroactively
breakable — captured ciphertext stays capturable. Migrate key exchange first
and everywhere, starting with anything carrying long-lived data.

Signatures protect authenticity, which is checked at verification time. A
signature verified today cannot be forged by an attacker who gains capability
tomorrow; the verification already happened. There is no harvest-now equivalent
for a signature that has already served its purpose.

The consequence: signature migration is driven by certificate lifetimes,
hardware refresh cycles, and how long an artifact must remain verifiable —
firmware that ships for a decade, or documents that must be validated years
later. It is not driven by data retention. A migration plan that cites long
data confidentiality requirements as a reason to move signatures early has
confused the two properties.

## Prioritising systems by retention

Rank systems by how long their data must stay confidential, not by how
important the system feels.

Long retention first: archives, customer records, anything with regulatory
retention measured in years, backups, and inter-site links carrying bulk
historical data. These are the harvest-now targets, and they are frequently
unglamorous systems that rank low on a conventional criticality list.

Short retention later: session data, ephemeral tokens, anything whose value
expires in hours or days. These are often the highest-traffic and
highest-visibility systems, which makes them tempting to migrate first for
demonstration purposes. That is a presentation argument, not a risk argument.

Record the confidentiality lifetime alongside each system during cryptographic
inventory. Without that field the inventory cannot produce a priority order,
and the migration ends up sequenced by whatever was easiest to change.

## Data already encrypted and at rest

Migrating key exchange protects new traffic. It does nothing for data already
sitting encrypted under classical key wrapping, which remains exposed if the
stored form was ever captured or is later obtained.

For archives with long confidentiality requirements, the remedy is
re-encryption under hybrid key wrapping rather than only changing how future
data arrives. This is expensive and slow, so it is scoped by the same
retention ranking rather than applied everywhere.

There is also a cheaper option that gets overlooked: deleting data that no
longer needs to exist. Data outside its retention requirement is a liability
with no offsetting value, and removing it is faster than re-encrypting it.
Reviewing retention policy is a legitimate part of the migration, not a
distraction from it.

# Constrained endpoints and partial hybrid deployment

Some endpoints cannot run post-quantum key exchange and will not be able to for
years — payment terminals, ATMs, embedded controllers, industrial devices, and
anything whose TLS stack is fixed in firmware. Blocking migration on those
devices stalls the entire programme, and replacing them on a security timeline
rather than a hardware timeline is rarely affordable.

## When an endpoint cannot run PQC

"Upgrade or replace the device" is a restatement of the problem, not a plan.
Estates of this kind are large, geographically distributed, and often on
depreciation schedules measured in years. Treat the constraint as fixed and
design around it.

The question to ask about each constrained leg is what data crosses it and how
long that data must stay confidential. A terminal exchanging short-lived
authorisation messages has a genuinely different risk profile from one pulling
down customer records; the first can wait for hardware refresh, the second
cannot.

This reframes the problem from a device upgrade project into a data routing
question, which is usually solvable with the hardware already in place.

## Terminating PQC at a gateway

The standard solution is partial hybrid: run post-quantum key exchange on the
segments that can support it, and terminate it at a gateway or concentrator
that the constrained devices connect to over their existing classical
transport.

This protects the long-haul and inter-site legs, which is where bulk capture is
practical, while leaving the last hop classical. An attacker capturing traffic
at scale is far more likely to be doing it on a backbone link than on the short
run between a terminal and its local concentrator.

Be precise about what this does and does not protect. The classical leg remains
exposed to anyone positioned on it, and that exposure is permanent for data
captured there. State the residual risk explicitly rather than describing the
deployment as quantum-safe. It is a scoped mitigation with a known gap, and the
gap closes when the endpoints refresh.

## Oversized handshakes and middlebox failures

Post-quantum key shares make the client's first flight substantially larger,
and some older firewalls, load balancers, and network appliances silently drop
or mangle handshakes that exceed what they expect.

The failure is confusing because it does not look like a cryptographic problem.
Connections fail or hang for a subset of clients on a subset of network paths,
with no error pointing at key exchange, and the same configuration works
perfectly in testing on a clean network.

Test on paths that traverse real production middleboxes before broad rollout,
not only in a lab. When failures appear, check whether the affected clients
share a network path rather than a TLS library — a path-correlated failure
pattern points at a middlebox rather than at the endpoint configuration.

## Planning the endpoint refresh

Constrained endpoints should be tracked as a known open gap with a closing
date, tied to the hardware replacement cycle that was going to happen anyway.

The useful step now is procurement: require post-quantum support in the
specification for anything being purchased today, so the estate stops growing
in the wrong direction while the existing devices age out. A device bought this
year without it will still be in service when the migration is supposed to be
finished.

Also ask vendors for their timelines rather than assuming firmware support will
arrive. If a vendor has no post-quantum roadmap, that is itself a procurement
finding, and it is better discovered during planning than during rollout.

# Reading a hybrid key-exchange experiment

A client can list an algorithm even if every connection it makes uses something else. This lab asks a narrower question at each step. What does the client implement? What will it offer this peer? What did the peers select? Did they finish the handshake? Which identity checks succeeded?

## Architecture

```text
Mac client                         Connection or observation
  System OpenSSH   ──────────────► SSH service (GitHub in the reported run)
  Homebrew OpenSSL ──────────────► authorized TLS endpoint
  Homebrew curl    ──────────────► authorized HTTPS endpoint
  Brave            ──────────────► browser test origin
  Tailscale        ◄─────────────► iPhone peer (reported direct LAN route)

  Local capability / policy  ─┐
  Same-run protocol fields   ─┼─► select safe fields ─► evidence register
  Operator recollection      ─┘                         with source and limits
```

Each horizontal connection is a separate experiment. The record does not establish that the HTTPS or SSH connections traversed the overlay. The repository contains documentation and review tools. It hosts no peer or intermediary service.

## Platform compatibility

| Platform | Coverage for V1.0.0 | Requirement or limitation |
| --- | --- | --- |
| macOS 27.2.1, arm64 | PASS for reviewed offline SSH and Homebrew capability checks | Run shell examples in Bash. Version and packaging affect output. |
| iPhone, iOS version and device architecture unrecorded | PASS for direct-path probes and a separately verified hybrid WireGuard session | Observed from the Mac. iOS client internals and the original status line remain unverified. |
| Other macOS versions and Intel Macs | NOT TESTED | Check the system policy path and installed client capabilities first. |
| Linux | NOT TESTED as a protocol client | Proposed port. A Linux CI runner checks repository content only. |
| Windows | NOT TESTED | Native shell syntax, trust store and client builds require separate validation. |

## Glossary

| Term | Meaning in this lab |
| --- | --- |
| KEM | A key-encapsulation mechanism lets peers establish shared key material. ML-KEM is standardized in FIPS 203. |
| Hybrid key exchange | Combines a classical component such as X25519 with a post-quantum component such as ML-KEM. SNTRUP is another post-quantum component used in the SSH tests. |
| Cryptographic agility | The ability to change algorithms while understanding policy, peer compatibility, fallback and verification. |
| Handshake | The protocol exchange that establishes keys and connection parameters. A selected-group line can appear before a subsequent failure. |
| Authentication | Evidence of a peer's identity. TLS checks server identity against a trusted chain and intended DNS name. SSH host trust and SSH user authentication are separate checks. |
| Direct route and RTT | A direct route connects peers without a relay. Round-trip time measures a probe and its reply. Neither field identifies the key exchange. |

## FAQ and troubleshooting

| Question or symptom | Interpretation and next check |
| --- | --- |
| Why keep a classical fallback? | A peer with no shared hybrid group may still connect. Inspect the selected algorithm for each session. A single-group test deliberately removes fallback for that process. |
| Why does the SSH preference differ from the capability list? | System and per-user policy can alter the order for a destination. Compare the effective and isolated queries in the validation guide. |
| SSH prints a selection then fails | Record selection only. Check the existing trusted host entry and whether an already authorized credential is available. Stop on an unexpected host key and verify it out of band. |
| TLS fails after the client lists the group | Check the exact binary and backend, peer group support, intended DNS name, local clock and trust chain. Record the exit status. Preserve certificate checks. |
| The peer is relayed or the hybrid label is absent | Record the observed route and check that both devices are online and support verbose hybrid status. Repeat once on the intended LAN. Keep the two runs separate. |
| A browser reports a secure page without a group | Record only browser success. Identify the connection origin if the browser exposes details. Never infer its group from another client. |
| Can the timings quantify PQ overhead? | The ten samples are from one reported route. A performance comparison needs a classical baseline, controlled conditions and repeated trials. |

## Standards and implementation references

- [NIST FIPS 203, ML-KEM](https://csrc.nist.gov/pubs/fips/203/final) defines the key-encapsulation primitive. Protocol integrations select their own group identifiers.
- [RFC 9846, TLS 1.3](https://www.rfc-editor.org/info/rfc9846/) describes handshakes and record protection.
- [OpenSSH post-quantum exchange](https://www.openssh.org/pq.html) explains the SSH algorithms and their version history.
- The [evidence register](evidence.md) and [validation guide](validation.md) link the relevant upstream field and command descriptions.

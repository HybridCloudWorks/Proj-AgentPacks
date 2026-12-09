# Post-quantum migration planning

This file records what NIST had published when it was checked on 2026-12-09 and gives a planning method. The field is moving quickly. Before quoting any standard, status or date to a user, retrieve the current page from https://csrc.nist.gov/projects/post-quantum-cryptography and say which document and date the statement comes from. If the page cannot be retrieved, say so and give no date.

The dates below bind United States federal agencies or describe NIST's own standards. Other organizations use them as a reference point; what binds them is their own regulator, contracts and risk decisions. Hand questions about which obligations apply to security-regulatory-obligations.

## 1. Standards state (checked 2026-12-09)

| Purpose | Standard | Algorithm | State |
|---|---|---|---|
| Key establishment | FIPS 203 | ML-KEM (derived from CRYSTALS-Kyber) | Final. The only approved post-quantum public-key key-establishment scheme at the time. NIST IR 8547 recommends ML-KEM-768 as the default parameter set |
| Digital signature | FIPS 204 | ML-DSA (derived from CRYSTALS-Dilithium) | Final |
| Digital signature | FIPS 205 | SLH-DSA (derived from SPHINCS+) | Final |
| Digital signature, stateful | SP 800-208 | LMS and XMSS, with their multi-tree variants | Final. Needs strict state management; not for general use, suited to cases such as firmware and software signing |
| Digital signature | A FIPS for a FALCON-derived algorithm (FN-DSA) | | Under development; not a final standard |
| Key establishment | A FIPS for HQC | | HQC was selected for standardization as an alternative to ML-KEM; the FIPS was under development |
| KEM usage guidance | SP 800-227 | Recommendations for key-encapsulation mechanisms, including key combiners | Cited by NIST IR 8547 as published guidance; confirm the current revision |

FIPS 203, 204 and 205 were released on 2024-08-13. Check whether further FIPS have been finalized since the date above, and whether any published standard has been revised.

Symmetric algorithms and hash functions are much less affected. NIST IR 8547 states that approved symmetric primitives with at least 128 bits of classical security are believed to meet at least its lowest post-quantum security category, and that it does not expect a transition away from them as part of this migration. Symmetric standards at the 112-bit level are to be disallowed in 2030.

## 2. Transition guidance (checked 2026-12-09)

Source: NIST IR 8547, Transition to Post-Quantum Cryptography Standards, final, October 2026 (https://csrc.nist.gov/pubs/ir/8547/final; PDF at https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf). It replaced the November 2024 draft.

- NIST will deprecate quantum-vulnerable public-key cryptography (RSA, ECDSA, EdDSA, finite-field and elliptic-curve Diffie-Hellman and MQV, RSA key establishment) after 2030 and disallow it under NIST standards and guidelines after 2035.
- The 2035 target for completing the federal migration, set by National Security Memorandum 10, remains.
- For federal agencies, Executive Order 14412 and OMB Memorandum M-26-15 (2026-06-24) require high value assets and high impact systems to adopt post-quantum key establishment by 2030-12-31 and post-quantum digital signatures by 2031-12-31, with the same priority for other systems holding highly sensitive data. Under Executive Order 14306 and M-26-15, agencies must support TLS 1.3 no later than 2030-01-02.
- Application-specific guidance may require quantum-resistant key establishment earlier than the general dates, because of "harvest now, decrypt later" collection. TLS and IKE are named as early priorities.
- Hybrid solutions (a post-quantum algorithm combined with a classical one) are described as a possible temporary measure that adds complexity. A hybrid key-establishment mode can be FIPS 140-validated when at least one component is an approved scheme.
- The next revision of SP 800-52 is expected to carry guidance on quantum-resistant key establishment in TLS.

On 2026-12-03 NIST published a statement (https://www.nist.gov/pqc links to it) saying it remains confident in its post-quantum standards, that organizations should accelerate their planned transition starting with high-risk and critical systems, and that it will soon publish a revised, more aggressive deprecation timeline. Treat the dates above as the published position on the check date and expect them to move earlier. Retrieve the current timeline before using any date in a plan.

## 3. Planning method

1. **Set the drivers.** For each data class record how long it must stay confidential and how long signatures over it must stay trustworthy. Data that must stay secret beyond the expected arrival of a cryptanalytically relevant quantum computer is already exposed to capture-now, decrypt-later collection when it crosses a network under classical key establishment.
2. **Build the cryptographic inventory.** For every use of public-key cryptography record: system, owner, purpose (key establishment, signature, certificate, code signing, token signing, key wrapping), algorithm and key size, protocol and version, library or module and version, hardware dependency (HSM, smart card, TPM, network appliance), external party, and whether the choice is configurable. Sources: configuration reads, certificate inventories, code and dependency scans, vendor statements. Mark each entry with its evidence level.
3. **Prioritize.**

   | Priority | What | Why |
   |---|---|---|
   | 1 | Key establishment protecting long-lived confidential data in transit (TLS, VPN and IKE, SSH, message-level encryption) | Exposed to capture today |
   | 2 | Long-lived roots of trust: certificate authority hierarchies, code and firmware signing, identity credentials | Long replacement cycles; hardware and ecosystem dependencies |
   | 3 | Key wrapping and data-at-rest schemes that use public-key wrapping for long-retained data | Stored ciphertext outlives the algorithm |
   | 4 | Short-lived authentication and signatures | Lower exposure; follows ecosystem support |

4. **Assess agility and dependencies.** For each inventory entry: can the algorithm change by configuration? Does the library version support the standardized algorithms? Do the HSM, the key management service, the certificate authority, load balancers, CDNs, service mesh and clients support them? What do larger keys, ciphertexts and signatures do to message sizes, handshakes and stored formats? Which partners must change at the same time?
5. **Check provider and vendor support.** Retrieve each provider's current documentation for post-quantum support in its TLS endpoints, key management service, certificate service and VPN, and each vendor's roadmap. Record the date and the exact claim. Do not assume support from an announcement.
6. **Choose the approach per use.** Decide between hybrid and pure post-quantum key establishment according to the governing guidance, protocol support and the complexity the team can operate. Use standardized algorithms from validated modules. Do not deploy experimental implementations or non-standard parameter sets in production.
7. **Sequence the work.** Fix prerequisites first: TLS 1.3 everywhere, removal of 112-bit algorithms and SHA-1, automated certificate issuance and rotation, and algorithm choices moved from code to configuration. Then pilot, measure, roll out by priority, and retire the classical path.
8. **Govern.** Name an owner, record each planned exception in the RISK-REGISTER with an expiry, and re-check standards and timelines on a schedule. Hand the recurring check to security-operations-cadence.

## 4. What the plan must not claim

- That a system "is quantum-safe" on the basis of a configuration option. State what algorithm is negotiated on which path and the evidence level.
- That an algorithm is approved when its standard is a draft or under development.
- A deadline that was not retrieved from its issuing body on the day it is quoted.
- That symmetric encryption at rest with a 256-bit key needs replacement. Review the public-key wrapping and key exchange around it instead.

## 5. Evidence for the plan

| Claim | Evidence needed | Level |
|---|---|---|
| The inventory is complete for a system | Configuration reads, code and dependency scan, certificate list, owner confirmation | configuration, static, stated |
| A path negotiates a post-quantum or hybrid key exchange | Service configuration showing the enabled groups; a handshake capture from an authorized test for a `tested` claim | configuration or tested |
| A module is validated for the algorithm | The validation certificate entry retrieved from the NIST validation program site | documented |
| A provider service supports the algorithm | The provider documentation page, with date | documented |

A handshake test against a live endpoint is an active test and needs rules of engagement.

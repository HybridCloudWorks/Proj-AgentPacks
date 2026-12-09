# Provenance, SBOM and signing reference

Version facts below were checked on 2026-12-09. Re-check each before relying on it: https://slsa.dev/spec/ for SLSA, https://cyclonedx.org/ and https://spdx.dev/ for SBOM formats.

## SLSA tracks and levels (specification version 1.2)

Version 1.2 was the approved version on the date checked. It added the Source track to the Build track that version 1.0 and 1.1 defined. Read the requirement pages of the current version for the exact wording; the summaries below are this pack's paraphrase.

### Build track

| Level | Short name | What to look for as evidence |
|---|---|---|
| Build L0 | No guarantees | Nothing; the absence of SLSA |
| Build L1 | Provenance exists | A provenance document is produced for each artifact, describing how it was built, and is distributed with it |
| Build L2 | Hosted build platform | The build ran on a hosted platform that generated and signed the provenance itself; consumers can verify the signature |
| Build L3 | Hardened builds | The platform isolates builds from each other and keeps signing material out of reach of user-defined build steps, so provenance cannot be forged by the build |

### Source track

| Level | Short name | What to look for as evidence |
|---|---|---|
| Source L1 | Version controlled | Source is kept in a version control system with identifiable revisions |
| Source L2 | History and provenance | Branch history is continuous, immutable and retained, and the platform issues attestations for new revisions |
| Source L3 | Continuous technical controls | The platform enforces the organization's declared technical controls on protected references |
| Source L4 | Two-party review | Changes to protected branches require review by two trusted people |

### Assessing a level

1. State the specification version and the track.
2. For the claimed level, list each requirement from the specification and the evidence for it: platform documentation for platform properties, configuration for settings, and an actual provenance document for content.
3. Open a real provenance attestation for a recent release. Check that the subject digest matches the artifact, the builder identity is the expected one, the source repository and revision are the expected ones, and the build parameters contain nothing unexpected.
4. Check who verifies. A level describes what is produced; the control is the verification step at deploy or admission that rejects artifacts with missing or unexpected provenance.
5. Record the level as "established", "claimed, not established" or "not met", never as a certification.

## SBOM

| Topic | Guidance |
|---|---|
| Formats | CycloneDX (specification 1.7 on the date checked, also published as an Ecma standard) and SPDX (3.0 line on the date checked; an earlier version is the ISO/IEC 5962:2021 text). Record format and version in every SBOM |
| When to generate | At build time from the resolved dependency set, per artifact, not once per repository from manifests alone |
| Minimum content to check | Supplier, component name, version, unique identifier (package URL or similar), dependency relationships, author of the SBOM, timestamp, and component hashes where available. Compare with the minimum elements your customers or regulators require, retrieved from their current text |
| Coverage | Includes transitive dependencies, the base image and operating system packages for containers, and vendored code |
| Integrity | The SBOM is signed or attached as an attestation to the artifact digest it describes |
| Use | Fed to vulnerability matching on a schedule, so new advisories are found for already-shipped artifacts. Hand matches to vulnerability-management-operations |
| Exploitability statements | Where a listed vulnerability does not affect the product, record a VEX-style statement with justification instead of deleting the component |

SBOM review questions: does the component count roughly match the lockfile, are there components with no version, are there duplicate components at different versions, and does the SBOM describe the artifact actually deployed (same digest)?

## Dependency controls

- Lockfile committed; the build fails if the lockfile and manifest disagree.
- Pin by exact version, and by content hash or digest where the ecosystem supports it; base images pinned by digest.
- Internal package names are reserved or scoped so a public registry cannot supply a same-named package; registry resolution order is explicit.
- Only approved registries or a proxy repository are reachable from builds.
- New dependencies are reviewed for maintenance status, publisher, install-time scripts and license before adoption.
- Automated update proposals arrive as reviewed changes with tests, not as unattended merges to release branches.
- Unusual signals worth a closer look, without installing the package: a name one edit away from a popular package, a very recent first publication, a version far above the internal one, install scripts that fetch or execute remote content, or an abrupt maintainer change.

## License review

Record for each component the declared license, whether it is on the organization's allowed, restricted or prohibited list, and any obligation that follows from how the software is distributed. This is input for the organization's legal reviewer; it is not legal advice.

## Signing and verification

| Question | Expected |
|---|---|
| What is signed? | The artifact digest (container image, package, binary), plus attestations for provenance and SBOM |
| With what identity? | A short-lived certificate bound to the pipeline's workload identity (keyless signing) or a key held in a key management service; no private key stored as a pipeline secret where avoidable |
| Is signing recorded? | An entry in a transparency log or an internal equivalent, so signing events can be audited |
| Who verifies, and where? | Deployment tooling or cluster admission verifies the signature and the expected signer identity and issuer before running the artifact |
| What is pinned at verification? | The exact signer identity (repository and workflow or builder) and issuer; "any valid signature" is not sufficient |
| What happens on failure? | Deployment is refused and the event is logged and alerted |
| Key and identity lifecycle | Rotation, revocation and a documented response if the signing identity is compromised |

Verification of a named artifact with an installed tool reads the registry and, by default in keyless mode, queries a public transparency log. It is Level 1 only with no transparency-log or other external lookup (a supplied key or an offline bundle, against a registry the user named); otherwise it is Level 2, because it sends the artifact's hashes to an external service. The command shape is, for example, `cosign verify --certificate-identity <expected identity> --certificate-oidc-issuer <expected issuer> <image>@<digest>`. Confirm flags against the installed version's help, and never weaken the identity match to make verification pass.

## Registry controls

Immutable tags or digest-only deployment for release artifacts, push rights limited to the pipeline identity, pull rights limited to the environments that need them, vulnerability scanning on push and on schedule, retention rules that keep what is deployed, and audit logging of pushes and deletions.

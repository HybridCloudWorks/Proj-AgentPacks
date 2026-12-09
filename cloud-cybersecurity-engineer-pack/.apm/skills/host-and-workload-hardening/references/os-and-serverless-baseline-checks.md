# Operating system and serverless baseline checks

Use with workflow steps 4 and 10 in `SKILL.md`. This file gives the checks by benchmark section and the evidence each one needs. It carries no benchmark item numbers on purpose: item numbers and required values change with every benchmark release, so take them from the benchmark or STIG version named in the baseline statement, retrieved on the assessment date.

How to read the evidence columns:

- "Scan item" means the result for that item in a benchmark scan report that names the scanner, the content version, the host and the date. That is `configuration` evidence for the host scanned.
- "Image definition" means the build script, template or desired-state code for the image. That is `static` evidence: it shows what the image should contain, not what running hosts contain.
- A setting read by logging in to a host, or by a script sent through a run-command channel, is Level 2 and is not collected by this skill without explicit approval.
- A section with no scan result and no image definition is `Not Assessed`, with the evidence request written out.

## 1. Linux baseline by section

| Section | What to check | Evidence that supports a conclusion | Common gap |
|---|---|---|---|
| Filesystem and partitions | Separate mounts with restrictive options for temporary and variable data where the baseline asks; unused filesystem modules disabled; removable media handling | Scan items for mount options and kernel modules; image definition | Options set in the image but dropped by a later mount unit |
| Software and updates | Package sources limited to approved, signed repositories; signature checking on; no unsupported release | Scan items; repository configuration in the image definition; inventory OS versions against the vendor lifecycle page read on the day | Third-party repositories added by application teams |
| Services | Only services the role needs are installed and enabled; no legacy clear-text services; time synchronization configured | Scan items; the provider inventory service's package and service list | Compilers, debuggers or desktop packages left on production images |
| Network parameters | Forwarding and redirect handling off unless the host routes; source routing rejected; reverse path filtering; host firewall on with default deny for inbound | Scan items for kernel network parameters and the firewall ruleset | Host firewall disabled because the cloud security group is treated as enough; record that as a decision needing an approved deviation |
| Mandatory access control | SELinux or AppArmor installed, enabled and enforcing, with no broad unconfined exceptions | Scan items; the boot configuration in the image definition | Set to permissive during a past incident and never restored |
| Authentication and accounts | Password policy and lockout where passwords exist; no accounts with empty passwords; no extra accounts with user id 0; system accounts non-login; inactive accounts locked | Scan items; account inventory from the scan or the inventory service | Local accounts created by hand outside the identity system |
| SSH daemon | Key or certificate authentication only; no direct root login; protocol and algorithm settings per the baseline; idle timeout; access limited to named groups | Scan items for the daemon settings; the effective configuration captured by the scan, not only the main file, because drop-in files override it | A drop-in file that re-enables password authentication |
| Privilege escalation | Elevation through a logged mechanism; no passwordless blanket rules for interactive users; the elevation log is forwarded | Scan items; the elevation rules in the image definition | Blanket rules added for automation accounts that people also use |
| Audit and logging | Audit daemon installed and running; rules cover identity changes, privilege use, time changes, module loading and access failures; logs are size-managed and forwarded off the host; audit configuration is immutable until reboot where the baseline asks | Scan items; log agent configuration; a sample of received events in the central store for the host (H10 in the evidence checklist) | Rules present but the forwarder not shipping the audit log |
| File permissions and integrity | Permissions on account, credential and boot files; no unowned files; world-writable locations controlled; file integrity monitoring on system paths with results reviewed | Scan items; the integrity tool's configuration and its most recent report date | Integrity monitoring installed with no one receiving the result |
| Disk encryption | Volumes encrypted with a key the organization controls where the data classification requires it | Provider volume attributes read through the management API (`configuration`); this is not a host-level check | Root volumes encrypted, attached data volumes not |

## 2. Windows Server baseline by section

| Section | What to check | Evidence that supports a conclusion | Common gap |
|---|---|---|---|
| Account policies | Password, lockout and Kerberos policy as the baseline sets; local administrator account renamed or disabled, with a managed unique password per host where one exists | Scan items; resultant policy report exported by the platform team | Domain policy correct, local accounts outside it |
| User rights and local groups | Membership of local Administrators and Remote Desktop Users limited to named groups; sensitive rights (debug programs, act as part of the operating system, log on as a service) limited | Scan items; group membership from the inventory service | Application service accounts in local Administrators |
| Security options | Legacy authentication protocols and anonymous enumeration off; SMB signing; credential protection features on where the hardware and image support them | Scan items | Legacy protocol left on for one old integration without a recorded deviation |
| Remote access | RDP limited to brokered access, network-level authentication required, strong transport security; remote management listeners restricted and encrypted | Scan items; provider network rules for the management ports (hand exposure to network-security-assessment) | RDP reachable from wide internal ranges |
| Host firewall | All three profiles on, default deny inbound, logging of dropped packets where the baseline asks | Scan items | Firewall off on the domain profile |
| Advanced audit policy and event forwarding | Subcategory auditing for logon, account management, privilege use, process creation and policy change; command-line capture in process creation events; script block logging; log sizes; forwarding to the central store | Scan items; forwarder configuration; a sample of received events for the host | Policy set, forwarder subscription missing the security log |
| Services, roles and features | Only required roles and features installed; unneeded services disabled; no legacy file-sharing protocol version | Scan items; role and feature list from the inventory service | Web server role left from a past use |
| Endpoint protection | Anti-malware active with real-time protection, tamper protection and current content; attack surface reduction or application control in the mode the baseline requires | Agent console export per host (H9); scan items | Rules in audit mode for years |
| Updates | Update source is the approved service; compliance against policy; pending reboots | Patch service compliance report (H6, H7) | Hosts that report compliant but have a reboot pending for weeks |
| Disk encryption | Operating system and data volumes encrypted per classification | Provider disk attributes, or the scan item for in-guest encryption | In-guest encryption suspended after an update |

## 3. Judging benchmark results

1. Confirm the scan content version matches the baseline statement. A different version is a process finding and the results are read with that caveat.
2. Read results by section, not by overall percentage. A 95 percent pass rate with the audit section failing is worse than 85 percent with cosmetic failures.
3. Match every failed item to a remediation ticket or an approved deviation with owner, reason and expiry. An item with neither is a finding.
4. Compare the same items across the fleet. One item failing on every host built from one image points to the image pipeline, and is one finding with one owner.
5. Check the scan's coverage against the reconciled inventory. Hosts never scanned are reported as unmanaged, not as passing.
6. Record the age of each result. A result older than the patch cycle is stale and supports no current-state conclusion.
7. Never restate a benchmark's required value from memory. Quote it from the benchmark version in use, or cite the item and leave the value to the document.

## 4. Serverless function checks

Applies to functions and request-driven container services. Every configuration read uses a names-only projection for environment settings; an unfiltered describe returns values and is Level 2.

| # | Check | Evidence that supports a conclusion | Evidence level | What a failure means |
|---|---|---|---|---|
| S1 | Runtime is within the provider's support schedule | Runtime per function from a configuration export, compared with the provider's runtime support page read on the day | `configuration` | Security patches for the runtime have stopped or will stop on a known date |
| S2 | One execution identity per function, with permissions limited to what the code calls | The attached role or service account and its policies; no wildcard actions on wildcard resources; no shared default identity | `configuration` | A flaw in one function reaches the data of others |
| S3 | Who can invoke it is deliberate | The resource policy or invoker bindings, the function URL or HTTP trigger authentication setting, and the API gateway authorizer in front of it | `configuration` | Unauthenticated invocation of a function that was meant to be internal |
| S4 | Event sources are the expected ones | Event source mappings and triggers, with the source resource's own access policy | `configuration` | An attacker-writable queue, bucket or topic drives the function |
| S5 | No plaintext secrets in configuration | Environment variable names and secret-store references, never values; a pattern check on names such as key, token, password and secret | `configuration` | Anyone with read access to configuration holds the secret |
| S6 | Network placement and egress match the data it handles | Network attachment, egress setting and the egress rules of that network | `configuration` | A function with sensitive access can send data anywhere |
| S7 | Timeout, memory and concurrency are bounded | The function's limits and any reserved or maximum concurrency | `configuration` | Cost or availability impact from a flood of invocations |
| S8 | Code comes from a controlled source | Code signing configuration or deployment source restrictions; who holds permission to update function code or configuration | `configuration` | Anyone with the update permission replaces the code and inherits the execution identity |
| S9 | Dependencies and layers are scanned and pinned | The dependency scan result for the deployed package version; layer or extension versions and their owners | `static` | A vulnerable or replaced dependency runs with the function's identity |
| S10 | Invocations and configuration changes are logged | Log group or sink per function with retention; control-plane audit events for update and permission changes reaching the central store | `configuration` | An abused function leaves no usable record |
| S11 | Old versions and aliases are controlled | Published versions, aliases and traffic weights; versions still invocable through a public trigger | `configuration` | A retired, vulnerable version stays reachable |
| S12 | Temporary storage and input are treated as untrusted | Code review notes from application-security-assessment for input validation and for data left in temporary storage between invocations | `static` | Injection through event data; data leaking between invocations |

Hand-offs for failures: S2 to identity-and-privileged-access-security, S3 and S4 to api-security-assessment or network-security-assessment depending on the entry point, S5 to data-protection-and-cryptography, S8 and S9 to software-supply-chain-and-pipeline-security, S10 to security-monitoring-and-detection-engineering, S12 to application-security-assessment.

## 5. What these checks do not show

- A passing scan shows the host met the benchmark items on the scan date. It does not show the host stays that way; drift detection (workflow step 9) covers that.
- An image definition shows intent. Only a scan or a management-service read of running hosts shows state.
- A function configuration export shows settings. It does not show what the code does with its permissions; that is application-security-assessment.
- None of these checks exercises a weakness. Confirming exploitability is authorized testing under penetration-testing-methodology.

# Applicability method and register fields

This is a screening method. It produces candidates and questions for the person who makes the legal call. It does not produce a legal conclusion.

## Screening questions

Answer each with the fact, its source and its evidence level. "Unknown" is an acceptable answer and becomes an action.

### Sector

- Is the entity, or any customer it serves as a supplier, in financial services, healthcare, energy, transport, water, digital infrastructure, telecommunications, public administration, defence, education or another regulated sector?
- Does a sector regulator supervise it directly (banking, securities, insurance, health, energy, communications, aviation)?
- Is it a designated or self-identified critical infrastructure operator in any country?
- Does it provide ICT services to financial entities in the EU, or cloud, data centre, managed service or managed security services in the EU?

### Geography

- Where are the legal entities established, and where are their main establishments?
- In which countries and US states do customers, users, employees and data subjects live?
- Where are services offered or marketed, regardless of where the servers are?
- Where is data stored and processed, including by providers and support staff?

### Data type

- Personal data; special categories (health, biometric, children's data and similar).
- Protected health information handled for a US covered entity or as a business associate.
- Payment card account data.
- Non-public personal financial information of consumers.
- Government data: federal contract information, controlled unclassified information, agency data.
- Material non-public business information of a listed company.

### Entity type

- Publicly listed, or a foreign private issuer with US-listed securities?
- Controller, processor, or both, for each processing activity?
- Size against the thresholds a law uses (headcount, turnover, number of consumers or records).
- Manufacturer, importer or distributor of hardware or software products placed on the EU market?
- A government contractor or subcontractor?

### Contract

- Customer agreements: security schedule, audit rights, incident notice period, named standards.
- Data processing agreements: notice "without undue delay" or a fixed number of hours.
- Card brand and acquirer terms: validation level, incident notice, forensic investigator.
- Government clauses: safeguarding and incident reporting clauses.
- Cyber insurance: notice conditions, approved vendors, consent before incurring costs.
- Provider terms: what the cloud provider promises to tell you, and when.

## Candidate map

A starting map from screening answers to candidates. Confirm each on the issuer's site.

| If the answer includes | Consider |
|---|---|
| Personal data of people in the EU or EEA, or an EU establishment | GDPR Articles 32 to 34; national law |
| An EU entity in an Annex I or II sector, or a digital infrastructure or managed service provider | NIS2 as transposed in each member state |
| An EU financial entity, or an ICT provider to one | DORA |
| Products with digital elements sold in the EU | Cyber Resilience Act |
| Securities registered with the US SEC | SEC cybersecurity disclosure rules |
| US critical infrastructure sectors | CIRCIA (check whether the final rule is in effect), sector rules |
| US health data for covered entities | HIPAA Security and Breach Notification Rules |
| Payment card data | PCI DSS through contract |
| US consumer financial data held by a non-bank institution | GLBA Safeguards Rule |
| Personal data of residents of US states | State breach notification and privacy laws |
| A supervised financial, energy, communications or transport entity | The sector regulator's own rules |
| US defence contracts | Defence contract safeguarding and reporting clauses |
| Other countries | The national data protection and cybersecurity laws of each; counsel identifies them |

The map is not complete. Many countries outside the EU and US have breach notification and cybersecurity laws. Ask counsel for each country in the geography answers.

## Obligations register fields

| Field | Content |
|---|---|
| `id` | OBL-001, stable |
| `obligation` | Short name |
| `citation` | Instrument, article or section, and any implementing act |
| `source_url` | The issuer's page |
| `source_checked` | Date the page was read |
| `status_in_force` | In force, applies from (date), proposed, or suspended, as the source states |
| `jurisdiction` | Country, state or supranational |
| `binds` | The legal entity and role (controller, processor, registrant, manufacturer) |
| `screening_basis` | Which screening answers made it a candidate |
| `applicability` | `applies`, `does not apply`, `undetermined` |
| `applicability_decided_by` | Name or role, and date; empty while undetermined |
| `requirement_type` | Security measures, incident reporting, breach notification, disclosure, testing, governance |
| `trigger` | The event that creates the duty, in the source's terms |
| `clock_start` | What starts the deadline |
| `deadline` | The period, and any staged reports |
| `recipient` | Authority, customer, individual, market |
| `content_expected` | What the report or control must contain |
| `evidence_expected` | What shows the duty was met |
| `owner` | Internal person accountable for performance |
| `legal_decision_owner` | The person who decides applicability and whether to notify |
| `related_controls` | CONTROL-MAP references |
| `national_variation` | Known differences, or "confirm per jurisdiction" |
| `notes` | Pending amendments, overlaps, assumptions |

Rules:

- One row per obligation and legal entity. Do not merge two laws into one row because their deadlines match.
- `deadline` and `trigger` are copied from the source or closely paraphrased, with the article number.
- A row without `source_url` and `source_checked` is a draft and is labelled so.
- `applicability` on a legal question changes only with a named decider.

## Who usually decides

| Question | Usual decision owner |
|---|---|
| Is the entity in scope of a law | General counsel or external counsel |
| Is this a personal data breach, and is it notifiable | Data protection officer with counsel |
| Is the incident material for securities disclosure | Disclosure committee or board, with counsel |
| Is this a reportable incident under a sector rule | Compliance officer with counsel |
| Do we notify customers under contract | Counsel with the account owner |
| Do we involve law enforcement or the insurer | Counsel and the executive incident lead |

Record the actual names for the organization; these are defaults to ask about.

## Review triggers

- A new country, sector, product, data type or major customer.
- An application date in the watch list arrives.
- An amendment is adopted, or a proposal is withdrawn.
- A merger, listing or change in entity size.
- After every incident, to correct triggers and owners that proved wrong.

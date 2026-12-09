# Risk matrix and scales

These defaults follow the exemplary scales in NIST SP 800-30 Rev. 1 (Guide for Conducting Risk Assessments,
September 2012, checked on csrc.nist.gov on 2026-12-09). The publication says its scales are starting points
to tailor. If the organization has its own scales, use those and record the mapping. Confirm the current
edition before citing a table number.

## Five-level scale

Both likelihood and impact use: Very Low, Low, Moderate, High, Very High. `risk_score.py` also accepts the
numbers 1 to 5, the abbreviations VL, L, M, H, VH, and "Medium" for Moderate.

## Likelihood guide

Overall likelihood combines two judgments: that the event starts, and that it causes harm once started.

| Rating | Adversarial event | Non-adversarial event | Harm once started |
|---|---|---|---|
| Very High | Almost certain to be attempted | More than 100 times a year | Almost certain |
| High | Highly likely to be attempted | 10 to 100 times a year | Highly likely |
| Moderate | Somewhat likely | 1 to 10 times a year | Somewhat likely |
| Low | Unlikely | Less than once a year, more than once in 10 years | Unlikely |
| Very Low | Highly unlikely | Less than once in 10 years | Highly unlikely |

Cloud factors that raise likelihood: reachable from the internet, long-lived credentials, permissions wider
than the task, no multi-factor authentication on a privileged path, a known exploited vulnerability, a public
exploit, weak or absent detection. Factors that lower it: a control with `tested` or `observed-over-time`
evidence, short-lived credentials, segmentation that was verified, detection with a rehearsed response.

## Impact guide

Rate the highest credible harm across these dimensions and name the dimension that set the rating.

| Rating | Operations | Data | Legal and regulatory | Recovery |
|---|---|---|---|---|
| Very High | Multiple critical services lost | Bulk regulated or secret data exposed or corrupted | Reportable breach with penalties likely | Weeks, or data unrecoverable |
| High | One critical service lost or badly degraded | Significant sensitive data exposed | Reportable breach likely | Days |
| Moderate | Important service degraded | Limited sensitive data exposed | Contract or audit consequence | Within a day |
| Low | Minor degradation | Internal data only | Internal reporting only | Hours |
| Very Low | Negligible | No sensitive data | None | Negligible |

Replace the descriptors with the organization's own thresholds (revenue, record counts, outage minutes) when
they exist, and record them in the assessment report.

## Risk level matrix

Rows are overall likelihood, columns are impact. This is the matrix `risk_score.py` applies.

| Likelihood \ Impact | Very Low | Low | Moderate | High | Very High |
|---|---|---|---|---|---|
| Very High | Very Low | Low | Moderate | High | Very High |
| High | Very Low | Low | Moderate | High | Very High |
| Moderate | Very Low | Low | Moderate | Moderate | High |
| Low | Very Low | Low | Low | Low | Moderate |
| Very Low | Very Low | Very Low | Very Low | Low | Low |

The matrix weights impact more than likelihood: a Very High likelihood of a Low impact event is still Low.
If the organization prefers a symmetric matrix, document the difference and do not mix results from both.

## Suggested response by level

These are defaults to propose. The organization's risk appetite statement overrides them.

| Level | Response | Acceptance authority to propose |
|---|---|---|
| Very High | Treat now; interim compensating control at once | Executive accountable for the business line |
| High | Treatment plan with dates | Senior risk owner, with security leadership consulted |
| Moderate | Treat within the normal planning cycle, or accept with expiry | System or service owner |
| Low | Accept or treat opportunistically | System owner |
| Very Low | Record and monitor | System owner |

Acceptance periods should be short for higher levels. Twelve months is a common ceiling; propose a shorter
period for High and Very High, and tie expiry to a planned change where one exists.

## Mapping finding severity to risk

A finding's severity describes the weakness. Risk also needs the asset's value and the threat. A `Critical`
finding on an isolated test system can be Moderate risk; a `Medium` finding on the identity provider can be
High. Rate risk separately and reference the finding ids. A CVSS score is an input to likelihood and technical
impact, recorded with its version and vector, and never the risk level on its own.

## Quantitative estimation

Use it when there is data to support it: incident history, loss records, industry frequency data with a
stated source, or calibrated estimates from named experts.

1. Define the loss event precisely (asset, threat, effect).
2. Estimate frequency per year as a range: minimum, most likely, maximum.
3. Estimate loss per event as a range, split into primary loss (response, replacement, lost productivity) and
   secondary loss (fines, legal cost, customer loss).
4. Combine the ranges, by simulation where a tool is already available or by reporting low, likely and high
   products, and state the result as an annualized loss range.
5. Compare a treatment by its cost against the reduction in that range.
6. Record every assumption and the source of every number. A figure without a source is `stated` evidence.

The classic single-point form, annualized loss expectancy equals single loss expectancy times annual rate of
occurrence, is acceptable only as a rough illustration; report ranges for decisions. For a full method, see
the Open FAIR standard from The Open Group and confirm its current version before citing it.

## Common rating errors

- Rating the worst imaginable outcome instead of the highest credible one.
- Counting a control that exists only on paper as fully effective.
- Rating a category ("ransomware") instead of a specific event on a specific asset.
- Averaging several different events into one entry.
- Lowering likelihood because the event has not happened yet, with no control to explain why.
- Treating "transfer" as removing accountability. The organization still owns the risk to its customers.

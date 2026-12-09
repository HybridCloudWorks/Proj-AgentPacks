"""Tests for scope_guard.py: rules-of-engagement validation and the in-scope decision. Offline, fixed times only."""
from __future__ import annotations

import json
import tempfile
import unittest

from support import call, call_legacy_console, fixture, load, run, write_json

guard = load("scope_guard")
INSIDE = "2026-12-15T10:00:00-06:00"
NEVER_PERMITTED = ("denial-of-service", "destructive-action", "malware-deployment", "self-propagating-code",
                   "third-party-testing", "provider-infrastructure-testing")


def rules(document=None):
    parsed, errors, warnings = guard.load_rules(fixture("rules-of-engagement.valid.json") if document is None else document)
    return parsed, errors, warnings


def in_scope(target: str, at: str | None = INSIDE, technique: str | None = "port-scan", document=None) -> bool:
    parsed, errors, _ = rules(document)
    assert not errors, errors
    return guard.decide(parsed, target, at, technique)[0]


def reasons(target: str, at: str | None = INSIDE, technique: str | None = "port-scan") -> str:
    return " | ".join(guard.decide(rules()[0], target, at, technique)[1])


def h4_document() -> dict:
    """One host with an excluded path, and a listed wildcard with one excluded name: the cases from the review."""
    document = fixture("rules-of-engagement.valid.json")
    document["targets"]["hostnames"] = ["app.example.com", "*.example.com"]
    document["targets"]["urls"] = []
    document["exclusions"]["hostnames"] = ["admin.example.com"]
    document["exclusions"]["urls"] = ["https://app.example.com/admin"]
    return document


def verdict(document: dict, target: str) -> tuple[bool, str]:
    parsed, errors, _ = guard.load_rules(document)
    assert not errors, errors
    allowed, why = guard.decide(parsed, target, INSIDE, "port-scan")
    return allowed, " | ".join(why)


class ValidateTests(unittest.TestCase):
    def errors_for(self, change) -> list[str]:
        document = fixture("rules-of-engagement.valid.json")
        change(document)
        return rules(document)[1]

    def test_valid_fixture_has_no_errors_or_warnings(self):
        _, errors, warnings = rules()
        self.assertEqual(([], []), (errors, warnings))

    def test_each_documented_defect_is_reported(self):
        def drop(*path):
            def change(doc):
                for key in path[:-1]:
                    doc = doc[key]
                del doc[path[-1]]
            return change

        def put(value, *path):
            def change(doc):
                for key in path[:-1]:
                    doc = doc[key]
                doc[path[-1]] = value
            return change

        cases = [
            ("engagement_id missing", drop("engagement_id"), "engagement_id: required"),
            ("engagement_id placeholder", put("TBD", "engagement_id"), "engagement_id: required"),
            ("authorizer missing", drop("authorizer"), "authorizer.name: required"),
            ("authorizer role blank", put(" ", "authorizer", "role"), "authorizer.role: required"),
            ("authority statement placeholder", put("n/a", "authorizer", "statement_of_authority"),
             "authorizer.statement_of_authority: required"),
            ("targets not an object", put([], "targets"), "targets: must be an object"),
            ("a target list missing", drop("targets", "urls"), "targets.urls: must be a list"),
            ("network does not parse", put(["192.0.2.0/33"], "targets", "cidrs"), "targets.cidrs[0]: cannot be parsed"),
            ("hostname without a dot", put(["intranet"], "targets", "hostnames"), "targets.hostnames[0]: cannot be parsed"),
            ("URL with credentials", put(["https://user:pw@api.example.com/"], "targets", "urls"),
             "targets.urls[0]: cannot be parsed"),
            ("URL with another scheme", put(["ftp://files.example.com/"], "targets", "urls"),
             "targets.urls[0]: cannot be parsed"),
            ("account id malformed", put([{"provider": "aws", "id": "1234"}], "targets", "cloud_accounts"),
             "targets.cloud_accounts[0]: needs a provider"),
            ("account without provider", put([{"id": "111122223333"}], "targets", "cloud_accounts"),
             "targets.cloud_accounts[0]: needs a provider"),
            ("exclusions key missing", drop("exclusions"), "exclusions: required"),
            ("exclusion entry does not parse", put(["not a network"], "exclusions", "cidrs"),
             "exclusions.cidrs[0]: cannot be parsed"),
            ("no target at all", put({"cidrs": [], "hostnames": [], "urls": [], "cloud_accounts": []}, "targets"),
             "targets: at least one target is required"),
            ("time zone missing", drop("window", "timezone"), "window.timezone: required"),
            ("start missing", drop("window", "start"), "window.start and window.end: required"),
            ("end does not parse", put("next Friday", "window", "end"), "window.start and window.end: required"),
            ("end before start", put("2026-12-01T08:00:00-06:00", "window", "end"), "window: end must be later than start"),
            ("no permitted technique", put([], "permitted_techniques"), "permitted_techniques: must be a list"),
            ("technique not hyphenated lower case", put(["Port Scan"], "permitted_techniques"),
             "permitted_techniques[0]: technique classes are lower-case words"),
            ("prohibited list missing", drop("prohibited_techniques"), "prohibited_techniques: must be a list"),
            ("data classification missing", drop("data_handling", "classification"), "data_handling.classification: required"),
            ("data storage missing", drop("data_handling", "storage"), "data_handling.storage: required"),
            ("data retention missing", drop("data_handling", "retention"), "data_handling.retention: required"),
            ("sensitive data rule missing", drop("data_handling", "sensitive_data_rule"),
             "data_handling.sensitive_data_rule: required"),
            ("no emergency contact", put([], "emergency_contacts"), "emergency_contacts: at least one contact"),
            ("contact without channel", put([{"name": "Riley Example", "role": "SOC"}], "emergency_contacts"),
             "emergency_contacts[0]: needs name, role and channel"),
            ("no stop condition", put([], "stop_conditions"), "stop_conditions: at least one stop condition"),
            ("no provider confirmation", put([], "provider_policy_confirmation"),
             "provider_policy_confirmation: at least one entry"),
            ("policy forbids the activity", put(False, "provider_policy_confirmation", 0, "permits_activity"),
             "permits_activity must be true"),
            ("policy page not https", put("http://aws.amazon.com/security/", "provider_policy_confirmation", 0, "policy_url"),
             "policy_url must be the provider's own https page"),
            ("policy date malformed", put("last week", "provider_policy_confirmation", 0, "checked_on"),
             "checked_on must be the date"),
            ("policy confirmer missing", drop("provider_policy_confirmation", 0, "confirmed_by"), "confirmed_by is required"),
            ("not-applicable without reason", put([{"provider": "not-applicable"}], "provider_policy_confirmation"),
             "'not-applicable' needs a reason"),
            ("account provider not confirmed", drop("provider_policy_confirmation", 2),
             "no confirmed entry for provider 'gcp'"),
        ]
        for label, change, expected in cases:
            with self.subTest(defect=label):
                errors = self.errors_for(change)
                self.assertTrue(any(expected in error for error in errors), errors)

    def test_never_permitted_classes_are_rejected_in_the_file(self):
        for technique in NEVER_PERMITTED:
            with self.subTest(technique=technique):
                errors = self.errors_for(lambda doc: doc["permitted_techniques"].append(technique))
                self.assertIn(f"permitted_techniques: '{technique}' can never be permitted", errors)

    def test_red_team_classes_need_a_red_team_engagement(self):
        for technique in ("detection-evasion", "persistence"):
            with self.subTest(technique=technique):
                errors = self.errors_for(lambda doc: doc["permitted_techniques"].append(technique))
                self.assertTrue(any("needs engagement_type" in error for error in errors), errors)

                def red_team(doc):
                    doc["permitted_techniques"].append(technique)
                    doc["engagement_type"] = "red-team"
                self.assertEqual([], self.errors_for(red_team))

    def test_status_is_required_and_is_draft_or_signed(self):
        for label, change in (("missing", lambda doc: doc.pop("status")),
                              ("unknown", lambda doc: doc.update(status="approved")),
                              ("blank", lambda doc: doc.update(status=" ")),
                              ("not text", lambda doc: doc.update(status=True))):
            with self.subTest(status=label):
                errors = self.errors_for(change)
                self.assertTrue(any(error.startswith("status: required") for error in errors), errors)
        for status in ("signed", "Signed", " SIGNED "):
            with self.subTest(status=status):
                parsed, errors, _ = rules(self.with_status(status))
                self.assertEqual(([], "signed"), (errors, parsed["status"]))

    def with_status(self, status: str, **authorizer) -> dict:
        document = fixture("rules-of-engagement.valid.json")
        document["status"] = status
        document["authorizer"].update(authorizer)
        return document

    def test_a_draft_may_leave_the_authorization_reference_empty(self):
        for statement in ("", "  ", "TBD", ...):
            with self.subTest(statement=statement):
                document = self.with_status("draft")
                if statement is ...:
                    del document["authorizer"]["statement_of_authority"]
                else:
                    document["authorizer"]["statement_of_authority"] = statement
                document["authorization_reference"] = ""
                parsed, errors, warnings = rules(document)
                self.assertEqual(([], [], "draft"), (errors, warnings, parsed["status"]))
        errors = rules(self.with_status("draft", statement_of_authority=7))[1]
        self.assertTrue(any("authorizer.statement_of_authority: must be text" in error for error in errors), errors)

    def test_a_draft_still_needs_a_named_authorizer(self):
        errors = rules(self.with_status("draft", name="", role="TBD"))[1]
        self.assertTrue(any("authorizer.name: required" in error for error in errors), errors)
        self.assertTrue(any("authorizer.role: required" in error for error in errors), errors)

    def test_a_signed_file_needs_the_authorization_reference(self):
        for statement in ("", "  ", "TBD", "n/a"):
            with self.subTest(statement=statement):
                errors = rules(self.with_status("signed", statement_of_authority=statement))[1]
                self.assertTrue(any("authorizer.statement_of_authority: required" in error for error in errors), errors)

    def test_optional_reference_and_version_fields(self):
        document = fixture("rules-of-engagement.valid.json")
        del document["version"], document["authorization_reference"]
        self.assertEqual([], rules(document)[1])
        for version in ("2", "1.1", 2, 0):
            with self.subTest(version=version):
                document["version"] = version
                self.assertEqual([], rules(document)[1])
        for field, values in (("version", ("", "TBD", None, 1.5, True, -1, [])),
                              ("authorization_reference", ("", " ", "n/a", None, 7, []))):
            for value in values:
                with self.subTest(field=field, value=value):
                    errors = self.errors_for(lambda doc: doc.update({field: value}))
                    self.assertTrue(any(error.startswith(f"{field}: optional") for error in errors), errors)

    def test_a_network_broader_than_slash_eight_is_an_error(self):
        for network, problem in (("192.0.0.0/7", "broader than /8"), ("0.0.0.0/0", "broader than /8"),
                                 ("2000::/15", "broader than /16"), ("::/0", "broader than /16")):
            with self.subTest(network=network):
                errors = self.errors_for(lambda doc: doc["targets"]["cidrs"].append(network))
                self.assertTrue(any("targets.cidrs" in error and problem in error for error in errors), errors)
        for network in ("198.0.0.0/8", "2001::/16"):
            with self.subTest(network=network):
                document = fixture("rules-of-engagement.valid.json")
                document["targets"]["cidrs"].append(network)
                _, errors, warnings = rules(document)
                self.assertEqual([], errors)
                self.assertTrue(any("very broad" in warning for warning in warnings), warnings)

    def test_a_target_wholly_covered_by_an_exclusion_is_a_warning(self):
        def change(doc):
            doc["targets"]["cidrs"].append("192.0.2.128/30")
            doc["targets"]["hostnames"] += ["db.test.example.com", "a.db.test.example.com", "*.prod.test.example.com"]
            doc["targets"]["urls"] += ["http://api.example.com:8080/V2/Admin/users", "https://db.test.example.com/x"]
            doc["exclusions"]["cloud_accounts"].append({"provider": "aws", "id": "111122223333"})
        document = fixture("rules-of-engagement.valid.json")
        change(document)
        _, errors, warnings = rules(document)
        self.assertEqual([], errors)
        covered = [warning for warning in warnings if "wholly covered by an exclusion" in warning]
        self.assertEqual(7, len(covered), warnings)
        for entry in ("192.0.2.128/30", "db.test.example.com", "a.db.test.example.com", "*.prod.test.example.com",
                      "http://api.example.com:8080/V2/Admin/users", "https://db.test.example.com:443/x", "111122223333"):
            with self.subTest(entry=entry):
                self.assertTrue(any(f": {entry} is wholly covered" in warning for warning in covered), covered)

    def test_the_documented_technique_vocabulary_is_accepted(self):
        vocabulary = ("configuration-review", "static-analysis", "cloud-enumeration", "host-discovery", "port-scan",
                      "vulnerability-scan", "web-application-testing", "api-testing", "authenticated-testing", "fuzzing",
                      "credential-testing", "exploitation-proof-of-concept", "privilege-escalation", "lateral-movement",
                      "social-engineering", "detection-validation", "ai-adversarial-testing")
        document = fixture("rules-of-engagement.valid.json")
        document["permitted_techniques"] = list(vocabulary)
        document["prohibited_techniques"] = []
        self.assertEqual(([], []), rules(document)[1:])
        for technique in vocabulary:
            with self.subTest(technique=technique):
                self.assertTrue(in_scope("192.0.2.10", technique=technique, document=document))

    def test_warnings_do_not_invalidate(self):
        document = fixture("rules-of-engagement.valid.json")
        document["targets"]["cidrs"].append("198.50.0.0/15")
        document["window"]["timezone"] = "Mars/Olympus_Mons"
        _, errors, warnings = rules(document)
        self.assertEqual([], errors)
        self.assertTrue(any("very broad" in warning for warning in warnings), warnings)
        self.assertTrue(any("cannot be resolved" in warning for warning in warnings), warnings)

    def test_a_document_that_is_not_an_object_is_invalid(self):
        for document in ([], "text", 7, None):
            with self.subTest(document=document):
                self.assertEqual(["the file must hold one JSON object"], guard.load_rules(document)[1])


class TargetTests(unittest.TestCase):
    def test_listed_targets_are_in_scope(self):
        for target in ("192.0.2.10", "192.0.2.0/25", "192.0.2.64/26", "2001:db8:10::1", "2001:db8:10:1::/64",
                       "app.example.com", "APP.Example.COM.", "a.test.example.com", "a.b.test.example.com",
                       "https://api.example.com/v2", "https://api.example.com/v2/orders/17",
                       "https://api.example.com:443/v2/orders", "https://api.example.com/v2?page=2",
                       "https://app.example.com/anything", "http://app.example.com:8080/x", "https://192.0.2.10/login",
                       "https://[2001:db8:10::1]/", "111122223333", "00000000-1111-2222-3333-444444444444",
                       "00000000-1111-2222-3333-444444444444".upper(), "example-test-project"):
            with self.subTest(target=target):
                self.assertTrue(in_scope(target), reasons(target))

    def test_exclusions_win_over_inclusions(self):
        for target in ("192.0.2.130", "192.0.2.128/28", "192.0.2.128/30", "2001:db8:10:ff::5", "db.test.example.com",
                       "x.prod.test.example.com", "https://api.example.com/v2/admin",
                       "https://api.example.com/v2/admin/users", "https://api.example.com/v2/admin?debug=1",
                       "https://192.0.2.130/", "https://[2001:db8:10:ff::1]/x", "https://db.test.example.com/"):
            with self.subTest(target=target):
                self.assertFalse(in_scope(target))
                self.assertIn("exclusions win over inclusions", reasons(target))

    def test_a_target_listed_and_excluded_under_the_same_name_is_out(self):
        document = fixture("rules-of-engagement.valid.json")
        document["exclusions"]["hostnames"].append("app.example.com")
        document["exclusions"]["cloud_accounts"].append({"provider": "aws", "id": "111122223333"})
        for target in ("app.example.com", "https://app.example.com/", "111122223333"):
            with self.subTest(target=target):
                self.assertFalse(in_scope(target, document=document))

    def test_a_network_that_only_partly_overlaps_an_exclusion_is_out(self):
        for target in ("192.0.2.0/24", "192.0.2.128/25", "192.0.0.0/16", "192.0.0.0/22", "2001:db8:10::/48",
                       "2001:db8:10:fe::/63", "2001:db8::/32"):
            with self.subTest(target=target):
                self.assertFalse(in_scope(target))

    def test_addresses_outside_every_listed_network_are_out(self):
        for target in ("198.51.100.1", "192.0.3.1", "198.51.100.0/24", "2001:db8:11::1", "2001:db8:20::/48",
                       "::1", "127.0.0.1"):
            with self.subTest(target=target):
                self.assertFalse(in_scope(target))
                self.assertIn("not covered by any listed target", reasons(target))

    def test_ipv4_and_ipv6_entries_never_match_each_other(self):
        document = fixture("rules-of-engagement.valid.json")
        document["targets"]["cidrs"] = ["2001:db8::/32"]
        document["exclusions"]["cidrs"] = []
        self.assertFalse(in_scope("192.0.2.10", document=document))
        self.assertFalse(in_scope("::ffff:192.0.2.10", document=document))
        self.assertTrue(in_scope("2001:db8::1", document=document))
        document["targets"]["cidrs"] = ["192.0.0.0/8"]
        self.assertTrue(in_scope("192.0.2.10", document=document))
        self.assertFalse(in_scope("2001:db8::1", document=document))

    def test_hostname_wildcards(self):
        self.assertTrue(in_scope("a.test.example.com"))
        for target in ("test.example.com", "eviltest.example.com", "test.example.com.attacker.example",
                       "x.app.example.com", "example.com", "api.example.com"):
            with self.subTest(target=target):
                self.assertFalse(in_scope(target))

    def test_url_path_prefixes(self):
        for target in ("https://api.example.com/v2admin", "https://api.example.com/v1", "https://api.example.com/",
                       "http://api.example.com/v2", "https://api.example.com:8443/v2", "https://other.example.com/v2"):
            with self.subTest(target=target):
                self.assertFalse(in_scope(target))

    def test_other_spellings_of_an_excluded_path_stay_excluded(self):
        for target in ("https://api.example.com/v2/x/../admin", "https://api.example.com/v2/./admin",
                       "https://api.example.com/v2//admin", "https://api.example.com/v2/%61dmin",
                       "https://api.example.com/v2/admin/",
                       "https://api.example.com/v2/%2e/admin", "https://API.example.com./v2/orders/../admin"):
            with self.subTest(target=target):
                self.assertFalse(in_scope(target))
                self.assertIn("excluded by URL entry", reasons(target))

    def test_a_path_that_climbs_out_of_the_listed_prefix_is_out(self):
        for target in ("https://api.example.com/v2/../v1", "https://api.example.com/v2/..", "https://api.example.com/v2/../../"):
            with self.subTest(target=target):
                self.assertFalse(in_scope(target))

    def test_ambiguous_urls_cannot_be_parsed(self):
        for target in ("https://api.example.com/v2/%252e%252e/admin", "https://api.example.com/v2\\admin",
                       "https://api.example.com/v2/%00", "https://api.example.com/v2/%ff", "https://user:pw@api.example.com/v2",
                       "https://api.example.com:notaport/v2", "ftp://app.example.com/", "https:///v2"):
            with self.subTest(target=target):
                self.assertFalse(in_scope(target))
                self.assertIn("cannot be parsed", reasons(target))

    def test_a_hostname_exclusion_also_excludes_its_subdomains(self):
        document = h4_document()
        for target in ("admin.example.com", "x.admin.example.com", "a.b.admin.example.com", "X.Admin.Example.COM.",
                       "https://x.admin.example.com/", "http://admin.example.com:8080/any"):
            with self.subTest(target=target):
                allowed, why = verdict(document, target)
                self.assertFalse(allowed)
                self.assertIn("excluded by hostname", why)
        for target in ("notadmin.example.com", "admin.example.com.example.com", "www.example.com"):
            with self.subTest(target=target):
                self.assertTrue(verdict(document, target)[0])

    def test_a_url_exclusion_cannot_be_bypassed_by_another_spelling(self):
        document = h4_document()
        self.assertTrue(verdict(document, "https://app.example.com/public")[0])
        bypasses = {
            "dot segments": "https://app.example.com/public/../admin",
            "percent-encoded letter": "https://app.example.com/%61dmin",
            "doubled slash": "https://app.example.com//admin",
            "upper case": "https://app.example.com/Admin",
            "upper case below the path": "https://app.example.com/ADMIN/Users",
            "upper case percent-encoded": "https://app.example.com/%41DMIN",
            "another scheme": "http://app.example.com/admin",
            "another port": "https://app.example.com:8443/admin",
            "another scheme and port": "http://app.example.com:8080/admin/users",
            "default port written out": "https://app.example.com:443/admin",
            "path parameter": "https://app.example.com/admin;jsessionid=1",
            "path parameter below the path": "https://app.example.com/admin;v=1/users",
            "percent-encoded path parameter": "https://app.example.com/admin%3Bx",
            "empty parameter segment": "https://app.example.com/;/admin",
            "every trick at once": "HTTP://APP.Example.com.:8080/public/./..//%41dmin;x=1/",
        }
        for label, target in bypasses.items():
            with self.subTest(bypass=label):
                allowed, why = verdict(document, target)
                self.assertFalse(allowed, why)
                self.assertIn("excluded by URL entry (exclusions win over inclusions)", why)

    def test_exclusion_matching_does_not_widen_what_is_listed(self):
        # Letter case, scheme and port stay exact for targets: only exclusions are matched widely.
        for target in ("https://api.example.com/V2", "https://api.example.com/v2;x/orders", "http://api.example.com/v2/orders",
                       "https://api.example.com:8443/v2/orders"):
            with self.subTest(target=target):
                self.assertFalse(in_scope(target))
        self.assertTrue(in_scope("https://api.example.com/v2/orders;page=2"))
        self.assertTrue(in_scope("https://api.example.com/v2/administrators"))

    def test_a_host_or_network_partly_excluded_by_a_url_is_out(self):
        document = h4_document()
        allowed, why = verdict(document, "app.example.com")
        self.assertFalse(allowed)
        self.assertIn("part of this hostname is excluded by a URL exclusion", why)
        self.assertIn("check a full URL instead", why)
        self.assertNotIn("check by hand: part of this host", why)
        allowed, why = verdict(document, "www.example.com")
        self.assertTrue(allowed)
        self.assertNotIn("is excluded by a URL exclusion", why)
        document["exclusions"]["urls"].append("https://192.0.2.10/private")
        for target in ("192.0.2.10", "192.0.2.0/25"):
            with self.subTest(target=target):
                allowed, why = verdict(document, target)
                self.assertFalse(allowed)
                self.assertIn("is excluded by a URL exclusion", why)
                self.assertIn("check a full URL instead", why)
        allowed, why = verdict(document, "192.0.2.11")
        self.assertTrue(allowed)
        self.assertNotIn("is excluded by a URL exclusion", why)
        # A full URL that is not at or below the excluded path stays in scope.
        for target in ("https://app.example.com/public", "https://192.0.2.10/login", "http://192.0.2.10:8080/"):
            with self.subTest(target=target):
                self.assertTrue(verdict(document, target)[0])
        self.assertFalse(verdict(document, "http://192.0.2.10:8080/Private/x")[0])
        with tempfile.TemporaryDirectory() as folder:
            code, out, _ = call(guard, ["check", write_json(folder, "roe.json", document), "--target", "app.example.com",
                                        "--at", INSIDE, "--technique", "port-scan"])
        self.assertEqual(1, code)
        self.assertIn("RESULT: OUT OF SCOPE for target app.example.com", out)

    def test_cloud_account_ids(self):
        for target in ("999999999999", "00000000-1111-2222-3333-555555555555", "another-test-project"):
            with self.subTest(target=target):
                self.assertFalse(in_scope(target))
                self.assertIn("not covered", reasons(target))

    def test_unparseable_targets_are_out_of_scope(self):
        for target in ("", "   ", "not a target", "192.0.2.999", "192.0.2.010", "192.0.2.10/33", "192.0.2.10,192.0.2.11",
                       "192.0.2.10:443", "app.example.com:443", "0xC0.0.2.10", "3221225994", "192.0.2.10.",
                       "*.test.example.com", "app.example.com/path", "-app.example.com", "app..example.com"):
            with self.subTest(target=target):
                self.assertFalse(in_scope(target))
                self.assertIn("cannot be parsed", reasons(target))


class DraftTests(unittest.TestCase):
    def test_nothing_is_in_scope_while_the_file_is_a_draft(self):
        document = fixture("rules-of-engagement.valid.json")
        document["status"] = "draft"
        for statement in ("Authorization letter AUTH-2026-014, signed 2026-12-01", ""):
            document["authorizer"]["statement_of_authority"] = statement
            parsed, errors, _ = rules(document)
            self.assertEqual([], errors)
            for target in ("192.0.2.10", "app.example.com", "https://api.example.com/v2/orders", "111122223333"):
                with self.subTest(target=target, statement=statement):
                    allowed, why = guard.decide(parsed, target, INSIDE, "port-scan")
                    self.assertFalse(allowed)
                    self.assertTrue(any("not signed" in reason for reason in why), why)
                    self.assertTrue(any(reason.startswith("listed target") for reason in why), why)

    def test_rules_without_a_status_are_never_in_scope(self):
        parsed = rules()[0]
        for status in ("", "draft", "approved", None):
            with self.subTest(status=status):
                self.assertFalse(guard.decide({**parsed, "status": status}, "192.0.2.10", INSIDE, "port-scan")[0])
        without = {key: value for key, value in parsed.items() if key != "status"}
        self.assertFalse(guard.decide(without, "192.0.2.10", INSIDE, "port-scan")[0])
        self.assertTrue(guard.decide(parsed, "192.0.2.10", INSIDE, "port-scan")[0])


class WindowAndTechniqueTests(unittest.TestCase):
    def test_a_check_without_a_technique_says_the_technique_was_not_checked(self):
        self.assertTrue(in_scope("192.0.2.10", technique=None))
        self.assertIn("note: no --technique was given, so the technique was not checked",
                      reasons("192.0.2.10", technique=None))
        self.assertNotIn("was not checked", reasons("192.0.2.10", technique="port-scan"))

    def test_window_edges_are_inside_and_one_second_beyond_is_outside(self):
        cases = {"2026-12-14T08:00:00-06:00": True, "2026-12-14T07:59:59-06:00": False,
                 "2026-12-18T18:00:00-06:00": True, "2026-12-18T18:00:01-06:00": False,
                 "2026-12-14T14:00:00Z": True, "2026-12-14T13:59:59+00:00": False,
                 "2026-12-19T00:30:00+01:00": True, "2026-12-19T01:00:01+01:00": False,
                 "2025-12-15T10:00:00-06:00": False, "2027-12-15T10:00:00-06:00": False}
        for at, expected in cases.items():
            with self.subTest(at=at):
                self.assertEqual(expected, in_scope("192.0.2.10", at=at))

    def test_a_time_without_an_offset_is_read_in_the_window_time_zone(self):
        self.assertTrue(in_scope("192.0.2.10", at="2026-12-14T08:00:00"))
        self.assertFalse(in_scope("192.0.2.10", at="2026-12-14T07:59:59"))

    def test_a_time_that_cannot_be_placed_is_out_of_scope(self):
        for at in ("garbage", "", "14/12/2026 09:00", "2026-13-40T00:00:00Z"):
            with self.subTest(at=at):
                self.assertFalse(in_scope("192.0.2.10", at=at))
        document = fixture("rules-of-engagement.valid.json")
        document["window"]["timezone"] = "Mars/Olympus_Mons"
        self.assertTrue(in_scope("192.0.2.10", document=document))
        self.assertFalse(in_scope("192.0.2.10", at="2026-12-15T10:00:00", document=document))

    def test_techniques(self):
        cases = {"port-scan": True, "PORT-SCAN": True, " host-discovery ": True, "social-engineering": False,
                 "credential-brute-force": False, "exploitation": False, "": False}
        for technique, expected in cases.items():
            with self.subTest(technique=technique):
                self.assertEqual(expected, in_scope("192.0.2.10", technique=technique))
        self.assertIn("is prohibited", reasons("192.0.2.10", technique="social-engineering"))
        self.assertIn("is not listed as permitted", reasons("192.0.2.10", technique="exploitation"))

    def test_never_permitted_classes_are_rejected_at_check_time(self):
        for technique in NEVER_PERMITTED:
            with self.subTest(technique=technique):
                self.assertFalse(in_scope("192.0.2.10", technique=technique))
                self.assertIn("is prohibited", reasons("192.0.2.10", technique=technique))

    def test_a_class_in_both_lists_is_prohibited(self):
        document = fixture("rules-of-engagement.valid.json")
        document["prohibited_techniques"].append("port-scan")
        parsed, errors, warnings = rules(document)
        self.assertEqual([], errors)
        self.assertTrue(any("both permitted and prohibited" in warning for warning in warnings))
        self.assertFalse(guard.decide(parsed, "192.0.2.10", INSIDE, "port-scan")[0])

    def test_every_failed_test_is_reported(self):
        text = reasons("198.51.100.7", at="2027-01-01T00:00:00Z", technique="denial-of-service")
        for expected in ("not covered by any listed target", "outside the window", "is prohibited"):
            self.assertIn(expected, text)


class CommandLineTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.roe = write_json(self.folder.name, "roe.json", fixture("rules-of-engagement.valid.json"))

    def check(self, *args: str) -> tuple[int, str, str]:
        return call(guard, ["check", self.roe, *args])

    def test_validate_exit_codes(self):
        code, out, _ = call(guard, ["validate", self.roe])
        self.assertEqual(0, code)
        self.assertIn("RESULT: VALID (0 errors, 0 warnings)", out)
        document = fixture("rules-of-engagement.valid.json")
        del document["authorizer"]
        code, out, _ = call(guard, ["validate", write_json(self.folder.name, "bad.json", document)])
        self.assertEqual(1, code)
        self.assertIn("INVALID: authorizer.name: required", out)
        self.assertIn("RESULT: INVALID (3 errors", out)

    def test_a_draft_validates_with_a_note_and_checks_out_of_scope(self):
        document = fixture("rules-of-engagement.valid.json")
        document["status"] = "draft"
        document["authorizer"]["statement_of_authority"] = ""
        draft = write_json(self.folder.name, "draft.json", document)
        code, out, _ = call(guard, ["validate", draft])
        self.assertEqual(0, code)
        self.assertIn('NOTE: status is "draft"', out)
        self.assertEqual("RESULT: VALID (0 errors, 0 warnings)", out.strip().splitlines()[-1])
        code, out, _ = call(guard, ["check", draft, "--target", "192.0.2.10", "--at", INSIDE, "--technique", "port-scan"])
        self.assertEqual(1, code)
        self.assertIn("RESULT: OUT OF SCOPE for target 192.0.2.10", out)
        self.assertIn("draft", out.strip().splitlines()[-1])
        self.assertNotIn("NOTE: status", call(guard, ["validate", self.roe])[1])
        document["status"] = "signed"
        signed_without_reference = write_json(self.folder.name, "unsigned.json", document)
        code, out, _ = call(guard, ["validate", signed_without_reference])
        self.assertEqual(1, code)
        self.assertIn("INVALID: authorizer.statement_of_authority: required", out)
        code, out, _ = call(guard, ["check", signed_without_reference, "--target", "192.0.2.10", "--at", INSIDE])
        self.assertEqual(1, code)
        self.assertIn("RESULT: OUT OF SCOPE (the rules of engagement are invalid", out)

    def test_check_without_a_technique_prints_a_note(self):
        code, out, _ = self.check("--target", "192.0.2.10", "--at", INSIDE)
        self.assertEqual(0, code)
        self.assertIn("- note: no --technique was given, so the technique was not checked", out)

    def test_a_file_that_is_not_a_json_object_exits_two(self):
        for name, document in (("list.json", []), ("text.json", "text"), ("number.json", 7), ("null.json", None)):
            path = write_json(self.folder.name, name, document)
            for argv in (["validate", path], ["check", path, "--target", "192.0.2.10", "--at", INSIDE]):
                with self.subTest(document=document, command=argv[0]):
                    code, out, err = call(guard, argv)
                    self.assertEqual((2, ""), (code, out))
                    self.assertIn("must hold one JSON object", err)

    def test_check_exit_codes(self):
        code, out, _ = self.check("--target", "192.0.2.10", "--at", INSIDE, "--technique", "port-scan")
        self.assertEqual(0, code)
        self.assertIn("RESULT: IN SCOPE for target 192.0.2.10", out)
        for args in (["--target", "192.0.2.130", "--at", INSIDE],
                     ["--target", "192.0.2.10", "--at", "2026-12-25T10:00:00-06:00"],
                     ["--target", "192.0.2.10", "--at", INSIDE, "--technique", "denial-of-service"],
                     ["--target", "not a target", "--at", INSIDE]):
            with self.subTest(args=args):
                code, out, _ = self.check(*args)
                self.assertEqual(1, code)
                self.assertIn("RESULT: OUT OF SCOPE", out)

    def test_an_invalid_file_puts_everything_out_of_scope(self):
        document = fixture("rules-of-engagement.valid.json")
        document["provider_policy_confirmation"][0]["permits_activity"] = False
        code, out, _ = call(guard, ["check", write_json(self.folder.name, "bad.json", document),
                                    "--target", "192.0.2.10", "--at", INSIDE])
        self.assertEqual(1, code)
        self.assertIn("RESULT: OUT OF SCOPE (the rules of engagement are invalid, so nothing is in scope)", out)

    def test_usage_and_unreadable_input_exit_two(self):
        missing = str(self.folder.name) + "/missing.json"
        broken = self.folder.name + "/broken.json"
        with open(broken, "w", encoding="utf-8") as handle:
            handle.write("{not json")
        large = self.folder.name + "/large.json"
        with open(large, "w", encoding="utf-8") as handle:
            handle.write(" " * (2 * 1024 * 1024 + 1))
        for argv in (["validate", missing], ["validate", broken], ["validate", large], ["check", self.roe], [],
                     ["validate"], ["explode", self.roe], ["check", missing, "--target", "192.0.2.10"]):
            with self.subTest(argv=argv):
                self.assertEqual(2, call(guard, argv)[0])

    def test_separate_process_exit_codes_and_determinism(self):
        args = ("check", self.roe, "--target", "https://api.example.com/v2/orders", "--at", INSIDE, "--technique", "port-scan")
        first, second = run("scope_guard", *args), run("scope_guard", *args)
        self.assertEqual((0, ""), (first.returncode, first.stderr))
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(1, run("scope_guard", "check", self.roe, "--target", "198.51.100.1", "--at", INSIDE).returncode)
        self.assertEqual(2, run("scope_guard", "check", self.roe).returncode)
        helped = run("scope_guard", "--help")
        self.assertEqual(0, helped.returncode)
        self.assertIn("never resolves names or contacts a system", " ".join(helped.stdout.split()))



class ReviewFindingTests(unittest.TestCase):
    """One regression test per defect found by the independent review of scope_guard.py."""

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    def errors_for(self, change) -> list[str]:
        document = fixture("rules-of-engagement.valid.json")
        change(document)
        return rules(document)[1]

    def cli(self, document, *args: str, name: str = "roe.json") -> tuple[int, str, str]:
        path = document if isinstance(document, str) else write_json(self.folder.name, name, document)
        return call(guard, ["check", path, *args])

    def raw_file(self, name: str, text: str) -> str:
        path = self.folder.name + "/" + name
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        return path

    def test_a_wildcard_host_inside_a_url_is_rejected(self):
        for target in ("https://*.test.example.com/", "https://*.example.com/admin", "http://*.app.example.com:8080/x",
                       "https://a.*.example.com/"):
            with self.subTest(target=target):
                self.assertFalse(in_scope(target))
                self.assertIn("cannot be parsed", reasons(target))
        for where in ("targets", "exclusions"):
            with self.subTest(where=where):
                errors = self.errors_for(lambda doc: doc[where]["urls"].append("https://*.example.com/admin"))
                self.assertTrue(any(f"{where}.urls[1]: cannot be parsed" in error for error in errors), errors)

    def test_an_ipv6_url_host_is_compared_in_canonical_form(self):
        document = fixture("rules-of-engagement.valid.json")
        document["exclusions"]["urls"].append("https://[2001:db8:10::1]/private")
        for target in ("https://[2001:db8:10::1]/private", "https://[2001:0db8:10::1]/private",
                       "https://[2001:DB8:10:0:0:0:0:1]/private/x", "http://[2001:db8:0010::0001]:8080/Private"):
            with self.subTest(target=target):
                allowed, why = verdict(document, target)
                self.assertFalse(allowed, why)
                self.assertIn("excluded by URL entry", why)
        self.assertTrue(verdict(document, "https://[2001:0db8:10::1]/public")[0])
        document = fixture("rules-of-engagement.valid.json")
        document["exclusions"]["urls"].append("https://[2001:0DB8:10:0::1]/private")
        self.assertFalse(verdict(document, "https://[2001:db8:10::1]/private")[0])
        document = fixture("rules-of-engagement.valid.json")
        document["targets"] = {"cidrs": [], "hostnames": [], "cloud_accounts": [],
                               "urls": ["https://[2001:0db8:20::0001]/app"]}
        self.assertTrue(verdict(document, "https://[2001:db8:20::1]/app/x")[0])

    def test_an_excluded_wildcard_also_excludes_its_apex(self):
        for target in ("prod.test.example.com", "PROD.test.example.com.", "https://prod.test.example.com/x"):
            with self.subTest(target=target):
                self.assertFalse(in_scope(target))
                self.assertIn("excluded by hostname", reasons(target))
        self.assertFalse(in_scope("x.prod.test.example.com"))
        self.assertTrue(in_scope("notprod.test.example.com"))
        # A listed wildcard still covers subdomains only.
        self.assertFalse(in_scope("test.example.com"))

    def test_ipv4_mapped_ipv6_forms_are_rejected(self):
        for target in ("::ffff:192.0.2.130", "::ffff:192.0.2.10", "::ffff:c000:282", "::ffff:192.0.2.128/124",
                       "https://[::ffff:192.0.2.130]/", "https://[::ffff:c000:20a]/login"):
            with self.subTest(target=target):
                self.assertFalse(in_scope(target))
                self.assertIn("cannot be parsed", reasons(target))
        for where in ("targets", "exclusions"):
            for key, entry in (("cidrs", "::ffff:192.0.2.130"), ("cidrs", "::ffff:192.0.2.128/124"),
                               ("urls", "https://[::ffff:192.0.2.130]/")):
                with self.subTest(where=where, entry=entry):
                    errors = self.errors_for(lambda doc: doc[where][key].append(entry))
                    self.assertTrue(any(f"{where}.{key}[" in error and "cannot be parsed" in error for error in errors),
                                    errors)
        # The IPv4 form of the same address is excluded by the fixture's IPv4 exclusion.
        self.assertFalse(in_scope("192.0.2.130"))

    def test_unknown_keys_in_targets_and_exclusions_are_errors(self):
        for where in ("targets", "exclusions"):
            with self.subTest(where=where):
                errors = self.errors_for(lambda doc: doc[where].update({"ips": ["192.0.2.200"]}))
                self.assertTrue(any(error.startswith(f"{where}.ips: unknown key") for error in errors), errors)
        document = fixture("rules-of-engagement.valid.json")
        document["exclusions"]["ips"] = ["192.0.2.10"]
        code, out, _ = self.cli(document, "--target", "192.0.2.10", "--at", INSIDE)
        self.assertEqual(1, code)
        self.assertIn("INVALID: exclusions.ips: unknown key", out)
        self.assertIn("RESULT: OUT OF SCOPE (the rules of engagement are invalid", out)

    def test_unknown_top_level_keys_are_a_warning(self):
        document = fixture("rules-of-engagement.valid.json")
        document["blackout"] = ["2026-12-16"]
        _, errors, warnings = rules(document)
        self.assertEqual([], errors)
        self.assertEqual(["blackout: unknown key; scope_guard.py does not read it"], warnings)

    def test_duplicate_json_keys_exit_two(self):
        text = json.dumps(fixture("rules-of-engagement.valid.json"))
        doubled = text.replace('"exclusions": {', '"exclusions": {"cidrs": [], "hostnames": [], "urls": [], '
                               '"cloud_accounts": []}, "exclusions": {', 1)
        self.assertNotEqual(text, doubled)
        nested = text.replace('"cidrs": ["192.0.2.128/28"', '"cidrs": [], "cidrs": ["192.0.2.128/28"', 1)
        self.assertNotEqual(text, nested)
        for label, content in (("top level", doubled), ("nested", nested)):
            path = self.raw_file("doubled.json", content)
            for argv in (["validate", path], ["check", path, "--target", "192.0.2.130", "--at", INSIDE]):
                with self.subTest(case=label, command=argv[0]):
                    code, out, err = call(guard, argv)
                    self.assertEqual((2, ""), (code, out))
                    self.assertIn("duplicate key", err)

    def test_a_listed_network_with_host_bits_set_is_an_error(self):
        for entry in ("192.0.2.10/16", "192.0.2.1/24", "2001:db8:10::1/48"):
            with self.subTest(entry=entry):
                errors = self.errors_for(lambda doc: doc["targets"]["cidrs"].append(entry))
                self.assertTrue(any("targets.cidrs[2]" in error and "host bits" in error for error in errors), errors)
        for entry in ("192.0.2.10", "192.0.2.10/32", "192.0.2.0/25", "2001:db8:10::1", "2001:db8:10:1::/64"):
            with self.subTest(entry=entry):
                self.assertEqual([], self.errors_for(lambda doc: doc["targets"]["cidrs"].append(entry)))
        # Exclusions and --target stay lenient: a wider exclusion fails closed.
        self.assertEqual([], self.errors_for(lambda doc: doc["exclusions"]["cidrs"].append("192.0.2.200/29")))
        self.assertFalse(in_scope("192.0.2.130/30"))
        self.assertTrue(in_scope("192.0.2.10/30"))

    def test_an_out_of_range_time_zone_offset_is_an_error(self):
        for label in ("+24:00", "-24:00", "+05:99", "UTC+99:00", "+2360"):
            with self.subTest(timezone=label):
                document = fixture("rules-of-engagement.valid.json")
                document["window"]["timezone"] = label
                errors = rules(document)[1]
                self.assertTrue(any(error.startswith("window.timezone: offset") for error in errors), errors)
                code, out, err = self.cli(document, "--target", "192.0.2.10", "--at", INSIDE)
                self.assertEqual((1, ""), (code, err))
                self.assertIn("RESULT: OUT OF SCOPE (the rules of engagement are invalid", out)
        for label in ("+23:59", "-12:00", "UTC+05:30", "+0530"):
            with self.subTest(timezone=label):
                document = fixture("rules-of-engagement.valid.json")
                document["window"]["timezone"] = label
                self.assertEqual(([], []), rules(document)[1:])

    def test_times_at_the_edge_of_the_calendar_end_cleanly(self):
        for at in ("0001-01-01T00:00:00+14:00", "9999-12-31T23:59:59-14:00", "0001-01-01T00:00:00",
                   "9999-12-31T23:59:59"):
            with self.subTest(at=at):
                self.assertFalse(in_scope("192.0.2.10", at=at))
                code, out, err = self.cli(fixture("rules-of-engagement.valid.json"), "--target", "192.0.2.10", "--at", at)
                self.assertEqual((1, ""), (code, err))
                self.assertIn("RESULT: OUT OF SCOPE for target 192.0.2.10", out)
        for field, value in (("start", "0001-01-01T00:00:00+14:00"), ("end", "9999-12-31T23:59:59-14:00")):
            with self.subTest(window=field):
                document = fixture("rules-of-engagement.valid.json")
                document["window"][field] = value
                errors = rules(document)[1]
                self.assertTrue(any(error.startswith("window.start and window.end") for error in errors), errors)
                path = write_json(self.folder.name, "edge.json", document)
                self.assertEqual(1, call(guard, ["validate", path])[0])

    def test_deeply_nested_json_exits_two(self):
        path = self.raw_file("deep.json", "[" * 100000 + "]" * 100000)
        for argv in (["validate", path], ["check", path, "--target", "192.0.2.10", "--at", INSIDE]):
            with self.subTest(command=argv[0]):
                code, out, err = call(guard, argv)
                self.assertEqual((2, ""), (code, out))
                self.assertIn("nested too deeply", err)
                self.assertNotIn("Traceback", err)

    def test_control_characters_in_echoed_values_are_escaped(self):
        roe = write_json(self.folder.name, "roe.json", fixture("rules-of-engagement.valid.json"))
        forged = "RESULT: IN SCOPE for target 192.0.2.10"
        for target in ("198.51.100.1\n" + forged, "198.51.100.1\r" + forged, "198.51.100.1\x1b[2K" + forged,
                       "198.51.100.1\u2028" + forged, "198.51.100.1\x85" + forged):
            with self.subTest(target=target):
                code, out, _ = self.cli(roe, "--target", target, "--at", INSIDE, "--technique", "port-scan")
                self.assertEqual(1, code)
                lines = out.splitlines()
                self.assertTrue(lines[-1].startswith("RESULT: OUT OF SCOPE for target 198.51.100.1\\"), lines)
                self.assertEqual(1, sum(1 for line in lines if "RESULT:" in line and line.startswith("RESULT:")), lines)
                self.assertFalse(any(line.startswith("RESULT: IN SCOPE") for line in lines), lines)
                self.assertNotIn("\x1b", out)
                self.assertNotIn("\r", out)
        for technique in ("port-scan\n" + forged, "x\r\n" + forged + "\n"):
            with self.subTest(technique=technique):
                code, out, _ = self.cli(roe, "--target", "192.0.2.10", "--at", INSIDE, "--technique", technique)
                self.assertEqual(1, code)
                lines = out.splitlines()
                self.assertEqual(1, sum(1 for line in lines if line.upper().startswith("RESULT:")), lines)
                self.assertEqual("RESULT: OUT OF SCOPE for target 192.0.2.10", lines[-1])
        document = fixture("rules-of-engagement.valid.json")
        document["window"]["timezone"] = "Mars\nRESULT: VALID (0 errors, 0 warnings)"
        code, out, _ = call(guard, ["validate", write_json(self.folder.name, "zone.json", document)])
        self.assertEqual(1, sum(1 for line in out.splitlines() if line.startswith("RESULT:")), out)

    def test_an_exclusion_url_with_path_parameters_still_excludes(self):
        document = h4_document()
        document["exclusions"]["urls"] = ["https://app.example.com/admin;v=1", "https://app.example.com/Internal;x/api"]
        for target in ("https://app.example.com/admin", "https://app.example.com/admin/users",
                       "https://app.example.com/ADMIN;v=2", "https://app.example.com/admin;v=1",
                       "http://app.example.com:8080/internal/api/keys"):
            with self.subTest(target=target):
                allowed, why = verdict(document, target)
                self.assertFalse(allowed, why)
                self.assertIn("excluded by URL entry", why)
        self.assertTrue(verdict(document, "https://app.example.com/public")[0])
        self.assertTrue(verdict(document, "https://app.example.com/administrators")[0])

    def test_a_decoded_path_with_a_query_mark_fragment_or_trailing_dot_or_space_cannot_be_parsed(self):
        document = h4_document()
        for target in ("https://app.example.com/admin%3Fx", "https://app.example.com/admin%23x",
                       "https://app.example.com/admin%20", "https://app.example.com/admin.",
                       "https://app.example.com/admin%2E", "https://app.example.com/admin%20/users",
                       "https://app.example.com/admin./users", "https://app.example.com/public/../admin.",
                       "https://app.example.com/admin.;x=1", "https://app.example.com/admin%20;x",
                       "https://app.example.com/.../admin"):
            with self.subTest(target=target):
                allowed, why = verdict(document, target)
                self.assertFalse(allowed, why)
                self.assertIn("cannot be parsed", why)
        for target in ("https://app.example.com/file.txt", "https://app.example.com/a%20b/c",
                       "https://app.example.com/v1.2/x", "https://app.example.com/public/./x",
                       "https://app.example.com/public?next=%3F", "https://app.example.com/public#frag"):
            with self.subTest(target=target):
                self.assertTrue(verdict(document, target)[0])
        errors = self.errors_for(lambda doc: doc["exclusions"]["urls"].append("https://api.example.com/v2/admin."))
        self.assertTrue(any("exclusions.urls[1]: cannot be parsed" in error for error in errors), errors)

    def test_name_targets_carry_the_not_resolved_note_when_networks_are_excluded(self):
        note = "note: names are not resolved to addresses"
        self.assertIn(note, reasons("app.example.com"))
        self.assertIn(note, reasons("https://api.example.com/v2/orders"))
        self.assertNotIn(note, reasons("https://192.0.2.10/login"))
        self.assertNotIn(note, reasons("192.0.2.10"))
        document = fixture("rules-of-engagement.valid.json")
        document["exclusions"]["cidrs"] = []
        self.assertNotIn(note, verdict(document, "app.example.com")[1])
        self.assertTrue(in_scope("app.example.com"))

    def test_a_dot_segment_hidden_by_path_parameters_or_an_encoded_slash_cannot_be_parsed(self):
        for target in ("https://api.example.com/v2/..;/v1", "https://api.example.com/v2/.;/..;/v1",
                       "https://api.example.com/v1/files/..%2F..%2Fv2", "https://api.example.com/v2/..;x=1/v1",
                       "https://api.example.com/v2/%2e%2e;/v1", "https://api.example.com/v2/.;x/orders",
                       "https://api.example.com/v2/orders%2f..%2f..%2fv1", "https://api.example.com/v2/orders%2Fitems",
                       "https://api.example.com/v2/orders%5C..%5Cadmin", "https://api.example.com/v2/orders%5cx"):
            with self.subTest(target=target):
                self.assertFalse(in_scope(target))
                self.assertIn("cannot be parsed", reasons(target))
        # These reached an excluded path before; they stay out, now because the spelling itself is refused.
        for target in ("https://app.example.com/public/..;/admin", "https://app.example.com/admin/..;/public",
                       "https://app.example.com/admin%2Fusers"):
            with self.subTest(target=target):
                allowed, why = verdict(h4_document(), target)
                self.assertFalse(allowed, why)
                self.assertIn("cannot be parsed", why)
        # Plain dot segments and ordinary path parameters keep the handling they had.
        for target in ("https://api.example.com/v2/./orders", "https://api.example.com/v2/orders/../items",
                       "https://api.example.com/v2/orders;v=1/items", "https://api.example.com/v2/%2e%2e/v2/orders",
                       "https://api.example.com/v2/a..b/c", "https://api.example.com/v2/..a;x/c"):
            with self.subTest(target=target):
                self.assertTrue(in_scope(target), reasons(target))
        self.assertFalse(in_scope("https://api.example.com/v2/../v1"))
        self.assertIn("url is not covered by any listed target", reasons("https://api.example.com/v2/../v1"))
        for key in ("targets", "exclusions"):
            for entry in ("https://api.example.com/v3/..;/v2", "https://api.example.com/v3%2Fadmin",
                          "https://api.example.com/v3%5cadmin"):
                with self.subTest(key=key, entry=entry):
                    errors = self.errors_for(lambda doc: doc[key]["urls"].append(entry))
                    self.assertTrue(any(f"{key}.urls[1]: cannot be parsed" in error for error in errors), errors)

    def test_port_zero_is_not_the_default_port(self):
        for target in ("https://api.example.com:0/v2", "https://api.example.com:00/v2/orders", "http://app.example.com:0/"):
            with self.subTest(target=target):
                self.assertFalse(in_scope(target))
                self.assertIn("cannot be parsed", reasons(target))
        self.assertTrue(in_scope("https://api.example.com:443/v2"))
        self.assertTrue(in_scope("https://api.example.com:/v2"))
        errors = self.errors_for(lambda doc: doc["targets"]["urls"].append("https://api.example.com:0/v3"))
        self.assertTrue(any("targets.urls[1]: cannot be parsed" in error for error in errors), errors)

    def test_a_url_target_above_an_excluded_path_names_the_paths_that_stay_out(self):
        note = "note: excluded paths below this URL stay out of scope: "
        self.assertTrue(in_scope("https://api.example.com/v2"))
        self.assertIn(note + "/v2/admin", reasons("https://api.example.com/v2").split(" | "))
        for target in ("https://api.example.com/v2/orders", "https://api.example.com/v2/admin",
                       "https://api.example.com/v2/admin/users", "https://api.example.com/v1", "app.example.com"):
            with self.subTest(target=target):
                self.assertNotIn(note, reasons(target))
        document = fixture("rules-of-engagement.valid.json")
        document["exclusions"]["urls"] += ["http://api.example.com:8080/V2/Internal;x/keys",
                                           "https://other.example.com/v2/admin", "https://api.example.com/v3/admin"]
        allowed, why = verdict(document, "https://api.example.com/v2")
        self.assertTrue(allowed, why)
        self.assertIn(note + "/V2/Internal;x/keys, /v2/admin", why.split(" | "))
        self.assertIn(note + "/V2/Internal;x/keys", verdict(document, "https://api.example.com/v2/internal")[1].split(" | "))
        code, out, _ = self.cli(document, "--target", "https://api.example.com/v2", "--at", INSIDE, "--technique", "port-scan")
        self.assertEqual(0, code)
        self.assertEqual(1, sum(1 for line in out.splitlines() if "stay out of scope" in line), out)
        self.assertEqual("RESULT: IN SCOPE for target https://api.example.com/v2", out.splitlines()[-1])

    def test_text_output_survives_a_console_that_is_not_utf_8(self):
        roe = write_json(self.folder.name, "roe.json", fixture("rules-of-engagement.valid.json"))
        code, out, err = call_legacy_console(guard, ["check", roe, "--target", "198.51.100.1\u2603", "--at", INSIDE])
        self.assertEqual((1, ""), (code, err))
        self.assertEqual("RESULT: OUT OF SCOPE for target 198.51.100.1\\u2603", out.splitlines()[-1])
        code, out, err = call_legacy_console(guard, ["validate", self.folder.name + "/missing-\u2603.json"])
        self.assertEqual((2, ""), (code, out))
        self.assertIn("missing-\\u2603.json", err)

    def test_nesting_that_the_loader_accepts_never_raises(self):
        marker = "@@DEEP@@"
        deep = "[" * 3000 + '"x"' + "]" * 3000
        changes = {"engagement_id": lambda doc: doc.update(engagement_id=marker),
                   "version": lambda doc: doc.update(version=marker),
                   "a target": lambda doc: doc["targets"]["urls"].append(marker),
                   "an exclusion list": lambda doc: doc["exclusions"].update(hostnames=marker),
                   "the window": lambda doc: doc["window"].update(timezone=marker),
                   "a technique": lambda doc: doc["permitted_techniques"].append(marker),
                   "a contact": lambda doc: doc["emergency_contacts"].append(marker),
                   "a confirmation": lambda doc: doc["provider_policy_confirmation"][0].update(checked_on=marker),
                   "an unknown key": lambda doc: doc.update(notes=marker)}
        for label, change in changes.items():
            document = fixture("rules-of-engagement.valid.json")
            change(document)
            path = self.raw_file("nested.json", json.dumps(document).replace(json.dumps(marker), deep))
            for argv in (["validate", path], ["check", path, "--target", "192.0.2.10", "--at", INSIDE]):
                with self.subTest(where=label, command=argv[0]):
                    code, out, err = call(guard, argv)
                    self.assertIn(code, (0, 1))
                    self.assertNotIn("Traceback", out + err)


if __name__ == "__main__":
    unittest.main()

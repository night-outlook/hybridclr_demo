#!/usr/bin/env python3
"""Fresh S4 post-configuration identity checks on complete pinned source stores."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve(strict=True).parent
sys.path.insert(0, str(HERE))
import integration_d5b_identity_configuration_v2 as integration
import d5b_post_configuration_identity_v2 as post

SCOPE = ("checkoutObservations", "locationObservations", "remoteObservations")


class D5BS4PinnedPostConfiguration(integration.PinnedFixture, unittest.TestCase):
    def check_post_order(self):
        self.assertEqual(self.calls, ["observe_post_configuration_identity", "observe_identity_configuration",
                                     "observe_five_identities", "observe_runner_configuration",
                                     *integration.CONSUMERS, "observe_five_identities"])
        self.assertEqual(len(self.ap5_globals), 2)
        self.assertIsNot(self.ap5_globals[0], self.ap5_globals[1])

    def test_two_fresh_ap5_observations_agree_across_real_consumption(self):
        with self.observed():
            report = post.observe_post_configuration_identity(self.c, self.cp, self.i, self.ip).report
        self.check_post_order()
        self.assertEqual(report["result"], post.SUCCESS_RESULT)
        self.assertIs(report["postConfigurationObservationsMatched"], True)
        for key in ("stageCallsAttempted", "stageCallsReturned", "stageCallsCompleted"):
            self.assertEqual(report[key], ["composition", "postIdentity"])
        comparisons = [field + "." + phase for field in SCOPE for phase in ("before", "after")]
        self.assertEqual(report["comparisonCallsAttempted"], comparisons)
        self.assertEqual(report["comparisonCallsCompleted"], comparisons)
        identity, configuration = self.check_composition(report["observations"]["composition"])
        final = report["observations"]["postIdentity"]
        self.assertEqual(final["proposalGitBlob"], self.ip)
        self.assertIs(final["fixedFiveIdentityObservationVerified"], True)
        self.assertEqual(len(self.ref_calls), 20)
        def canonical(obj):
            return json.dumps(obj, separators=(",", ":"), sort_keys=True, allow_nan=False).encode()

        maps = {field: identity[field]["after"] for field in SCOPE}
        hashes = {field: hashlib.sha256(canonical(value)).hexdigest() for field, value in maps.items()}
        pass_digests = {}
        for label, observation in (("initial", identity), ("post", final)):
            pass_digests[label] = {}
            for phase in ("before", "after"):
                digests = {}
                for field in SCOPE:
                    raw = canonical(observation[field][phase])
                    self.assertEqual(raw, canonical(maps[field]), (label, phase, field))
                    digests[field] = hashlib.sha256(raw).hexdigest()
                pass_digests[label][phase] = digests
        receipt = self.receipt("R03D5BS4StablePostConfigurationIntegrationV2", report, identity, configuration)
        receipt["fullComparedFieldSha256"] = hashes
        receipt["stableIdentityMaps"] = maps
        receipt["identityMapDigestsByPass"] = pass_digests
        receipt["configurationArtifactObservation"] = configuration["artifactObservation"]
        integration.emit(receipt)

    def test_persistent_runner_plan_change_after_consumption_rejects_fresh_post_identity(self):
        with self.observed(change_after_configuration=True):
            with self.assertRaises(post.Rejected) as caught:
                post.observe_post_configuration_identity(self.c, self.cp, self.i, self.ip)
        self.check_post_order()
        report = caught.exception.report
        self.assertEqual(report["result"], post.REJECTED_RESULT)
        self.assertEqual(report["stageCallsAttempted"], ["composition", "postIdentity"])
        self.assertIs(report["postConfigurationObservationsMatched"], False)
        self.assertIs(report["candidateConfigurationFunctionsMayHaveRun"], True)
        self.assertEqual(report["stageCallsReturned"], ["composition"])
        self.assertEqual(report["stageCallsCompleted"], ["composition"])
        self.assertEqual(report["comparisonCallsAttempted"], [])
        self.assertEqual(report["comparisonCallsCompleted"], [])
        identity, configuration = self.check_composition(report["observations"]["composition"])
        self.assertIsNone(report["observations"]["postIdentity"])
        self.assertEqual(report["childRejection"]["stage"], "postIdentity")
        final = report["childRejection"]["diagnosticReport"]
        self.assertEqual(final["result"], "FiveIdentitiesRejected_NoExecutionAuthority")
        self.assertEqual(final["localPassesAttempted"], ["before"])
        self.assertEqual(final["localPassesCompleted"], [])
        self.assertEqual(final["checkoutCallsAttempted"], [{"pass": "before", "role": n} for n in integration.ROLES])
        self.assertEqual(set(final["checkoutObservations"]["before"]), set(integration.ROLES[:-1]))
        self.assertEqual(final["remoteCallsAttempted"], [])
        self.assertEqual(len(self.ref_calls), 10)
        self.assertEqual((self.repo / integration.PLAN).read_bytes(), self.selected[integration.PLAN] + b"\n")
        receipt = self.receipt("R03D5BS4ChangedPostConfigurationIntegrationV2", report, identity, configuration)
        receipt["postIdentity"] = {k: final[k] for k in (
            "result", "reason", "localPassesAttempted", "localPassesCompleted",
            "checkoutCallsAttempted", "remoteCallsAttempted")}
        receipt["mutationPersistedThroughRejection"] = True
        integration.emit(receipt)


if __name__ == "__main__":
    unittest.main()

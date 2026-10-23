from __future__ import annotations

import copy
import unittest

import test_state_cli as fixtures

sample_state = fixtures.sample_state
state_cli = fixtures.state_cli


class DeliveryReviewTests(unittest.TestCase):
    # Reuse isolated ledger setup, not the original test methods.
    setUp = fixtures.StateCliTests.setUp
    tearDown = fixtures.StateCliTests.tearDown
    cli = fixtures.StateCliTests.cli
    input = fixtures.StateCliTests.input
    init = fixtures.StateCliTests.init
    bind = fixtures.StateCliTests.bind
    replace_state = fixtures.StateCliTests.replace_state

    def final_candidate(self, risk="STANDARD"):
        state = sample_state(risk=risk)
        self.init(state)
        self.bind(state, inline=risk == "LIGHT")
        state["goal_complete"] = True
        state["stage"] = "ACCEPTED"
        if risk != "LIGHT":
            (self.project / "requirement-delivery-summary.md").write_text("业务交付摘要。\n")
        self.replace_state(state)
        return state

    def test_old_final_candidate_cannot_complete_without_delivery_report(self):
        state = self.final_candidate()
        del state["delivery_review"]
        self.replace_state(state)
        self.assertEqual(0, self.cli("check", "--action", "read")[0])
        self.assertEqual("DELIVERY_REVIEW_REQUIRED", self.cli("check", "--action", "complete")[1]["issues"][0]["code"])
        before = {name: (self.project / name).read_bytes() for name in state_cli.FILES}
        candidate = {**state, "stage_epoch": 2, "stage": "ACCEPTED"}
        self.assertNotEqual(0, self.cli("transition", "--input", self.input(candidate), "--expected-epoch", "1")[0])
        self.assertEqual(before, {name: (self.project / name).read_bytes() for name in state_cli.FILES})

    def test_non_final_unit_acceptance_keeps_existing_review_contract(self):
        state = self.final_candidate()
        state["goal_complete"] = False
        del state["delivery_review"]
        self.replace_state(state)
        self.assertEqual(0, self.cli("check", "--action", "complete")[0])
        del state["review"]["reviewer"]
        self.replace_state(state)
        self.assertEqual("DELIVERY_REVIEW_ISOLATION_REQUIRED", self.cli("check", "--action", "complete")[1]["issues"][0]["code"])

    def test_missing_self_or_inherited_context_reviewer_cannot_complete(self):
        state = self.final_candidate()
        invalid = ({}, None, {"kind": "parent"},
                   {**state["delivery_review"]["reviewer"], "agent_id": "fixture-implementer"},
                   {**state["delivery_review"]["reviewer"], "context_mode": "fork_all"},
                   {**state["delivery_review"]["reviewer"], "dispatch_ref": ""})
        for reviewer in invalid:
            candidate = copy.deepcopy(state)
            candidate["delivery_review"]["reviewer"] = reviewer
            self.replace_state(candidate)
            self.assertEqual("DELIVERY_REVIEW_ISOLATION_REQUIRED", self.cli("check", "--action", "complete")[1]["issues"][0]["code"])

    def test_both_advancement_modes_require_report_but_no_extra_human_answer(self):
        state = self.final_candidate()
        for mode in ("STAGED_CHECK", "GOAL_RESULT"):
            state["advancement_mode"] = mode
            report = state.pop("delivery_review")
            self.replace_state(state)
            self.assertEqual("DELIVERY_REVIEW_REQUIRED", self.cli("check", "--action", "complete")[1]["issues"][0]["code"])
            state["delivery_review"] = report
            self.replace_state(state)
            self.assertEqual(0, self.cli("check", "--action", "complete")[0])

    def test_open_findings_and_missing_or_bool_counters_block_final_acceptance(self):
        state = self.final_candidate()
        for key in ("open_blocker_count", "open_required_fix_count"):
            for value in (1, None, False):
                candidate = copy.deepcopy(state)
                candidate["delivery_review"][key] = value
                self.replace_state(candidate)
                self.assertEqual("DELIVERY_REVIEW_OPEN", self.cli("check", "--action", "complete")[1]["issues"][0]["code"])

    def test_only_final_mr_review_does_not_replace_whole_goal_review(self):
        state = self.final_candidate()
        for key, value in (("scope", "mr"), ("profile", "ordinary"), ("scope_paths", []), ("scope_paths", ["extra.py"])):
            candidate = copy.deepcopy(state)
            candidate["delivery_review"][key] = value
            self.replace_state(candidate)
            self.assertEqual("DELIVERY_REVIEW_REQUIRED", self.cli("check", "--action", "complete")[1]["issues"][0]["code"])

    def test_earlier_mr_change_invalidates_delivery_review_without_expanding_edit_scope(self):
        state = self.final_candidate()
        state["allowed_paths"] = ["app.py"]
        prior = self.repo / "earlier.py"
        prior.write_text("earlier = 1\n")
        paths = ["app.py", "earlier.py"]
        state["delivery_review"]["scope_paths"] = paths
        code, body = self.cli("snapshot", "--delivery-path", "app.py", "--delivery-path", "earlier.py", "--evidence", "reviews/a.md")
        self.assertEqual(0, code, body)
        state["delivery_review"]["code_digest"] = body["data"]["delivery_code_digest"]
        self.replace_state(state)
        self.assertEqual(0, self.cli("check", "--action", "complete")[0])
        self.assertNotEqual(0, self.cli("check", "--action", "edit", "--path", "earlier.py")[0])
        prior.write_text("earlier = 2\n")
        self.assertEqual("VERIFICATION_STALE", self.cli("check", "--action", "complete")[1]["issues"][0]["code"])

    def test_missing_changed_empty_and_non_review_reports_do_not_pass(self):
        state = self.final_candidate()
        report = self.project / "reviews/a.md"
        report.write_text("changed report\n")
        self.assertEqual("EVIDENCE_STALE", self.cli("check", "--action", "complete")[1]["issues"][0]["code"])
        report.unlink()
        self.assertNotEqual(0, self.cli("check", "--action", "complete")[0])
        report.write_text("")
        self.bind(state)
        self.replace_state(state)
        self.assertEqual("DELIVERY_REVIEW_REQUIRED", self.cli("check", "--action", "complete")[1]["issues"][0]["code"])
        for invalid in (".", "validation/a.md"):
            state["delivery_review"]["path"] = invalid
            self.replace_state(state)
            self.assertEqual("DELIVERY_REVIEW_REQUIRED", self.cli("check", "--action", "complete")[1]["issues"][0]["code"])

    def test_failed_review_and_unvalidated_fix_remain_incomplete(self):
        state = self.final_candidate()
        state["delivery_review"]["result"] = "FAIL"
        self.replace_state(state)
        self.assertNotEqual(0, self.cli("check", "--action", "complete")[0])
        state["delivery_review"]["result"] = "PASS"
        (self.repo / "app.py").write_text("value = 2\n")
        # Even a newly bound delivery report cannot refresh the unit validation.
        state["delivery_review"]["code_digest"] = state_cli.delivery_code_digest(self.repo, self.project, ["app.py"])
        self.replace_state(state)
        self.assertEqual("VERIFICATION_STALE", self.cli("check", "--action", "complete")[1]["issues"][0]["code"])

    def test_snapshot_covers_deleted_and_new_files_and_rejects_path_escape(self):
        state = self.final_candidate()
        paths = ["app.py", "deleted.py"]
        first = state_cli.delivery_code_digest(self.repo, self.project, paths)
        (self.repo / "deleted.py").write_text("newly present\n")
        self.assertNotEqual(first, state_cli.delivery_code_digest(self.repo, self.project, paths))
        outside = self.repo.parent / "outside.py"
        outside.write_text("outside\n")
        (self.repo / "link.py").symlink_to(outside)
        for path in ("../outside.py", "link.py", ".git/config", ".coder/demo/reviews/a.md", "services"):
            if path == "services":
                (self.repo / path).mkdir()
            code, body = self.cli("snapshot", "--delivery-path", path)
            self.assertNotEqual(0, code, body)

    def test_light_keeps_inline_report_and_no_full_chain(self):
        self.final_candidate("LIGHT")
        self.assertEqual(0, self.cli("check", "--action", "complete")[0])
        self.assertFalse((self.project / "gates.md").exists())
        self.assertFalse((self.project / "requirement-delivery-summary.md").exists())

    def test_goal_flag_cannot_be_persisted_in_non_accepted_transition_or_bootstrapped(self):
        state = sample_state()
        self.init(state)
        before = {name: (self.project / name).read_bytes() for name in state_cli.FILES}
        for stage in ("VERIFYING", "READY", "RUNNING"):
            candidate = {**state, "stage_epoch": 2, "stage": stage, "goal_complete": True}
            self.assertNotEqual(0, self.cli("transition", "--input", self.input(candidate), "--expected-epoch", "1")[0])
            self.assertEqual(before, {name: (self.project / name).read_bytes() for name in state_cli.FILES})
        for name in state_cli.FILES:
            (self.project / name).unlink()
        for complete in (False, True):
            candidate = {**state, "stage": "ACCEPTED", "goal_complete": complete}
            self.assertNotEqual(0, self.cli("init", "--input", self.input(candidate))[0])
            self.assertFalse(any((self.project / name).exists() for name in state_cli.FILES))

    def test_report_traversal_or_alias_into_validation_is_not_formal_review(self):
        state = self.final_candidate()
        for path in ("reviews/../validation/a.md", "reviews/alias.md"):
            if path.endswith("alias.md"):
                (self.project / path).symlink_to(self.project / "validation/a.md")
            candidate = copy.deepcopy(state)
            candidate["delivery_review"]["path"] = path
            candidate["delivery_review"]["evidence_digest"] = state_cli.evidence_digest(self.project / "validation/a.md")
            self.replace_state(candidate)
            self.assertEqual("DELIVERY_REVIEW_REQUIRED", self.cli("check", "--action", "complete")[1]["issues"][0]["code"])

    def test_internal_symlink_retarget_to_identical_content_invalidates_delivery_candidate(self):
        state = self.final_candidate()
        for name in ("target-a.py", "target-b.py"):
            (self.repo / name).write_text("same bytes\n")
        link = self.repo / "alias.py"
        link.symlink_to(self.repo / "target-a.py")
        paths = ["app.py", "alias.py"]
        state["delivery_review"]["scope_paths"] = paths
        state["delivery_review"]["code_digest"] = state_cli.delivery_code_digest(self.repo, self.project, paths)
        self.replace_state(state)
        self.assertEqual(0, self.cli("check", "--action", "complete")[0])
        link.unlink()
        link.symlink_to(self.repo / "target-b.py")
        self.assertEqual("VERIFICATION_STALE", self.cli("check", "--action", "complete")[1]["issues"][0]["code"])

    def test_multi_hop_link_changes_invalidate_review_even_with_same_final_target(self):
        state = self.final_candidate()
        (self.repo / "target.py").write_text("same bytes\n")
        for name in ("hop-a.py", "hop-b.py", "bridge.py"):
            (self.repo / name).symlink_to("target.py")
        alias = self.repo / "alias.py"
        alias.symlink_to("hop-a.py")
        paths = ["app.py", "alias.py", "hop-a.py", "hop-b.py", "target.py"]
        record = state["delivery_review"]
        record["scope_paths"] = paths
        record["code_digest"] = state_cli.delivery_code_digest(self.repo, self.project, paths)
        self.replace_state(state)
        self.assertEqual(0, self.cli("check", "--action", "complete")[0])
        alias.unlink()
        alias.symlink_to("hop-b.py")
        self.assertEqual("VERIFICATION_STALE", self.cli("check", "--action", "complete")[1]["issues"][0]["code"])
        record["code_digest"] = state_cli.delivery_code_digest(self.repo, self.project, paths)
        self.replace_state(state)
        (self.repo / "hop-b.py").unlink()
        (self.repo / "hop-b.py").symlink_to("bridge.py")
        self.assertEqual("VERIFICATION_STALE", self.cli("check", "--action", "complete")[1]["issues"][0]["code"])

    def test_nonfinal_unit_cannot_reuse_review_after_multi_hop_identity_change(self):
        state = sample_state()
        self.init(state)
        (self.repo / "target.py").write_text("same bytes\n")
        for name in ("hop-a.py", "hop-b.py"):
            (self.repo / name).symlink_to("target.py")
        alias = self.repo / "alias.py"
        alias.symlink_to("hop-a.py")
        state["code_paths"] = ["app.py", "alias.py", "hop-a.py", "hop-b.py", "target.py"]
        state["allowed_paths"] = list(state["code_paths"])
        self.bind(state)
        del state["delivery_review"]
        state["stage"] = "ACCEPTED"
        self.replace_state(state)
        self.assertEqual(0, self.cli("check", "--action", "complete")[0])
        before = {name: (self.project / name).read_bytes() for name in state_cli.FILES}
        alias.unlink()
        alias.symlink_to("hop-b.py")
        self.assertEqual("VERIFICATION_STALE", self.cli("check", "--action", "complete")[1]["issues"][0]["code"])
        candidate = {**state, "stage_epoch": 2}
        self.assertEqual("VERIFICATION_STALE", self.cli("transition", "--input", self.input(candidate), "--expected-epoch", "1")[1]["issues"][0]["code"])
        self.assertEqual(before, {name: (self.project / name).read_bytes() for name in state_cli.FILES})


if __name__ == "__main__":
    unittest.main()

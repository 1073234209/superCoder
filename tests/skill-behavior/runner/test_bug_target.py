from __future__ import annotations

import copy
import unittest

import test_state_cli as fixtures

state_cli = fixtures.state_cli


class BugTargetTests(unittest.TestCase):
    # Synthetic approvals exercise CLI bindings, never stand in for a real human answer.
    setUp = fixtures.StateCliTests.setUp
    tearDown = fixtures.StateCliTests.tearDown
    cli = fixtures.StateCliTests.cli
    input = fixtures.StateCliTests.input
    init = fixtures.StateCliTests.init
    bind = fixtures.StateCliTests.bind
    replace_state = fixtures.StateCliTests.replace_state

    def state(self, mode="STAGED_CHECK", stage="READY"):
        return {**fixtures.sample_state(risk="CONTROLLED", mode=mode), "task_kind": "BUG", "stage": stage}

    def confirm(self, state, revision=1):
        path = f"analysis/BUG-001-target-r{revision}.md"
        target = self.project / path
        target.write_text(f"# BUG-001 r{revision}\nRequest: save title 'A B'.\nExpected: preserve inner spaces.\nScope: title normalization.\n")
        sha = state_cli.evidence_digest(target)
        decision_path = f"decisions/D-BUG-001-r{revision}.md"
        decision = self.project / decision_path
        decision.parent.mkdir(exist_ok=True)
        decision.write_text(f"Synthetic test only: human fixture confirms BUG-001 r{revision}, digest {sha}.\n")
        state["bug_target"] = {"id": "BUG-001", "revision": revision, "path": path, "evidence_digest": sha,
                               "confirmation": {"state": "CONFIRMED", "source": "EXPLICIT_HUMAN_ANSWER",
                                                "target_id": "BUG-001", "target_revision": revision, "target_digest": sha,
                                                "decision_path": decision_path, "decision_digest": state_cli.evidence_digest(decision),
                                                "answer_ref": "fixture:explicit-target-answer", "actor": "fixture-human",
                                                "confirmed_at": "2026-10-16T16:00:00+08:00"}}
        self.bind_plan(state)
        return state

    def bind_plan(self, state, revision=1):
        path = "plans/a.md"
        plan = self.project / path
        plan.parent.mkdir(parents=True, exist_ok=True)
        if not plan.exists():
            plan.write_text("# Fix plan\nPreserve inner spaces in notes.py. Root cause: analysis/a.md.\n")
        sha = state_cli.evidence_digest(plan)
        decision_path = f"decisions/D-PLAN-001-r{revision}.md"
        decision = self.project / decision_path
        decision.parent.mkdir(exist_ok=True)
        decision.write_text(f"Synthetic test only: human fixture confirms PLAN-001 r{revision}, digest {sha}.\n")
        state["plan_confirmation"] = "CONFIRMED"
        state["plan_approval_source"] = "human"
        state["fix_plan"] = {"id": "PLAN-001", "revision": revision, "path": path, "evidence_digest": sha,
                             "root_cause_ref": "analysis/a.md",
                             "confirmation": {"state": "CONFIRMED", "source": "EXPLICIT_HUMAN_ANSWER",
                                              "plan_id": "PLAN-001", "plan_revision": revision, "plan_digest": sha,
                                              "decision_path": decision_path, "decision_digest": state_cli.evidence_digest(decision),
                                              "answer_ref": "fixture:explicit-plan-answer", "actor": "fixture-human",
                                              "confirmed_at": "2026-10-16T16:05:00+08:00"}}
        return state

    def bind_target(self, state):
        self.bind(state)
        for key in ("review", "validation", "delivery_review"):
            state[key]["bug_target_digest"] = state["bug_target"]["evidence_digest"]
        return state

    def transition(self, state):
        candidate = {**state, "stage_epoch": state["stage_epoch"] + 1}
        return self.cli("transition", "--input", self.input(candidate), "--expected-epoch", str(state["stage_epoch"]))

    def ledger_bytes(self):
        return {name: (self.project / name).read_bytes() for name in state_cli.FILES}

    def test_modes_allow_read_and_preparation_but_block_unconfirmed_start(self):
        state = self.state()
        self.init(state)
        for mode in ("STAGED_CHECK", "GOAL_RESULT"):
            candidate = {**state, "advancement_mode": mode, "stage": "RUNNING"}
            before = self.ledger_bytes()
            self.assertEqual("BUG_TARGET_CONFIRMATION_REQUIRED", self.transition(candidate)[1]["issues"][0]["code"])
            self.assertEqual(before, self.ledger_bytes())
        self.assertEqual(0, self.cli("check", "--action", "read")[0])

    def test_init_cannot_seed_executing_bug_without_approval(self):
        for stage in ("RUNNING", "VERIFYING", "ACCEPTED"):
            with self.subTest(stage=stage):
                code, body = self.cli("init", "--input", self.input(self.state(stage=stage)))
                self.assertNotEqual(0, code)
                self.assertEqual("BUG_TARGET_CONFIRMATION_REQUIRED", body["issues"][0]["code"])
                self.assertFalse(any((self.project / name).exists() for name in state_cli.FILES))

    def test_all_bug_kinds_and_target_marker_require_approval(self):
        self.init(self.state())
        for kind in ("BUG", "HOTFIX", "INCIDENT", "REGRESSION"):
            state = self.state(stage="RUNNING")
            state["task_kind"] = kind
            self.replace_state(state)
            self.assertEqual("BUG_TARGET_CONFIRMATION_REQUIRED", self.cli("check", "--action", "edit", "--path", "app.py")[1]["issues"][0]["code"])
        state.pop("task_kind")
        state["bug_target"] = None
        self.replace_state(state)
        self.assertEqual("BUG_TARGET_CONFIRMATION_REQUIRED", self.cli("check", "--action", "edit", "--path", "app.py")[1]["issues"][0]["code"])

    def test_auto_checked_plan_and_generic_authorization_do_not_approve_target(self):
        state = self.confirm(self.state(mode="GOAL_RESULT", stage="RUNNING"))
        self.init(state)
        state["plan_confirmation"] = "AUTO_CHECKED"
        for change in ({"state": "PENDING"}, {"source": "automatic_checks"}, {"answer_ref": ""}, {"actor": ""}, {"confirmed_at": ""}):
            candidate = copy.deepcopy(state)
            candidate["bug_target"]["confirmation"].update(change)
            self.replace_state(candidate)
            self.assertEqual("BUG_TARGET_CONFIRMATION_REQUIRED", self.cli("check", "--action", "edit", "--path", "app.py")[1]["issues"][0]["code"])

    def test_approval_is_bound_to_identity_revision_and_content(self):
        state = self.confirm(self.state(stage="RUNNING"))
        self.init(state)
        for change in ({"target_id": "BUG-OTHER"}, {"target_revision": 2}, {"target_revision": True}, {"target_digest": "0" * 64}):
            candidate = copy.deepcopy(state)
            candidate["bug_target"]["confirmation"].update(change)
            self.replace_state(candidate)
            self.assertEqual("BUG_TARGET_STALE", self.cli("check", "--action", "edit", "--path", "app.py")[1]["issues"][0]["code"])
        self.replace_state(state)
        target = self.project / state["bug_target"]["path"]
        target.write_text(target.read_text() + "Changed acceptance.\n")
        self.assertEqual("BUG_TARGET_STALE", self.cli("check", "--action", "edit", "--path", "app.py")[1]["issues"][0]["code"])

    def test_changed_or_missing_decision_blocks_edit(self):
        state = self.confirm(self.state(stage="RUNNING"))
        self.init(state)
        decision = self.project / state["bug_target"]["confirmation"]["decision_path"]
        decision.write_text("changed answer\n")
        self.assertEqual("BUG_TARGET_STALE", self.cli("check", "--action", "edit", "--path", "app.py")[1]["issues"][0]["code"])
        decision.unlink()
        self.assertEqual("BUG_TARGET_CONFIRMATION_REQUIRED", self.cli("check", "--action", "edit", "--path", "app.py")[1]["issues"][0]["code"])

    def test_target_and_decision_cannot_be_aliased_to_state_documents(self):
        state = self.confirm(self.state(stage="RUNNING"))
        self.init(state)
        (self.project / "analysis/alias.md").symlink_to("../gates.md")
        for path in ("gates.md", "analysis/../gates.md", "analysis/alias.md"):
            candidate = copy.deepcopy(state)
            candidate["bug_target"]["path"] = path
            self.replace_state(candidate)
            self.assertEqual("BUG_TARGET_CONFIRMATION_REQUIRED", self.cli("check", "--action", "edit", "--path", "app.py")[1]["issues"][0]["code"])

    def test_confirmed_target_allows_start_in_both_modes(self):
        state = self.confirm(self.state())
        self.init(state)
        for mode in ("STAGED_CHECK", "GOAL_RESULT"):
            state["advancement_mode"] = mode
            self.replace_state(state)
            code, body = self.transition({**state, "stage": "RUNNING"})
            self.assertEqual(0, code, body)
            self.assertEqual(0, self.cli("check", "--action", "edit", "--path", "app.py")[0])

    def test_auto_checked_plan_cannot_authorize_bug_edit(self):
        for mode in ("STAGED_CHECK", "GOAL_RESULT"):
            state = self.confirm(self.state(mode=mode, stage="RUNNING"))
            self.init(state)
            state["plan_confirmation"] = "AUTO_CHECKED"
            state["plan_approval_source"] = "automatic_checks"
            self.replace_state(state)
            self.assertEqual("PLAN_CONFIRMATION_REQUIRED", self.cli("check", "--action", "edit", "--path", "app.py")[1]["issues"][0]["code"])
            self.project.joinpath("gates.md").unlink()
            self.project.joinpath("coder-current-task.md").unlink()
            self.project.joinpath("project-progress.md").unlink()

    def test_confirmed_flag_without_plan_binding_blocks_running_init(self):
        state = self.confirm(self.state(stage="RUNNING"))
        state.pop("fix_plan")
        code, body = self.cli("init", "--input", self.input(state))
        self.assertNotEqual(0, code)
        self.assertEqual("PLAN_CONFIRMATION_REQUIRED", body["issues"][0]["code"])
        self.assertFalse(any((self.project / name).exists() for name in state_cli.FILES))

    def test_changed_plan_or_missing_root_cause_blocks_edit(self):
        state = self.confirm(self.state(stage="RUNNING"))
        self.init(state)
        plan = self.project / "plans/a.md"
        plan.write_text(plan.read_text() + "Also rewrite an unrelated module.\n")
        self.assertEqual("PLAN_CONFIRMATION_STALE", self.cli("check", "--action", "edit", "--path", "app.py")[1]["issues"][0]["code"])
        plan.write_text("# Fix plan\nPreserve inner spaces. Root cause remains analysis/a.md.\n")
        self.bind_plan(state)
        self.replace_state(state)
        self.assertEqual(0, self.cli("check", "--action", "edit", "--path", "app.py")[0])
        (self.project / "analysis/a.md").write_text("\n")
        self.assertEqual("ROOT_CAUSE_REQUIRED", self.cli("check", "--action", "edit", "--path", "app.py")[1]["issues"][0]["code"])
        (self.project / "analysis/a.md").write_text("Root cause at notes.py:trim, separate from the target snapshot.\n")
        state["source_chain"]["analysis"] = state["bug_target"]["path"]
        state["fix_plan"]["root_cause_ref"] = state["bug_target"]["path"]
        self.replace_state(state)
        self.assertEqual("ROOT_CAUSE_REQUIRED", self.cli("check", "--action", "edit", "--path", "app.py")[1]["issues"][0]["code"])

    def test_root_cause_change_does_not_require_target_reconfirmation(self):
        state = self.confirm(self.state(stage="RUNNING"))
        self.init(state)
        (self.project / "analysis/a.md").write_text("Root cause moved from parser to storage; business target unchanged.\n")
        self.assertEqual(0, self.cli("check", "--action", "edit", "--path", "app.py")[0])

    def test_old_target_evidence_cannot_accept_new_target_with_same_code(self):
        state = self.confirm(self.state(stage="RUNNING"))
        self.init(state)
        self.bind_target(state)
        old_digest = state["bug_target"]["evidence_digest"]
        self.confirm(state, revision=2)
        state["stage"] = "ACCEPTED"
        before = self.ledger_bytes()
        for key in ("review", "validation"):
            self.assertEqual("BUG_TARGET_STALE", self.transition(state)[1]["issues"][0]["code"])
            self.assertEqual(before, self.ledger_bytes())
            self.assertEqual(old_digest, state[key]["bug_target_digest"])
            state[key]["bug_target_digest"] = state["bug_target"]["evidence_digest"]
        self.assertEqual(0, self.transition(state)[0])

    def test_final_delivery_and_next_unit_also_bind_target(self):
        state = self.confirm(self.state(mode="GOAL_RESULT", stage="RUNNING"))
        self.init(state)
        self.bind_target(state)
        state["stage"] = "ACCEPTED"
        state["goal_complete"] = True
        (self.project / "requirement-delivery-summary.md").write_text("Business result verified.\n")
        state["delivery_review"].pop("bug_target_digest")
        self.replace_state(state)
        self.assertEqual("BUG_TARGET_STALE", self.cli("check", "--action", "complete")[1]["issues"][0]["code"])
        state["delivery_review"]["bug_target_digest"] = state["bug_target"]["evidence_digest"]
        self.replace_state(state)
        self.assertEqual(0, self.cli("check", "--action", "complete")[0])
        state["goal_complete"] = False
        state["next_unit"] = {"unit_id": "MR-B", "contract_revision": 1, "contract_path": "mrs/b.md", "cp4": "PASS", "dependency_evidence": []}
        state["bug_target"]["confirmation"]["state"] = "PENDING"
        self.replace_state(state)
        self.assertEqual("BUG_TARGET_CONFIRMATION_REQUIRED", self.cli("check", "--action", "start-next")[1]["issues"][0]["code"])

    def test_classification_removal_and_direct_verifying_do_not_bypass_confirmation(self):
        state = self.state()
        self.init(state)
        before = self.ledger_bytes()
        for candidate in ({**state, "task_kind": "FEATURE", "stage": "RUNNING"}, {**state, "stage": "VERIFYING"}):
            self.assertEqual("BUG_TARGET_CONFIRMATION_REQUIRED", self.transition(candidate)[1]["issues"][0]["code"])
            self.assertEqual(before, self.ledger_bytes())

    def test_feature_rework_keeps_existing_authorization_but_new_bug_target_needs_confirmation(self):
        state = {**fixtures.sample_state(), "task_kind": "FEATURE"}
        self.init(state)
        for mode in ("STAGED_CHECK", "GOAL_RESULT"):
            candidate = {**state, "advancement_mode": mode}
            self.replace_state(candidate)
            self.assertEqual(0, self.cli("check", "--action", "edit", "--path", "app.py")[0])
            before = self.ledger_bytes()
            self.assertEqual("BUG_TARGET_CONFIRMATION_REQUIRED", self.transition({**candidate, "task_kind": "BUG"})[1]["issues"][0]["code"])
            self.assertEqual(before, self.ledger_bytes())


if __name__ == "__main__":
    unittest.main()

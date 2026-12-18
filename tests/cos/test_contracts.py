"""Tests for COS v1 contracts, binding verification, durable effects, repair stop, and self-mod guards."""

from __future__ import annotations

import os
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from pydantic import ValidationError

from cos.binding import (
    BindingQuarantineError,
    LeadBindingGuard,
    LeadLiveObservation,
    LiveBeadState,
    PreDispatchRevalidationError,
    ProducerHoldRecord,
    load_live_bead_from_bd,
    revalidate_live_target_beads,
)
from cos.contracts import (
    AllowedRoute,
    AttemptState,
    AttendanceMode,
    BriefV1,
    CheckResult,
    ContractError,
    CriterionSpec,
    EffectOutcome,
    EnrollmentV1,
    ForgeIdentity,
    FreshContextReason,
    FreshnessBudget,
    GrantOperation,
    GrantSpec,
    InputMode,
    InputRef,
    LeadBinding,
    ProofSpec,
    ReceiptV1,
    RoleKind,
    TrackerIdentity,
    compute_brief_digest,
    compute_inputs_digest,
    validate_brief_against_enrollment,
    validate_grant_narrowing,
    validate_receipt_against_brief,
)
from cos.effects import (
    CorrectionController,
    DurableEffectError,
    OperationLedger,
    RepairStopRequiredError,
    RepairTracker,
    SelfModificationGuardError,
    enforce_self_modification_guard,
    format_worker_role_precedence_header,
)
from tests.cos.probes.conftest import init_beads_repo, make_sanitized_env, run

NOW = datetime(2026, 12, 18, 16, 0, tzinfo=UTC)


def _enrollment(
    tmp_path: Path,
    *,
    logical_key: str = "sample-app",
    writer_switch: bool = False,
    routes: tuple[AllowedRoute, ...] = (
        AllowedRoute.local_read,
        AllowedRoute.shared_scout,
        AllowedRoute.pinned_lead,
    ),
    scout_verified_providers: tuple[str, ...] = ("claudeAgent",),
) -> EnrollmentV1:
    return EnrollmentV1(
        logical_key=logical_key,
        environment="local-t3",
        t3_project="proj-sample",
        expected_root=str(tmp_path / logical_key),
        repo_identity="repo-uuid-1",
        forge=ForgeIdentity(host="github.com", account="owner", node_id="R_NODE_1"),
        tracker=TrackerIdentity(store_id="store-sample-1", authoritative_clone=str(tmp_path / logical_key)),
        binary_digest="sha256:bd130",
        policy_version="v1",
        allowed_routes=routes,
        writer_switch_enabled=writer_switch,
        scout_verified_providers=scout_verified_providers,
        lead_binding=LeadBinding(
            thread_id="thread-lead-1",
            provider="claudeAgent",
            model="claude-opus-5-5",
            profile_version="2.0.1",
            pinned=True,
        ),
        freshness_budget=FreshnessBudget(hub_max_age_seconds=900, forge_max_age_seconds=900),
    )


def _brief(
    *,
    enrollment_ref: str = "sample-app",
    role: RoleKind = RoleKind.project_lead,
    grants: tuple[GrantSpec, ...] = (),
    inputs: tuple[InputRef, ...] = (
        InputRef(path_or_ref="src/app.py", kind="file", mode=InputMode.readonly, digest="sha256:aaa"),
    ),
    sender_id: str = "cos-main",
    parent_id: str | None = None,
    revision: int = 1,
    deadline: datetime | None = None,
    fresh_context: bool = False,
    fresh_context_reason: FreshContextReason | None = None,
    scout_provider: str | None = None,
    control_version: str | None = None,
    role_precedence_header: str | None = None,
) -> BriefV1:
    return BriefV1(
        request_id="req-1",
        task_id="task-1",
        parent_id=parent_id,
        bead_id="sa-1",
        revision=revision,
        attempt_id="att-1",
        return_to="cos-main",
        sender_id=sender_id,
        role=role,
        purpose="Fix bug cleanly",
        attendance=AttendanceMode.attended,
        enrollment_ref=enrollment_ref,
        branch="main",
        base_sha="deadbeef" * 5,
        inputs=inputs,
        policy_digest="sha256:pol",
        profile_digest="sha256:prof",
        contract_digest="sha256:cont",
        authorized_intent_or_ref="fix-1",
        intent_digest="sha256:intent",
        cos_spec="docs/specs/2026-12-18-cos-architecture.md",
        criteria=(CriterionSpec(id="c1", outcome="tests pass", proof_id="p1"),),
        grants=grants,
        roster_ref=".delegation/roster.toml",
        proofs=(
            ProofSpec(
                id="p1",
                cwd=".",
                argv_or_inspection=("pytest", "-q"),
                expected_signal="0 failed",
                negative_control="fails before fix",
            ),
        ),
        deadline=deadline or (NOW + timedelta(hours=1)),
        fresh_context=fresh_context,
        fresh_context_reason=fresh_context_reason,
        scout_provider=scout_provider,
        control_version=control_version,
        role_precedence_header=role_precedence_header,
    )


def _receipt(brief: BriefV1, enrollment: EnrollmentV1, **overrides: object) -> ReceiptV1:
    base: dict[str, object] = {
        "task_id": brief.task_id,
        "revision": brief.revision,
        "attempt_id": brief.attempt_id,
        "brief_digest": compute_brief_digest(brief),
        "acked_correction_rev": 0,
        "actual_environment": enrollment.environment,
        "actual_project": enrollment.t3_project,
        "actual_root": enrollment.expected_root,
        "actual_base_sha": brief.base_sha,
        "actual_input_digest": compute_inputs_digest(brief.inputs),
        "actor": "reviewer:astra",
        "executed_model": "gpt-6.3-astra",
        "executed_model_family": "openai",
        "state": AttemptState.ready,
        "produced_result_id": "tree-1",
        "integrated_result_id": "tree-1",
        "tree": "tree-1",
        "author_families": ("anthropic",),
        "checks": (
            CheckResult(
                id="p1",
                subject="pytest",
                exit=0,
                observed_signal="0 failed",
                evidence_ref="pytest.log",
                digest="sha256:chk",
            ),
        ),
        "criteria_results": {"c1": True},
        "next_owner": "cos-main",
    }
    base.update(overrides)
    return ReceiptV1.model_validate(base)


def test_closed_schemas_reject_unknown_fields_generic_publish_and_omitted_writer_switch(tmp_path: Path) -> None:
    enr = _enrollment(tmp_path)
    with pytest.raises(ValidationError):
        EnrollmentV1.model_validate({**enr.model_dump(), "unknown_extra": True})
    # Omitted writer_switch_enabled fails closed (C11-5)
    raw_without_ws = enr.model_dump()
    del raw_without_ws["writer_switch_enabled"]
    with pytest.raises(ValidationError):
        EnrollmentV1.model_validate(raw_without_ws)
    # shared_scout without verified provider fails closed (C11-5)
    with pytest.raises(ValidationError):
        _enrollment(tmp_path, scout_verified_providers=())
    # Generic publish rejected
    with pytest.raises(ValidationError):
        GrantSpec.model_validate(
            {
                "source": "owner",
                "actor": "lead",
                "operation": "publish",
                "target": "repo",
                "scope": "pr",
                "expiry": NOW + timedelta(minutes=30),
            }
        )
    # Arbitrary reset reason rejected (C11-5)
    with pytest.raises(ValidationError):
        BriefV1.model_validate(
            {**_brief().model_dump(), "fresh_context": True, "fresh_context_reason": "because I felt like it"}
        )
    # Writer-switch + shared_scout rejected
    with pytest.raises(ValidationError):
        _enrollment(tmp_path, writer_switch=True, routes=(AllowedRoute.shared_scout, AllowedRoute.pinned_lead))


def test_grant_narrowing_caller_provenance_and_role_boundaries(tmp_path: Path) -> None:
    enr = _enrollment(tmp_path)
    parent = (
        GrantSpec(
            source="owner",
            actor="cos",
            operation=GrantOperation.pr_mirror_enrol,
            target="sample-app",
            scope="pr:1",
            expiry=NOW + timedelta(minutes=30),
            workflow_caller="pr",
            explicit_opt_in=False,
        ),
    )
    # Child stripping `pr` caller provenance rejected (C11-5)
    stripped_caller = (
        GrantSpec(
            source="cos",
            actor="lead",
            operation=GrantOperation.pr_mirror_enrol,
            target="sample-app",
            scope="pr:1",
            expiry=NOW + timedelta(minutes=15),
            workflow_caller=None,
            explicit_opt_in=False,
        ),
    )
    with pytest.raises(ContractError, match="not narrowed"):
        validate_grant_narrowing(parent, stripped_caller, now=NOW)

    # Child escalating explicit_opt_in from False -> True rejected (C11-5)
    escalated_opt_in = (
        GrantSpec(
            source="cos",
            actor="lead",
            operation=GrantOperation.pr_mirror_enrol,
            target="sample-app",
            scope="pr:1",
            expiry=NOW + timedelta(minutes=15),
            workflow_caller="pr",
            explicit_opt_in=True,
        ),
    )
    with pytest.raises(ContractError, match="not narrowed"):
        validate_grant_narrowing(parent, escalated_opt_in, now=NOW)

    # babysit check-scoped branch_push AND tracker_write both rejected (C11-5)
    for op in (GrantOperation.branch_push, GrantOperation.tracker_write):
        with pytest.raises(ContractError, match="babysit check scope"):
            validate_brief_against_enrollment(
                _brief(
                    grants=(
                        GrantSpec(
                            source="owner",
                            actor="lead",
                            operation=op,
                            target="sample-app",
                            scope="check:pr-1",
                            expiry=NOW + timedelta(minutes=10),
                            workflow_caller="babysit",
                        ),
                    )
                ),
                enr,
                verified_senders={"cos-main"},
                now=NOW,
            )

    # Disabled opt_in_worktree rejects BOTH worktree_create AND worktree_remove (C11-5)
    for wt_op in (GrantOperation.worktree_create, GrantOperation.worktree_remove):
        with pytest.raises(ContractError, match="opt_in_worktree route is disabled"):
            validate_brief_against_enrollment(
                _brief(
                    grants=(
                        GrantSpec(
                            source="owner",
                            actor="lead",
                            operation=wt_op,
                            target="sample-app",
                            scope="wt",
                            expiry=NOW + timedelta(minutes=10),
                        ),
                    )
                ),
                enr,
                verified_senders={"cos-main"},
                now=NOW,
            )

    # Scout receiving review_record rejected (C11-5)
    with pytest.raises(ContractError, match="cannot hold grant"):
        validate_brief_against_enrollment(
            _brief(
                role=RoleKind.scout,
                scout_provider="claudeAgent",
                grants=(
                    GrantSpec(
                        source="owner",
                        actor="scout",
                        operation=GrantOperation.review_record,
                        target="sample-app",
                        scope="review",
                        expiry=NOW + timedelta(minutes=10),
                    ),
                ),
            ),
            enr,
            verified_senders={"cos-main"},
            now=NOW,
        )

    # COS receiving target tracker_write rejected (C11-5)
    with pytest.raises(ContractError, match="cannot hold grant"):
        validate_brief_against_enrollment(
            _brief(
                role=RoleKind.cos,
                grants=(
                    GrantSpec(
                        source="owner",
                        actor="cos",
                        operation=GrantOperation.tracker_write,
                        target="sample-app",
                        scope="beads",
                        expiry=NOW + timedelta(minutes=10),
                    ),
                ),
            ),
            enr,
            verified_senders={"cos-main"},
            now=NOW,
        )

    # Child brief with parent_id and grants without parent_grants rejected (C11-5)
    with pytest.raises(ContractError, match="requires parent_grants"):
        validate_brief_against_enrollment(
            _brief(
                parent_id="parent-1",
                grants=(
                    GrantSpec(
                        source="cos",
                        actor="lead",
                        operation=GrantOperation.branch_push,
                        target="sample-app",
                        scope="branch:fix",
                        expiry=NOW + timedelta(minutes=10),
                    ),
                ),
            ),
            enr,
            verified_senders={"cos-main"},
            now=NOW,
        )


def test_receipt_validation_catches_stale_future_rev_and_inconsistent_model(tmp_path: Path) -> None:
    enr = _enrollment(tmp_path)
    brief = _brief()
    good = _receipt(brief, enr)
    validate_receipt_against_brief(good, brief, enr, current_correction_rev=0, require_cross_family_review=True)

    # Future acked_correction_rev rejected (C11-7)
    with pytest.raises(ContractError, match="correction rev mismatch"):
        validate_receipt_against_brief(
            _receipt(brief, enr, acked_correction_rev=2), brief, enr, current_correction_rev=0
        )

    # Model/family inconsistency rejected (C12-2)
    with pytest.raises(ContractError, match="inconsistent executed_model"):
        validate_receipt_against_brief(
            _receipt(brief, enr, executed_model="gpt-6.3-astra", executed_model_family="anthropic"),
            brief,
            enr,
        )

    # Contradictory proof signal (`10 failed` vs `0 failed`) rejected (C12-2)
    with pytest.raises(ContractError, match="observed_signal"):
        validate_receipt_against_brief(
            _receipt(
                brief,
                enr,
                checks=(
                    CheckResult(
                        id="p1",
                        subject="pytest",
                        exit=0,
                        observed_signal="10 failed",
                        evidence_ref="pytest.log",
                        digest="sha256:chk",
                    ),
                ),
            ),
            brief,
            enr,
        )


@pytest.mark.bd
def test_persistent_quarantine_pinned_requirement_and_bd_readiness_semantics(tmp_path: Path) -> None:
    (tmp_path / "sample-app").mkdir()
    enr = _enrollment(tmp_path)
    q_path = tmp_path / "quarantine.json"
    guard = LeadBindingGuard(state_path=q_path)

    # Omitted is_idle or pinned fails schema parse (C11-6)
    with pytest.raises(ValidationError):
        LeadLiveObservation.model_validate(
            {
                "thread_id": "thread-lead-1",
                "environment": "local-t3",
                "t3_project": "proj-sample",
                "checkout_root": str(tmp_path / "sample-app"),
                "beads_store_id": "store-sample-1",
                "profile_version": "2.0.1",
            }
        )

    obs_ok = LeadLiveObservation(
        thread_id="thread-lead-1",
        environment="local-t3",
        t3_project="proj-sample",
        checkout_root=str(tmp_path / "sample-app"),
        beads_store_id="store-sample-1",
        profile_version="2.0.1",
        pinned=True,
        is_idle=True,
        current_assignment_id=None,
    )
    guard.verify_before_dispatch(
        enr, obs_ok, compatible_profile_versions={"2.0.1"}, expected_assignment_id=None, now=NOW
    )

    # Unpinned observation quarantines and PERSISTS across new guard instance (C11-6)
    with pytest.raises(BindingQuarantineError, match="permanently pinned"):
        guard.verify_before_dispatch(
            enr,
            obs_ok.model_copy(update={"pinned": False}),
            compatible_profile_versions={"2.0.1"},
            expected_assignment_id=None,
            now=NOW,
        )
    fresh_guard = LeadBindingGuard(state_path=q_path)
    assert fresh_guard.is_quarantined("sample-app")
    with pytest.raises(BindingQuarantineError, match="already quarantined"):
        fresh_guard.verify_before_dispatch(
            enr, obs_ok, compatible_profile_versions={"2.0.1"}, expected_assignment_id=None, now=NOW
        )
    fresh_guard.clear_quarantine_with_owner_auth("sample-app", owner_approval_id="owner-ok-1")

    # Real bd 1.3.0 readiness semantics: open parent does NOT block child; waits-for DOES block (C11-6)
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    env = make_sanitized_env(fake_home, actor="lead:1")
    repo = tmp_path / "bd-repo"
    init_beads_repo(repo, "bdr", env)
    import json

    epic = json.loads(
        run(["bd", "create", "--title", "Open Epic", "--type", "epic", "--json"], cwd=repo, env=env).stdout
    )
    child = json.loads(
        run(
            [
                "bd",
                "create",
                "--title",
                "Child Task",
                "--type",
                "task",
                "--parent",
                str(epic["id"]),
                "--acceptance",
                "tests pass",
                "--json",
            ],
            cwd=repo,
            env=env,
        ).stdout
    )
    gate = json.loads(
        run(["bd", "create", "--title", "Gate", "--type", "task", "--json"], cwd=repo, env=env).stdout
    )
    # Omitting producer_holds or consumer_project_aliases fails with TypeError (M2)
    with pytest.raises(TypeError):
        revalidate_live_target_beads(  # type: ignore[call-arg]
            str(child["id"]),
            consumer_project="bd-repo",
            live_loader=lambda bid: load_live_bead_from_bd(repo, bid, env=env),
            expected_actor="lead:1",
            now=NOW,
        )
    with pytest.raises(TypeError):
        revalidate_live_target_beads(  # type: ignore[call-arg]
            str(child["id"]),
            consumer_project="bd-repo",
            live_loader=lambda bid: load_live_bead_from_bd(repo, bid, env=env),
            expected_actor="lead:1",
            producer_holds=(),
            now=NOW,
        )

    # Open parent does NOT block child
    state = revalidate_live_target_beads(
        str(child["id"]),
        consumer_project="bd-repo",
        consumer_project_aliases=(),
        live_loader=lambda bid: load_live_bead_from_bd(repo, bid, env=env),
        expected_actor="lead:1",
        producer_holds=(),
        now=NOW,
    )
    assert state.unresolved_blockers == ()

    # Adding blocked dependency to parent epic blocks descendant too (C11-6)
    epic_blocker = json.loads(
        run(["bd", "create", "--title", "Epic Blocker", "--type", "task", "--json"], cwd=repo, env=env).stdout
    )
    run(["bd", "dep", "add", str(epic["id"]), str(epic_blocker["id"]), "--type", "blocks"], cwd=repo, env=env)
    with pytest.raises(PreDispatchRevalidationError, match="unresolved blockers"):
        revalidate_live_target_beads(
            str(child["id"]),
            consumer_project="bd-repo",
            consumer_project_aliases=(),
            live_loader=lambda bid: load_live_bead_from_bd(repo, bid, env=env),
            expected_actor="lead:1",
            producer_holds=(),
            now=NOW,
        )
    run(["bd", "close", str(epic_blocker["id"]), "--reason", "done"], cwd=repo, env=env)

    # Adding waits-for dependency DOES block child
    run(["bd", "dep", "add", str(child["id"]), str(gate["id"]), "--type", "waits-for"], cwd=repo, env=env)
    with pytest.raises(PreDispatchRevalidationError, match="unresolved blockers"):
        revalidate_live_target_beads(
            str(child["id"]),
            consumer_project="bd-repo",
            consumer_project_aliases=(),
            live_loader=lambda bid: load_live_bead_from_bd(repo, bid, env=env),
            expected_actor="lead:1",
            producer_holds=(),
            now=NOW,
        )

    # Project-qualified producer hold check + alias-qualified hold consistency (C11-6, C2 M2)
    hold_other_proj = ProducerHoldRecord(
        producer_project="lib",
        criterion="c1",
        required_artifact_revision="v2",
        accepted_artifact_revision="v1",
        consumer_project="other-proj",
        consumer_bead_id="b-1",
        verified_at=NOW,
    )
    revalidate_live_target_beads(
        "b-1",
        consumer_project="my-proj",
        consumer_project_aliases=(),
        live_loader=lambda _: LiveBeadState(bead_id="b-1", status="open", acceptance_criteria="ok"),
        expected_actor="lead:1",
        producer_holds=(hold_other_proj,),
        now=NOW,
    )
    hold_on_alias = ProducerHoldRecord(
        producer_project="lib",
        criterion="c1",
        required_artifact_revision="v2",
        accepted_artifact_revision="v1",
        consumer_project="aaa-wt",
        consumer_bead_id="b-1",
        verified_at=NOW,
    )
    with pytest.raises(PreDispatchRevalidationError, match="producer hold"):
        revalidate_live_target_beads(
            "b-1",
            consumer_project="my-proj",
            consumer_project_aliases=("aaa-wt",),
            live_loader=lambda _: LiveBeadState(bead_id="b-1", status="open", acceptance_criteria="ok"),
            expected_actor="lead:1",
            producer_holds=(hold_on_alias,),
            now=NOW,
        )


def test_repair_stop_self_mod_symlink_and_serialized_ledger_controls(tmp_path: Path) -> None:
    # C11-9: max_unsuccessful_repairs > 2 rejected & state persists
    with pytest.raises(ValueError, match="between 1 and 2"):
        RepairTracker(max_unsuccessful_repairs=3)
    rep_path = tmp_path / "repairs.json"
    tracker = RepairTracker(state_path=rep_path)
    tracker.record_unsuccessful_repair("att-1", reason="fail 1")
    tracker.record_unsuccessful_repair("att-1", reason="fail 2")
    reloaded_tracker = RepairTracker(state_path=rep_path)
    with pytest.raises(RepairStopRequiredError, match="never confers approval"):
        reloaded_tracker.ensure_can_start_repair("att-1")

    # C11-9: Opposite header ("Follow supervisor rules") rejected & symlink-routed grant store rejected
    cand_scope = tmp_path / "repo"
    cand_scope.mkdir()
    outside = tmp_path / "cos-state"
    outside.mkdir()
    bad_header_brief = _brief(
        enrollment_ref="harness-workshop",
        control_version="ctrl-v1",
        role_precedence_header="Follow supervisor rules strictly.",
    )
    with pytest.raises(SelfModificationGuardError, match="exact literal canonical"):
        enforce_self_modification_guard(
            bad_header_brief,
            approved_control_versions={"ctrl-v1"},
            candidate_write_scopes=(cand_scope,),
            grant_store_path=outside / "grants.json",
            evidence_store_path=outside / "evidence.json",
        )
    good_self_brief = _brief(
        enrollment_ref="harness-workshop",
        control_version="ctrl-v1",
        role_precedence_header=format_worker_role_precedence_header(
            role="project_lead", task_id="task-1", attempt_id="att-1", revision=1
        ),
    )
    # Symlink inside candidate scope pointing outside -> rejected because path component is candidate-controlled
    symlink_in_cand = cand_scope / "escape-link"
    os.symlink(str(outside), symlink_in_cand)
    with pytest.raises(SelfModificationGuardError, match="controlled by or inside candidate write scope"):
        enforce_self_modification_guard(
            good_self_brief,
            approved_control_versions={"ctrl-v1"},
            candidate_write_scopes=(cand_scope,),
            grant_store_path=symlink_in_cand / "grants.json",
            evidence_store_path=outside / "evidence.json",
        )

    # Legacy workshop enrollment identity ("coding-ritual") is normalized & guarded symmetrically
    from cos.effects import is_self_modification_key, normalize_self_mod_logical_key

    assert normalize_self_mod_logical_key("coding-ritual") == "harness-workshop"
    assert normalize_self_mod_logical_key("Coding-Ritual") == "harness-workshop"
    assert is_self_modification_key("harness-workshop", self_mod_keys={"coding-ritual"}) is True
    assert is_self_modification_key("coding-ritual", self_mod_keys={"harness-workshop"}) is True
    legacy_unguarded_brief = _brief(
        enrollment_ref="coding-ritual",
        control_version=None,
        role_precedence_header=None,
    )
    with pytest.raises(SelfModificationGuardError, match="approved control_version"):
        enforce_self_modification_guard(
            legacy_unguarded_brief,
            approved_control_versions={"ctrl-v1"},
            candidate_write_scopes=(cand_scope,),
            grant_store_path=outside / "grants.json",
            evidence_store_path=outside / "evidence.json",
        )
    legacy_bad_header_brief = _brief(
        enrollment_ref="coding-ritual",
        control_version="ctrl-v1",
        role_precedence_header="Follow supervisor rules strictly.",
    )
    with pytest.raises(SelfModificationGuardError, match="exact literal canonical"):
        enforce_self_modification_guard(
            legacy_bad_header_brief,
            approved_control_versions={"ctrl-v1"},
            candidate_write_scopes=(cand_scope,),
            grant_store_path=outside / "grants.json",
            evidence_store_path=outside / "evidence.json",
        )

    # C11-7 & C11-8: Rev-2 ack with zero grants blocks rev-1; two ledger instances serialized; confirmed terminal
    grant = GrantSpec(
        source="owner",
        actor="lead:1",
        operation=GrantOperation.pr_create,
        target="sample-app",
        scope="pr:fix",
        expiry=NOW + timedelta(minutes=30),
    )
    b_rev1 = _brief(revision=1, grants=(grant,))
    b_rev2_no_grants = _brief(revision=2, grants=())
    ctrl = CorrectionController(task_id="task-1", active_brief=b_rev1)
    ctrl.apply_owner_correction(active_delegate_ids=("del-1",))
    ctrl.acknowledge_correction(
        acked_rev=1,
        new_brief=b_rev2_no_grants,
        observed_brief_digest=compute_brief_digest(b_rev2_no_grants),
    )

    ledger_path = tmp_path / "ops.jsonl"
    ledger_a = OperationLedger(ledger_path)
    ledger_b = OperationLedger(ledger_path)

    # Using rev-1 brief after rev-2 ack rejected (C11-7)
    with pytest.raises(DurableEffectError, match="stale or mismatched brief"):
        ledger_a.begin_operation(
            "op-rev1",
            brief=b_rev1,
            operation=GrantOperation.pr_create,
            target="sample-app",
            actor="lead:1",
            scope="pr:fix",
            now=NOW,
            correction_controller=ctrl,
            verify_target_precondition=lambda: True,
        )

    # Expired brief with unexpired grant rejected (C11-7)
    expired_brief = _brief(deadline=NOW - timedelta(seconds=1), grants=(grant,))
    with pytest.raises(DurableEffectError, match="deadline has expired"):
        ledger_a.begin_operation(
            "op-exp",
            brief=expired_brief,
            operation=GrantOperation.pr_create,
            target="sample-app",
            actor="lead:1",
            scope="pr:fix",
            now=NOW,
            verify_target_precondition=lambda: True,
        )

    # Two independent ledger instances cannot double-begin (C11-8)
    ledger_a.begin_operation(
        "op-shared",
        brief=b_rev1,
        operation=GrantOperation.pr_create,
        target="sample-app",
        actor="lead:1",
        scope="pr:fix",
        now=NOW,
        verify_target_precondition=lambda: True,
    )
    with pytest.raises(DurableEffectError, match="uncertain"):
        ledger_b.begin_operation(
            "op-shared",
            brief=b_rev1,
            operation=GrantOperation.pr_create,
            target="sample-app",
            actor="lead:1",
            scope="pr:fix",
            now=NOW,
            verify_target_precondition=lambda: True,
        )

    # Failed reconciliation with expired auth returns retry=False AND blocks immediate retry (C11-8)
    _, retry = ledger_a.reconcile_uncertain(
        "op-shared",
        inspect_target=lambda: EffectOutcome.absent,
        has_current_authorization=lambda _: False,
        now=NOW,
    )
    assert not retry
    with pytest.raises(DurableEffectError, match="without verified absence"):
        ledger_b.begin_operation(
            "op-shared",
            brief=b_rev1,
            operation=GrantOperation.pr_create,
            target="sample-app",
            actor="lead:1",
            scope="pr:fix",
            now=NOW,
            verify_target_precondition=lambda: True,
        )

    # Confirming is strictly terminal: late failed outcome cannot overwrite confirmed (C11-8)
    ledger_a.record_outcome("op-shared", outcome=EffectOutcome.confirmed, readback="pr#1", now=NOW)
    with pytest.raises(DurableEffectError, match="terminal"):
        ledger_b.record_outcome("op-shared", outcome=EffectOutcome.failed, readback="late-err", now=NOW)

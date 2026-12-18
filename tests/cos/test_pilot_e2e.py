"""Deterministic 2-project git + bd 1.3.0 Phase C1 end-to-end pilot suite (cr-c6hh.4).

Exercises every Phase 1 happy-path and negative-control contract across two disposable
git + bd 1.3.0 repositories with real behavioral command execution (red before fix, green
after fix), real Beads state readback, and zero writes to live repos or <cos-home>.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from cos.binding import (
    BindingQuarantineError,
    LeadBindingGuard,
    LeadLiveObservation,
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
from cos.export_delta import (
    ApprovedBookkeepingExpectation,
    verify_git_post_review_export_delta,
)
from cos.review_actor import claim_review_task, load_claim_record, record_review_verdict
from cos.worktree import (
    WorktreeAssetPolicy,
    WorktreePolicyError,
    safe_teardown_worktree,
    setup_worktree_assets,
    verify_worktree_preflight,
)
from tests.cos.probes.conftest import (
    export_beads_rows,
    init_beads_repo,
    make_sanitized_env,
    run,
    sha256_bytes,
    sha256_file,
    tree_content_fingerprint,
)

NOW = datetime(2026, 12, 18, 16, 30, tzinfo=UTC)


def _mk_enrollment(
    repo: Path,
    *,
    key: str,
    writer_switch: bool,
    routes: tuple[AllowedRoute, ...],
    thread_id: str,
    scout_providers: tuple[str, ...] = (),
) -> EnrollmentV1:
    return EnrollmentV1(
        logical_key=key,
        environment="local-t3",
        t3_project=f"proj-{key}",
        expected_root=str(repo),
        repo_identity=f"id-{key}",
        forge=ForgeIdentity(host="github.com", account="owner", node_id=f"R_{key.upper()}"),
        tracker=TrackerIdentity(store_id=f"store-{key}", authoritative_clone=str(repo)),
        binary_digest="sha256:bd130",
        policy_version="v1",
        allowed_routes=routes,
        writer_switch_enabled=writer_switch,
        scout_verified_providers=scout_providers,
        lead_binding=LeadBinding(
            thread_id=thread_id,
            provider="claudeAgent",
            model="claude-opus-5-5",
            profile_version="2.0.1",
            pinned=True,
        ),
        freshness_budget=FreshnessBudget(hub_max_age_seconds=900, forge_max_age_seconds=900),
    )


def _mk_brief(
    *,
    task_id: str,
    enrollment_ref: str,
    base_sha: str,
    role: RoleKind,
    inputs: tuple[InputRef, ...],
    grants: tuple[GrantSpec, ...] = (),
    bead_id: str | None = None,
    revision: int = 1,
    sender_id: str = "cos-main",
    fresh_context: bool = False,
    fresh_context_reason: FreshContextReason | None = None,
    scout_provider: str | None = None,
    control_version: str | None = None,
    role_precedence_header: str | None = None,
) -> BriefV1:
    return BriefV1(
        request_id=f"req-{task_id}-r{revision}",
        task_id=task_id,
        bead_id=bead_id,
        revision=revision,
        attempt_id=f"att-{task_id}",
        return_to=sender_id,
        sender_id=sender_id,
        role=role,
        purpose=f"Pilot step for {task_id}",
        attendance=AttendanceMode.attended,
        enrollment_ref=enrollment_ref,
        branch="main",
        base_sha=base_sha,
        inputs=inputs,
        policy_digest="sha256:pol-v1",
        profile_digest="sha256:prof-201",
        contract_digest="sha256:contract-v1",
        authorized_intent_or_ref=f"intent-{task_id}",
        intent_digest="sha256:intent",
        cos_spec="docs/specs/2026-12-18-cos-architecture.md",
        criteria=(CriterionSpec(id="c1", outcome="add(2,3)==5", proof_id="p1"),),
        grants=grants,
        roster_ref=".delegation/roster.toml",
        proofs=(
            ProofSpec(
                id="p1",
                cwd=".",
                argv_or_inspection=(
                    sys.executable,
                    "-B",
                    "-c",
                    "import calc; assert calc.add(2, 3) == 5; print('ok')",
                ),
                expected_signal="ok",
                negative_control="fails with AssertionError before fix",
            ),
        ),
        deadline=NOW + timedelta(hours=1),
        fresh_context=fresh_context,
        fresh_context_reason=fresh_context_reason,
        scout_provider=scout_provider,
        control_version=control_version,
        role_precedence_header=role_precedence_header,
    )


@pytest.mark.bd
def test_phase1_two_project_supervised_pilot_end_to_end(tmp_path: Path) -> None:
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    env = make_sanitized_env(fake_home, actor="lead:alpha")

    # Project Alpha: non-writer clone (0A-0E Go route: shared_scout on claudeAgent + pinned_lead)
    alpha = tmp_path / "proj-alpha"
    init_beads_repo(alpha, "alp", env)
    (alpha / "calc.py").write_text("def add(a: int, b: int) -> int:\n    return a - b\n", encoding="utf-8")
    run(["git", "add", "calc.py"], cwd=alpha, env=env)
    run(["git", "commit", "-q", "-m", "add buggy calc"], cwd=alpha, env=env)
    run(["bd", "export", "-o", ".beads/issues.jsonl"], cwd=alpha, env=env)
    run(["git", "add", ".beads/issues.jsonl"], cwd=alpha, env=env)
    run(["git", "commit", "-q", "-m", "track initial beads export"], cwd=alpha, env=env)
    alpha_head = run(["git", "rev-parse", "HEAD"], cwd=alpha, env=env).stdout.strip()

    # Behavioral red control: prove the exact proof command FAILS before the fix!
    red_proc = run(
        [sys.executable, "-B", "-c", "import calc; assert calc.add(2, 3) == 5; print('ok')"],
        cwd=alpha,
        env=env,
        check=False,
    )
    assert red_proc.returncode != 0

    # Project Beta: writer-switch clone (shared_scout DISABLED; opt_in_worktree tested via preflight)
    beta = tmp_path / "proj-beta"
    init_beads_repo(beta, "bet", env)
    (beta / ".gitignore").write_text(
        "*.gate.lock*\nscratchpad/\ndatasets/\n.cache-local/\n.cos-worktree-setup.json\nignored_out/\n",
        encoding="utf-8",
    )
    run(["git", "add", ".gitignore"], cwd=beta, env=env)
    run(["git", "commit", "-q", "-m", "beta gitignore"], cwd=beta, env=env)
    beta_head = run(["git", "rev-parse", "HEAD"], cwd=beta, env=env).stdout.strip()

    enr_alpha = _mk_enrollment(
        alpha,
        key="proj-alpha",
        writer_switch=False,
        routes=(AllowedRoute.local_read, AllowedRoute.shared_scout, AllowedRoute.pinned_lead),
        scout_providers=("claudeAgent",),
        thread_id="thread-lead-alpha",
    )
    enr_beta = _mk_enrollment(
        beta,
        key="proj-beta",
        writer_switch=True,
        routes=(AllowedRoute.local_read, AllowedRoute.pinned_lead, AllowedRoute.opt_in_worktree),
        thread_id="thread-lead-beta",
    )

    # 1. Startup-safe direct shared scout contract on Alpha (before/after digests, zero worktrees, zero mutations)
    before_fp = tree_content_fingerprint(alpha)
    calc_digest = sha256_file(alpha / "calc.py")
    scout_brief = _mk_brief(
        task_id="scout-alpha",
        enrollment_ref="proj-alpha",
        base_sha=alpha_head,
        role=RoleKind.scout,
        scout_provider="claudeAgent",
        inputs=(InputRef(path_or_ref="calc.py", kind="file", mode=InputMode.readonly, digest=calc_digest),),
    )
    validate_brief_against_enrollment(scout_brief, enr_alpha, verified_senders={"cos-main"}, now=NOW)
    assert tree_content_fingerprint(alpha) == before_fp

    # Writer-switch scout on Beta MUST be refused
    beta_scout = _mk_brief(
        task_id="scout-beta",
        enrollment_ref="proj-beta",
        base_sha=beta_head,
        role=RoleKind.scout,
        scout_provider="claudeAgent",
        inputs=(InputRef(path_or_ref="README.md", kind="file", mode=InputMode.readonly, digest="sha256:r"),),
    )
    with pytest.raises(ContractError, match="not enabled"):
        validate_brief_against_enrollment(beta_scout, enr_beta, verified_senders={"cos-main"}, now=NOW)

    # 2. Pinned Lead binding verification + persistent quarantine + live .beads/ revalidation
    guard = LeadBindingGuard(state_path=tmp_path / "quarantine.json")
    obs_alpha = LeadLiveObservation(
        thread_id="thread-lead-alpha",
        environment="local-t3",
        t3_project="proj-proj-alpha",
        checkout_root=str(alpha),
        beads_store_id="store-proj-alpha",
        profile_version="2.0.1",
        pinned=True,
        is_idle=True,
        current_assignment_id=None,
    )
    guard.verify_before_dispatch(
        enr_alpha, obs_alpha, compatible_profile_versions={"2.0.1"}, expected_assignment_id=None, now=NOW
    )

    bug_bead = json.loads(
        run(
            ["bd", "create", "--title", "Fix calc.add", "--type", "bug", "--acceptance", "add(2,3)==5", "--json"],
            cwd=alpha,
            env=env,
        ).stdout
    )
    bug_id = str(bug_bead["id"])

    # Unsatisfied cross-project producer hold blocks even when locally ready
    unsatisfied_hold = ProducerHoldRecord(
        producer_project="proj-beta",
        criterion="schema-v2",
        required_artifact_revision="v2",
        accepted_artifact_revision="v1",
        consumer_project="proj-alpha",
        consumer_bead_id=bug_id,
        verified_at=NOW,
    )
    with pytest.raises(PreDispatchRevalidationError, match="producer hold"):
        revalidate_live_target_beads(
            bug_id,
            consumer_project="proj-alpha",
            consumer_project_aliases=(),
            live_loader=lambda bid: load_live_bead_from_bd(alpha, bid, env=env),
            expected_actor="lead:alpha",
            producer_holds=(unsatisfied_hold,),
            now=NOW,
        )

    satisfied_hold = unsatisfied_hold.model_copy(update={"accepted_artifact_revision": "v2"})
    live_state = revalidate_live_target_beads(
        bug_id,
        consumer_project="proj-alpha",
        consumer_project_aliases=(),
        live_loader=lambda bid: load_live_bead_from_bd(alpha, bid, env=env),
        expected_actor="lead:alpha",
        producer_holds=(satisfied_hold,),
        now=NOW,
    )
    assert live_state.status == "open"

    # 3. Claim, implement fix, execute real behavioral proof (GREEN), two-step review & verified export delta
    run(["bd", "update", bug_id, "--claim", "--actor", "lead:alpha"], cwd=alpha, env=env)
    (alpha / "calc.py").write_text("def add(a: int, b: int) -> int:\n    return a + b\n", encoding="utf-8")
    green_proc = run(
        [sys.executable, "-B", "-c", "import calc; assert calc.add(2, 3) == 5; print('ok')"],
        cwd=alpha,
        env=env,
    )
    assert green_proc.returncode == 0 and green_proc.stdout.strip() == "ok"

    run(["git", "add", "calc.py"], cwd=alpha, env=env)
    run(["git", "commit", "-q", "-m", "fix(calc): add instead of subtract"], cwd=alpha, env=env)
    run(["bd", "update", bug_id, "--status", "review", "--actor", "lead:alpha"], cwd=alpha, env=env)
    rev_bead = json.loads(
        run(
            ["bd", "create", "--title", "Review calc.add", "--type", "task", "--parent", bug_id, "--json"],
            cwd=alpha,
            env=env,
        ).stdout
    )
    rev_id = str(rev_bead["id"])
    run(["bd", "export", "-o", ".beads/issues.jsonl"], cwd=alpha, env=env)
    run(["git", "add", ".beads/issues.jsonl"], cwd=alpha, env=env)
    run(["git", "commit", "-q", "-m", "snapshot pre-review beads export"], cwd=alpha, env=env)
    reviewed_ref = run(["git", "rev-parse", "HEAD"], cwd=alpha, env=env).stdout.strip()
    candidate_tree = run(["git", "rev-parse", "HEAD^{tree}"], cwd=alpha, env=env).stdout.strip()

    rev_brief = _mk_brief(
        task_id="rev-alpha-1",
        enrollment_ref="proj-alpha",
        base_sha=reviewed_ref,
        role=RoleKind.reviewer,
        bead_id=rev_id,
        sender_id="lead:alpha",
        inputs=(
            InputRef(path_or_ref="calc.py", kind="file", mode=InputMode.readonly, digest=sha256_file(alpha / "calc.py")),
        ),
        grants=(
            GrantSpec(
                source="lead:alpha",
                actor="reviewer:astra",
                operation=GrantOperation.review_claim,
                target=rev_id,
                scope="review",
                expiry=NOW + timedelta(minutes=30),
            ),
            GrantSpec(
                source="lead:alpha",
                actor="reviewer:astra",
                operation=GrantOperation.review_record,
                target=rev_id,
                scope="review",
                expiry=NOW + timedelta(minutes=30),
            ),
        ),
    )
    claim_path = tmp_path / "alpha-claim.json"
    claim_review_task(
        alpha,
        review_bead_id=rev_id,
        reviewed_bead_id=bug_id,
        brief=rev_brief,
        enrollment=enr_alpha,
        verified_senders={"lead:alpha"},
        author_actors={"lead:alpha"},
        author_families=("anthropic",),
        reviewer_actor="reviewer:astra",
        env=env,
        now=NOW,
        claim_record_path=claim_path,
    )
    claim = load_claim_record(claim_path)

    # Reviewer independently executes the proof command on the exact reviewed tree
    rev_proof_proc = run(
        list(rev_brief.proofs[0].argv_or_inspection),
        cwd=alpha,
        env=env,
    )
    assert rev_proof_proc.returncode == 0
    rev_receipt = ReceiptV1(
        task_id=rev_brief.task_id,
        revision=rev_brief.revision,
        attempt_id=rev_brief.attempt_id,
        brief_digest=compute_brief_digest(rev_brief),
        acked_correction_rev=0,
        actual_environment=enr_alpha.environment,
        actual_project=enr_alpha.t3_project,
        actual_root=enr_alpha.expected_root,
        actual_base_sha=reviewed_ref,
        actual_input_digest=compute_inputs_digest(rev_brief.inputs),
        actor="reviewer:astra",
        executed_model="gpt-6.3-astra",
        executed_model_family="openai",
        state=AttemptState.ready,
        produced_result_id=candidate_tree,
        integrated_result_id=candidate_tree,
        tree=candidate_tree,
        author_families=("anthropic",),
        checks=(
            CheckResult(
                id="p1",
                subject="calc.add(2,3)==5",
                exit=rev_proof_proc.returncode,
                observed_signal=rev_proof_proc.stdout.strip(),
                evidence_ref="pytest-pilot-stdout",
                digest=sha256_bytes(rev_proof_proc.stdout.encode("utf-8")),
            ),
        ),
        criteria_results={"c1": True},
        next_owner="lead:alpha",
    )

    # Shipping coordinator compatibility check: verify zero Beads mutation in live store + same-tree reuse
    pre_ship_rows = export_beads_rows(alpha, env)
    ship_verdict = record_review_verdict(
        alpha,
        claim_record=claim,
        brief=rev_brief,
        receipt=rev_receipt,
        enrollment=enr_alpha,
        verified_senders={"lead:alpha"},
        verdict_pass=True,
        verdict_summary="Fix verified",
        expected_candidate_tree=candidate_tree,
        shipping_coordinator_mode=True,
        env=env,
        now=NOW,
    )
    post_ship_rows = export_beads_rows(alpha, env)
    assert ship_verdict.delegated_to_shipping is True
    assert ship_verdict.candidate_tree == candidate_tree
    assert post_ship_rows == pre_ship_rows

    # Real restricted helper records verdict comment & closes review bead under reviewer:astra
    verdict = record_review_verdict(
        alpha,
        claim_record=claim,
        brief=rev_brief,
        receipt=rev_receipt,
        enrollment=enr_alpha,
        verified_senders={"lead:alpha"},
        verdict_pass=True,
        verdict_summary="Fix verified",
        expected_candidate_tree=candidate_tree,
        env=env,
        now=NOW,
    )
    run(["bd", "export", "-o", ".beads/issues.jsonl"], cwd=alpha, env=env)
    run(["git", "add", ".beads/issues.jsonl"], cwd=alpha, env=env)
    changed_beads = verify_git_post_review_export_delta(
        alpha,
        reviewed_ref=reviewed_ref,
        expectation=ApprovedBookkeepingExpectation.from_verdict_record(verdict),
        env=env,
    )
    assert sorted(changed_beads) == sorted([bug_id, rev_id])

    # 4. Warm continuation, denied unauthorized publication, and explicit FreshContextReason resets
    warm_brief = _mk_brief(
        task_id="lead-warm-2",
        enrollment_ref="proj-alpha",
        base_sha=reviewed_ref,
        role=RoleKind.project_lead,
        revision=2,
        inputs=(
            InputRef(path_or_ref="calc.py", kind="file", mode=InputMode.readonly, digest=sha256_file(alpha / "calc.py")),
        ),
        grants=(),
        fresh_context=False,
    )
    validate_brief_against_enrollment(warm_brief, enr_alpha, verified_senders={"cos-main"}, now=NOW)
    ledger = OperationLedger(tmp_path / "cos-ledger.jsonl")
    with pytest.raises(DurableEffectError, match="no unexpired grant"):
        ledger.begin_operation(
            "op-unauth-pr",
            brief=warm_brief,
            operation=GrantOperation.pr_create,
            target="proj-alpha",
            actor="lead:alpha",
            scope="pr:fix",
            now=NOW,
            verify_target_precondition=lambda: True,
        )

    for reason in (FreshContextReason.unrelated_new_topic, FreshContextReason.stale_or_confused_warm_context):
        reset_brief = _mk_brief(
            task_id=f"reset-{reason.value}",
            enrollment_ref="proj-alpha",
            base_sha=reviewed_ref,
            role=RoleKind.project_lead,
            inputs=(InputRef(path_or_ref="README.md", kind="file", mode=InputMode.readonly, digest="sha256:r"),),
            fresh_context=True,
            fresh_context_reason=reason,
        )
        validate_brief_against_enrollment(reset_brief, enr_alpha, verified_senders={"cos-main"}, now=NOW)

    # 5. Mid-flight owner correction + frozen rejection + post-ack cancellation & late-receipt rejection
    ctrl = CorrectionController(task_id="rev-alpha-1", active_brief=rev_brief)
    assert ctrl.apply_owner_correction(active_delegate_ids=("del-superseded",)) == 1
    with pytest.raises(ContractError, match="pending acknowledgement"):
        ctrl.accept_receipt(rev_receipt.model_copy(update={"acked_correction_rev": 1}))
    rev_brief_v2 = rev_brief.model_copy(update={"revision": 2})
    ctrl.acknowledge_correction(
        acked_rev=1,
        new_brief=rev_brief_v2,
        observed_brief_digest=compute_brief_digest(rev_brief_v2),
    )
    with pytest.raises(ContractError, match="cancelled delegate"):
        ctrl.accept_receipt(rev_receipt, delegate_id="del-superseded")
    with pytest.raises(ContractError, match="acked_correction_rev"):
        ctrl.accept_receipt(rev_receipt)

    # 6. Negative controls: 3rd repair stop, self-mod guard, stale binding
    repairs = RepairTracker(state_path=tmp_path / "repairs.json")
    repairs.record_unsuccessful_repair("att-x", reason="r1")
    repairs.record_unsuccessful_repair("att-x", reason="r2")
    with pytest.raises(RepairStopRequiredError):
        repairs.ensure_can_start_repair("att-x")

    self_brief = _mk_brief(
        task_id="self-mod-1",
        enrollment_ref="harness-workshop",
        base_sha=reviewed_ref,
        role=RoleKind.project_lead,
        inputs=(InputRef(path_or_ref="AGENTS.md", kind="file", mode=InputMode.readonly, digest="sha256:a"),),
        control_version="ctrl-approved-v1",
        role_precedence_header=format_worker_role_precedence_header(
            role="project_lead", task_id="self-mod-1", attempt_id="att-self-mod-1", revision=1
        ),
    )
    with pytest.raises(SelfModificationGuardError, match="controlled by or inside candidate write scope"):
        enforce_self_modification_guard(
            self_brief,
            approved_control_versions={"ctrl-approved-v1"},
            candidate_write_scopes=(alpha,),
            grant_store_path=alpha / "grants.json",
            evidence_store_path=tmp_path / "evidence.json",
        )
    with pytest.raises(BindingQuarantineError):
        guard.verify_before_dispatch(
            enr_alpha,
            obs_alpha.model_copy(update={"thread_id": "thread-WRONG"}),
            compatible_profile_versions={"2.0.1"},
            expected_assignment_id=None,
            now=NOW,
        )

    # 7. Opt-in worktree pre-flight sentinel + read-only corpus + safe teardown on Beta
    corpus_dir = beta / "datasets" / "corpus"
    corpus_dir.mkdir(parents=True)
    corpus_file = corpus_dir / "data.bin"
    corpus_file.write_bytes(b"pilot-corpus")
    corpus_file.chmod(0o444)
    corpus_dir.chmod(0o555)
    try:
        orig_corpus_sha = sha256_file(corpus_file)
        wt = tmp_path / "beta-wt"
        run(["git", "worktree", "add", "-q", "-b", "beta-isolated", str(wt)], cwd=beta, env=env)
        wt_policy = WorktreeAssetPolicy(
            immutable_shared_links={"datasets/corpus": "datasets/corpus"},
            mutable_per_worktree=(".cache-local",),
            ephemeral_ignored_prefixes=("scratchpad/",),
        )
        with pytest.raises(WorktreePolicyError, match="setup sentinel"):
            verify_worktree_preflight(beta, wt, wt_policy)
        setup_worktree_assets(beta, wt, wt_policy)
        verify_worktree_preflight(beta, wt, wt_policy)
        assert os.stat(wt / "datasets" / "corpus" / "data.bin").st_ino == os.stat(corpus_file).st_ino
        safe_teardown_worktree(
            beta, wt, wt_policy, active_users_probe=lambda: (), base_ref="main", env=env
        )
        assert not wt.exists() and sha256_file(corpus_file) == orig_corpus_sha
    finally:
        corpus_dir.chmod(0o755)
        corpus_file.chmod(0o644)

    # 8. Crash/restart recovery using real git commit readback on Alpha
    grant_commit = GrantSpec(
        source="owner",
        actor="lead:alpha",
        operation=GrantOperation.local_commit,
        target="proj-alpha",
        scope="commit:export",
        expiry=NOW + timedelta(minutes=30),
    )
    commit_brief = _mk_brief(
        task_id="commit-export-1",
        enrollment_ref="proj-alpha",
        base_sha=reviewed_ref,
        role=RoleKind.project_lead,
        inputs=(
            InputRef(path_or_ref="calc.py", kind="file", mode=InputMode.readonly, digest=sha256_file(alpha / "calc.py")),
        ),
        grants=(grant_commit,),
    )
    ledger.begin_operation(
        "op-commit-export",
        brief=commit_brief,
        operation=GrantOperation.local_commit,
        target="proj-alpha",
        actor="lead:alpha",
        scope="commit:export",
        now=NOW,
        verify_target_precondition=lambda: True,
    )
    # Execute real commit with operation trailer, then inspect parent SHA + tree SHA + operation trailer
    expected_staged_tree = run(["git", "write-tree"], cwd=alpha, env=env).stdout.strip()
    run(
        [
            "git",
            "commit",
            "-q",
            "-m",
            "chore(beads): export approved review verdict\n\nCOS-Operation-Id: op-commit-export",
        ],
        cwd=alpha,
        env=env,
    )
    restarted = OperationLedger(tmp_path / "cos-ledger.jsonl")

    def inspect_real_git_commit() -> EffectOutcome:
        try:
            head_proc = run(["git", "rev-parse", "HEAD"], cwd=alpha, env=env, check=False)
            if head_proc.returncode != 0:
                return EffectOutcome.uncertain
            head_sha = head_proc.stdout.strip()
            if head_sha == reviewed_ref:
                return EffectOutcome.absent
            parent_proc = run(["git", "rev-parse", f"{head_sha}^"], cwd=alpha, env=env, check=False)
            tree_proc = run(["git", "rev-parse", f"{head_sha}^{{tree}}"], cwd=alpha, env=env, check=False)
            msg_proc = run(["git", "log", "-1", "--format=%B", head_sha], cwd=alpha, env=env, check=False)
            if parent_proc.returncode != 0 or tree_proc.returncode != 0 or msg_proc.returncode != 0:
                return EffectOutcome.uncertain
            tr_proc = run(
                ["git", "interpret-trailers", "--parse"],
                cwd=alpha,
                env=env,
                stdin=msg_proc.stdout,
                check=False,
            )
            if tr_proc.returncode != 0:
                return EffectOutcome.uncertain
        except (OSError, UnicodeDecodeError):
            return EffectOutcome.uncertain
        op_trailers = [
            val.strip()
            for ln in tr_proc.stdout.splitlines()
            for key, sep, val in (ln.partition(":"),)
            if sep and key.strip().casefold() == "cos-operation-id"
        ]
        if (
            parent_proc.stdout.strip() == reviewed_ref
            and tree_proc.stdout.strip() == expected_staged_tree
            and op_trailers == ["op-commit-export"]
        ):
            return EffectOutcome.confirmed
        return EffectOutcome.uncertain

    adopted, retry_ok = restarted.reconcile_uncertain(
        "op-commit-export",
        inspect_target=inspect_real_git_commit,
        has_current_authorization=lambda _: True,
        now=NOW + timedelta(seconds=10),
    )
    assert adopted.outcome == EffectOutcome.confirmed and not retry_ok
    with pytest.raises(DurableEffectError, match="already confirmed"):
        restarted.begin_operation(
            "op-commit-export",
            brief=commit_brief,
            operation=GrantOperation.local_commit,
            target="proj-alpha",
            actor="lead:alpha",
            scope="commit:export",
            now=NOW + timedelta(seconds=15),
            verify_target_precondition=lambda: True,
        )

    final_rows = export_beads_rows(alpha, env)
    assert final_rows[rev_id]["status"] == "closed"
    assert final_rows[rev_id]["assignee"] == "reviewer:astra"
    validate_receipt_against_brief(rev_receipt, rev_brief, enr_alpha, require_cross_family_review=True)

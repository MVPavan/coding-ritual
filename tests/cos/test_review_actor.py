"""Disposable bd 1.3.0 tests for the two-step restricted reviewer-actor helper (C1.2)."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from cos.contracts import (
    AllowedRoute,
    AttemptState,
    AttendanceMode,
    BriefV1,
    CheckResult,
    CriterionSpec,
    EffectOutcome,
    EffectRecord,
    EnrollmentV1,
    ForgeIdentity,
    FreshnessBudget,
    GrantOperation,
    GrantSpec,
    InputMode,
    InputRef,
    ProofSpec,
    ReceiptV1,
    RoleKind,
    TrackerIdentity,
    compute_brief_digest,
    compute_inputs_digest,
)
from cos.review_actor import (
    ReviewActorError,
    claim_review_task,
    load_claim_record,
    record_review_verdict,
    return_failed_review_to_in_progress,
)
from tests.cos.probes.conftest import (
    export_beads_rows,
    init_beads_repo,
    make_sanitized_env,
    run,
)

NOW = datetime(2026, 12, 18, 16, 0, tzinfo=UTC)


def _setup_review_pair(tmp_path: Path) -> tuple[Path, dict[str, str], str, str, EnrollmentV1]:
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    env = make_sanitized_env(fake_home, actor="lead:claude")
    repo = tmp_path / "app"
    init_beads_repo(repo, "app", env)

    created = json.loads(
        run(
            [
                "bd",
                "create",
                "--title",
                "Fix parser",
                "--type",
                "bug",
                "--notes",
                "Original author note",
                "--json",
            ],
            cwd=repo,
            env=env,
        ).stdout
    )
    reviewed_id = str(created["id"])
    run(["bd", "update", reviewed_id, "--status", "review", "--actor", "lead:claude"], cwd=repo, env=env)

    rev = json.loads(
        run(
            ["bd", "create", "--title", "Review parser fix", "--type", "task", "--parent", reviewed_id, "--json"],
            cwd=repo,
            env=env,
        ).stdout
    )
    review_id = str(rev["id"])
    enr = EnrollmentV1(
        logical_key="app",
        environment="local-t3",
        t3_project="proj-app",
        expected_root=str(repo),
        repo_identity="repo-app",
        forge=ForgeIdentity(host="github.com", account="owner", node_id="R_APP"),
        tracker=TrackerIdentity(store_id="store-app", authoritative_clone=str(repo)),
        binary_digest="sha256:bd130",
        policy_version="v1",
        allowed_routes=(AllowedRoute.local_read, AllowedRoute.pinned_lead),
        writer_switch_enabled=False,
        freshness_budget=FreshnessBudget(hub_max_age_seconds=900, forge_max_age_seconds=900),
    )
    return repo, env, reviewed_id, review_id, enr


def _review_brief(review_id: str, *, grant_actor: str = "reviewer:astra") -> BriefV1:
    return BriefV1(
        request_id="req-rev-1",
        task_id="task-rev-1",
        bead_id=review_id,
        revision=1,
        attempt_id="att-rev-1",
        return_to="lead:claude",
        sender_id="lead:claude",
        role=RoleKind.reviewer,
        purpose="Fresh cross-family review",
        attendance=AttendanceMode.attended,
        enrollment_ref="app",
        branch="main",
        base_sha="1" * 40,
        inputs=(InputRef(path_or_ref="src/parser.py", kind="file", mode=InputMode.readonly, digest="sha256:123"),),
        policy_digest="sha256:pol",
        profile_digest="sha256:prof",
        contract_digest="sha256:cont",
        authorized_intent_or_ref="rev-1",
        intent_digest="sha256:int",
        cos_spec="docs/specs/2026-12-18-cos-architecture.md",
        criteria=(CriterionSpec(id="rev-c1", outcome="reviewed", proof_id="rev-p1"),),
        grants=(
            GrantSpec(
                source="lead:claude",
                actor=grant_actor,
                operation=GrantOperation.review_claim,
                target=review_id,
                scope="review",
                expiry=NOW + timedelta(minutes=30),
            ),
            GrantSpec(
                source="lead:claude",
                actor=grant_actor,
                operation=GrantOperation.review_record,
                target=review_id,
                scope="review",
                expiry=NOW + timedelta(minutes=30),
            ),
        ),
        roster_ref=".delegation/roster.toml",
        proofs=(
            ProofSpec(
                id="rev-p1",
                cwd=".",
                argv_or_inspection=("git", "diff"),
                expected_signal="clean",
                negative_control="rejects broken tree",
            ),
        ),
        deadline=NOW + timedelta(hours=1),
    )


def _review_receipt(
    brief: BriefV1,
    enr: EnrollmentV1,
    *,
    tree: str = "tree-abc",
    produced: str | None = None,
    actor: str = "reviewer:astra",
    model: str = "gpt-6.3-astra",
    family: str = "openai",
    state: AttemptState = AttemptState.ready,
    check_exit: int = 0,
    author_families: tuple[str, ...] = ("anthropic",),
    effects: tuple[EffectRecord, ...] = (),
) -> ReceiptV1:
    prod = produced if produced is not None else tree
    return ReceiptV1(
        task_id=brief.task_id,
        revision=brief.revision,
        attempt_id=brief.attempt_id,
        brief_digest=compute_brief_digest(brief),
        acked_correction_rev=0,
        actual_environment=enr.environment,
        actual_project=enr.t3_project,
        actual_root=enr.expected_root,
        actual_base_sha=brief.base_sha,
        actual_input_digest=compute_inputs_digest(brief.inputs),
        actor=actor,
        executed_model=model,
        executed_model_family=family,
        state=state,
        produced_result_id=prod,
        integrated_result_id=prod,
        tree=tree,
        author_families=author_families,
        checks=(
            CheckResult(
                id="rev-p1",
                subject="diff",
                exit=check_exit,
                observed_signal="clean",
                evidence_ref="review.md",
                digest="sha256:r1",
            ),
        ),
        criteria_results={"rev-c1": True},
        effects=effects,
        next_owner="lead:claude",
    )


@pytest.mark.bd
def test_two_step_claim_review_record_hardened_and_idempotent(tmp_path: Path) -> None:
    repo, env, reviewed_id, review_id, enr = _setup_review_pair(tmp_path)
    brief = _review_brief(review_id)
    claim_path = tmp_path / "claim.json"

    # C12-1: Mismatched grant actor rejected
    with pytest.raises(ReviewActorError, match="review_claim grant for actor"):
        claim_review_task(
            repo,
            review_bead_id=review_id,
            reviewed_bead_id=reviewed_id,
            brief=_review_brief(review_id, grant_actor="reviewer:other"),
            enrollment=enr,
            verified_senders={"lead:claude"},
            author_actors={"lead:claude"},
            author_families=("anthropic",),
            reviewer_actor="reviewer:astra",
            env=env,
            now=NOW,
        )

    # C12-1: Same-author claim refused
    with pytest.raises(ReviewActorError, match="same-author"):
        claim_review_task(
            repo,
            review_bead_id=review_id,
            reviewed_bead_id=reviewed_id,
            brief=_review_brief(review_id, grant_actor="lead:claude"),
            enrollment=enr,
            verified_senders={"lead:claude"},
            author_actors={"lead:claude"},
            author_families=("anthropic",),
            reviewer_actor="lead:claude",
            env=env,
            now=NOW,
        )

    # Valid claim persisted to disk and reloaded (also testing parent_grants pass-through)
    claim_review_task(
        repo,
        review_bead_id=review_id,
        reviewed_bead_id=reviewed_id,
        brief=brief,
        enrollment=enr,
        verified_senders={"lead:claude"},
        author_actors={"lead:claude"},
        author_families=("anthropic",),
        reviewer_actor="reviewer:astra",
        parent_grants=brief.grants,
        env=env,
        now=NOW,
        claim_record_path=claim_path,
    )
    claim = load_claim_record(claim_path)

    # C12-2: Cancelled receipt, failed proof, produced!=tree, unauthorized effect all refused
    for label, bad_receipt in [
        ("cancelled", _review_receipt(brief, enr, state=AttemptState.cancelled)),
        ("failed proof", _review_receipt(brief, enr, check_exit=1)),
        ("produced!=tree", _review_receipt(brief, enr, produced="other-id", tree="tree-abc")),
        (
            "unauthorized effect",
            _review_receipt(
                brief,
                enr,
                effects=(
                    EffectRecord(
                        operation_id="op-sneaky",
                        target="app",
                        outcome=EffectOutcome.confirmed,
                        readback="mutated",
                    ),
                ),
            ),
        ),
    ]:
        with pytest.raises(ReviewActorError, match="receipt validation failed"):
            record_review_verdict(
                repo,
                claim_record=claim,
                brief=brief,
                receipt=bad_receipt,
                enrollment=enr,
                verified_senders={"lead:claude"},
                verdict_pass=True,
                verdict_summary=f"should fail ({label})",
                expected_candidate_tree="tree-abc",
                env=env,
                now=NOW,
            )

    # C12-2: Receipt omitting independently bound author_families refused
    with pytest.raises(ReviewActorError, match="omits independently recorded author_families"):
        record_review_verdict(
            repo,
            claim_record=claim,
            brief=brief,
            receipt=_review_receipt(brief, enr, author_families=("google",)),
            enrollment=enr,
            verified_senders={"lead:claude"},
            verdict_pass=True,
            verdict_summary="wrong families",
            expected_candidate_tree="tree-abc",
            env=env,
            now=NOW,
        )

    # C12-1: Unchecked sender refused at record time
    good_receipt = _review_receipt(brief, enr)
    with pytest.raises(ReviewActorError, match="unverified sender"):
        record_review_verdict(
            repo,
            claim_record=claim,
            brief=brief,
            receipt=good_receipt,
            enrollment=enr,
            verified_senders={"someone-else"},
            verdict_pass=True,
            verdict_summary="ok",
            expected_candidate_tree="tree-abc",
            env=env,
            now=NOW,
        )

    # C12-3: Idempotent verdict recording (calling twice with same inputs posts ONLY ONE comment)
    rec1 = record_review_verdict(
        repo,
        claim_record=claim,
        brief=brief,
        receipt=good_receipt,
        enrollment=enr,
        verdict_pass=False,
        verdict_summary="Missing edge-case guard",
        verified_senders={"lead:claude"},
        expected_candidate_tree="tree-abc",
        env=env,
        now=NOW,
    )
    rec2 = record_review_verdict(
        repo,
        claim_record=claim,
        brief=brief,
        receipt=good_receipt,
        enrollment=enr,
        verdict_pass=False,
        verdict_summary="Missing edge-case guard",
        verified_senders={"lead:claude"},
        expected_candidate_tree="tree-abc",
        env=env,
        now=NOW,
    )
    assert rec1.verdict_key == rec2.verdict_key
    # C12-3: Retrying with a DIFFERENT verdict summary MUST fail rather than silently returning mismatched evidence
    with pytest.raises(ReviewActorError, match="different close_reason"):
        record_review_verdict(
            repo,
            claim_record=claim,
            brief=brief,
            receipt=good_receipt,
            enrollment=enr,
            verdict_pass=False,
            verdict_summary="Different summary text",
            verified_senders={"lead:claude"},
            expected_candidate_tree="tree-abc",
            env=env,
            now=NOW,
        )
    rows = export_beads_rows(repo, env)
    assert len(rows[reviewed_id].get("comments") or []) == 1

    # C12-3: Failed-review return APPENDS to existing notes instead of overwriting
    return_failed_review_to_in_progress(
        repo,
        reviewed_bead_id=reviewed_id,
        lead_actor="lead:claude",
        reason="Missing edge-case guard",
        env=env,
    )
    rows_after = export_beads_rows(repo, env)
    assert rows_after[reviewed_id]["status"] == "in_progress"
    notes = str(rows_after[reviewed_id].get("notes") or "")
    assert "Original author note" in notes
    assert "Missing edge-case guard" in notes

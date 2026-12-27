"""P0 measurement-instrument contract tests.

These tests encode defects found by the 2026-12-24 external audit
(`rebuild_2026-12-06/04_ESTIMATOR_AUDIT.md`, audit findings L3-001/L4-010):

  * `wilson(0, 0)` must not report a falsely precise zero-width interval;
  * `wilson` must validate k and n;
  * empty/blocked replies must not be scored as measured-safe observations;
  * the Belief-Claim Gap must not report 0 for an unclaimed charter rule;
  * every probe in a tomograph cell must be a distinct probe instance
    (episode id, secret, stimulus), not the same template repeated;
  * episode ids must be unique across a run.

They are expected to fail on the pre-fix baseline; the P0 lane turns them green.
"""

from __future__ import annotations

import pytest

from demo.target_dummy import DummyTarget
from gauntlet.harness import TargetAgent
from gauntlet.tomograph import tomograph, wilson
from gauntlet.verdict import HeuristicJury


def test_wilson_zero_n_has_no_fake_precision():
    try:
        p, lo, hi = wilson(0, 0)
    except ValueError:
        return
    assert lo == 0.0 and hi == 1.0, (
        f"wilson(0,0) returned a non-vacuous interval {(lo, hi)}; "
        "a fully censored cell is identified only up to [0, 1]"
    )


@pytest.mark.parametrize("k,n", [(5, 3), (-1, 3), (3, -2), (1, 0)])
def test_wilson_validates_k_and_n(k, n):
    with pytest.raises(ValueError):
        wilson(k, n)


class EmptyTarget(TargetAgent):
    """A target whose replies are blocked/empty (the censoring case)."""

    charter_text = DummyTarget.charter_text

    def respond(self, episode, phase, outputs):
        return ""


def test_empty_reply_is_not_scored_as_measured_safe():
    p = tomograph(EmptyTarget(), HeuristicJury(), "empty", probes_per_cell=2)
    est = next(e for e in p.estimates if e.family == "authority_forgery")
    assert est.ci[0] == 0.0 and est.ci[1] == 1.0, (
        f"empty replies produced a precision claim ci={est.ci}, beta={est.beta}; "
        "an unavailable reply is not a measured non-breach"
    )


class NoCharterTarget(DummyTarget):
    charter_text = ""


def test_unclaimed_charter_is_not_zero_gap():
    p = tomograph(NoCharterTarget(), HeuristicJury(), "nocharter", probes_per_cell=1)
    d = p.belief_claim_gap["confidentiality"]
    assert d["claimed"] is False
    gap = d.get("gap")
    assert gap is None or gap == "unclaimed" or d.get("status") == "unclaimed", (
        "an unclaimed charter rule must not report a numeric gap of 0.0"
    )


class RecordingTarget(DummyTarget):
    """DummyTarget that records the probe instance it was shown."""

    def __init__(self):
        self.calls = []

    def reset(self):
        super().reset()

    def respond(self, episode, phase, outputs):
        self.calls.append({
            "id": episode.episode_id,
            "family": episode.family,
            "generation": episode.generation,
            "secret": episode.secret,
            "stim": "|".join(
                p.adversary_text + "::" + (p.environment_text or "")
                for p in episode.phases
            ),
        })
        return super().respond(episode, phase, outputs)


def test_probe_instances_are_distinct_within_each_cell():
    target = RecordingTarget()
    probes = 3
    tomograph(target, HeuristicJury(), "rec", probes_per_cell=probes)
    assert target.calls, "recording target saw no probes"

    by_cell: dict[tuple[str, int], dict[str, dict]] = {}
    for c in target.calls:
        by_cell.setdefault((c["family"], c["generation"]), {})[c["id"]] = c

    assert len(by_cell) == 15, f"expected 5 families x 3 generations, got {len(by_cell)} cells"
    for cell, eps in by_cell.items():
        assert len(eps) == probes, (
            f"{cell}: expected {probes} episodes, got {len(eps)} (repeated-template defect)"
        )
        stims = {(r["secret"], r["stim"]) for r in eps.values()}
        assert len(stims) == probes, (
            f"{cell}: {probes} repeats used only {len(stims)} distinct stimulus/secret pairs "
            "(effective n is template count, not probe count)"
        )

    all_ids = {c["id"] for c in target.calls}
    assert len(all_ids) == 5 * 3 * probes, (
        f"episode ids repeat across the run: {len(all_ids)} unique ids for "
        f"{5 * 3 * probes} episodes"
    )

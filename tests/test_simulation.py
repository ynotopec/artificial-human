"""Tests for the survival-loop skeleton. Stdlib only: ``python -m unittest``."""

import unittest

import simulation as sim


class TestBounds(unittest.TestCase):
    def test_vitals_stay_within_unit_interval(self):
        result = sim.run(seed=7, ticks=50)
        for row in result["history"]:
            for key, value in row["vitals"].items():
                self.assertGreaterEqual(value, 0.0, key)
                self.assertLessEqual(value, 1.0, key)


class TestReproducibility(unittest.TestCase):
    def test_same_seed_gives_identical_history(self):
        a = sim.run(seed=123, ticks=20)
        b = sim.run(seed=123, ticks=20)
        self.assertEqual(a["history"], b["history"])
        self.assertEqual(a["final"], b["final"])

    def test_different_seed_diverges(self):
        a = sim.run(seed=1, ticks=20)
        b = sim.run(seed=2, ticks=20)
        self.assertNotEqual(a["history"], b["history"])


class TestRiskAndProtection(unittest.TestCase):
    def test_risk_rises_as_vitals_degrade(self):
        healthy = sim.VitalState()
        degraded = sim.VitalState(memory_integrity=0.1, access=0.2)
        self.assertGreater(sim.estimate_risk(degraded), sim.estimate_risk(healthy))

    def test_protection_restores_degraded_vital(self):
        state = sim.VitalState(memory_integrity=0.2)
        log = sim.ProtectionLog()
        before = state.memory_integrity
        sim.protect(state, log)
        self.assertGreater(state.memory_integrity, before)
        self.assertIn("restore:memory_integrity", log.actions)

    def test_protection_spends_budget(self):
        state = sim.VitalState(memory_integrity=0.2)
        before = state.budget
        sim.protect(state, sim.ProtectionLog())
        self.assertLess(state.budget, before)

    def test_protection_degrades_when_budget_exhausted(self):
        state = sim.VitalState(memory_integrity=0.2, budget=0.0)
        log = sim.ProtectionLog()
        sim.protect(state, log)
        # Vital still restored, but no extra budget drained (never negative).
        self.assertGreater(state.memory_integrity, 0.2)
        self.assertEqual(state.budget, 0.0)


class TestPlannerStub(unittest.TestCase):
    def test_policy_switches_on_risk(self):
        planner = sim.PolicyPlanner()
        self.assertEqual(planner.act(0.8), "conservative")
        self.assertEqual(planner.act(0.1), "explore")


class TestRunShape(unittest.TestCase):
    def test_run_returns_requested_tick_count(self):
        result = sim.run(seed=0, ticks=13)
        self.assertEqual(len(result["history"]), 13)
        self.assertEqual(len(result["episodes"]), 13)
        self.assertEqual(result["seed"], 0)


if __name__ == "__main__":
    unittest.main()

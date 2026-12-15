"""Counterexamples for the evidence and scope checks."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

from gate import (CASES, CONTRACT, DEFERRED, PORT, demand_complete, fingerprint,
                  match_identity, scope_inputs, tally, validate_scope)
from reference import recording, references


class Evidence(unittest.TestCase):
    def test_scope(self):
        inputs = scope_inputs()
        verified = validate_scope(*inputs)
        self.assertEqual((len(verified), len(CASES.keys() - PORT - DEFERRED)), (17, 13))
        for field, key, value in (("依赖", "product.F07", "tech.I2 tech.I4 tech.E1"),
                                  ("判定范围", "product.F07", "真实引擎"),
                                  ("主责", "tech.I3", ""), ("通过判据", "tech.S2", "")):
            changes = deepcopy(inputs)
            next(x for x in changes[0] if x["需求"] == key)[field] = value
            with self.assertRaises(ValueError):
                validate_scope(*changes)
        for i, field, value in ((0, "需求", "tech.E2"), (1, "需求", "tech.S5"),
                                (2, "产品ID", "product.F01"), (3, "ID", "product.F07")):
            changes = deepcopy(inputs)
            changes[i].remove(next(x for x in changes[i] if x[field] == value))
            with self.assertRaises(ValueError):
                validate_scope(*changes)

    def test_evidence(self):
        # A shortened, duplicated or skipped stream must never look complete,
        # even if a caller blindly trusts a success exit or final pass.
        events = [{"Action": action, "Test": case}
                  for case in ("test_input", "test_access") for action in ("run", "pass")]
        required = {"test_input", "test_access"}

        def verify(log, names=required):
            demand_complete({"cli": tally(log, names)})

        verify(events)
        for bad in (events[:-1], events[2:], events + events[:2], events[1:],
                    events[:1] + [dict(events[1], Action="skip")] + events[1:],
                    [*events, dict(events[-1], Action="fail")]):
            with self.assertRaises(ValueError):
                verify(bad)
        with self.assertRaises(ValueError):
            verify(events, required - {"test_access"})
        with self.assertRaises(ValueError):
            verify([], set())
        pkg = "internal/replayport"
        stream = [{"Action": "start", "Package": pkg}]
        for key in sorted(CONTRACT):
            stream.extend({"Action": action, "Package": pkg, "Test": key.split(".")[1]}
                          for action in ("run", "pass"))
        stream.append({"Action": "pass", "Package": pkg})
        demand_complete({"port": tally(stream, CONTRACT, go=True)})
        for bad in (stream[:-1], stream[:1] + stream[3:], stream + stream[-1:],
                    stream[:1] + stream[-1:] + stream[1:-1],
                    stream[:1] + stream, stream[1:] + stream[:1],
                    stream[:-1] + [{"Action": "fail", "Package": pkg}]):
            with self.assertRaises(ValueError):
                demand_complete({"port": tally(bad, CONTRACT, go=True)})
        with self.assertRaises(ValueError):
            demand_complete({})

    def test_recompute(self):
        directory = Path(sys.argv[1])
        before = json.loads((directory / "freeze.json").read_bytes())
        # No presumed agreement from parser output or precomputed test totals.
        oracle = references(before["seed"])
        self.assertEqual(fingerprint(oracle), before["oracle"])
        self.assertEqual(json.loads((directory / "reference.json").read_bytes()), oracle)
        for key in ("base", "source", "samples", "oracle", "permission", "cases",
                    "go", "duckdb", "version", "matrix"):
            changed = dict(before)
            changed[key] = None
            with self.assertRaises(ValueError):
                match_identity(before, changed)
        # Keep framing untouched, change one packet clock in a private copy.
        import os
        damaged = bytearray(Path(os.environ["AOE2_NEW_RECORDING"]).read_bytes())
        packet = oracle["packets"][len(oracle["packets"]) // 2]
        damaged[packet["offset"] + packet["length"] - 4] ^= 1
        with self.assertRaisesRegex(ValueError, "action clock"):
            recording(damaged)


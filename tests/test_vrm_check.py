"""Offline unit tests."""
from pathlib import Path
import sys
import unittest
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from contextlib import redirect_stdout
from io import StringIO
import json
import struct

import vrm_check


def glb(document, magic=b"glTF", version=2, tail=b""):
    payload = json.dumps(document).encode()
    payload += b" " * (-len(payload) % 4)
    return struct.pack("<4sIII4s", magic, version, 20 + len(payload) + len(tail),
                       len(payload), b"JSON") + payload + tail


class VRMTests(unittest.TestCase):
    def inspect(self, payload, *flags):
        with tempfile.TemporaryDirectory() as tree:
            path = Path(tree) / "avatar.vrm"
            path.write_bytes(payload)
            output = StringIO()
            with redirect_stdout(output):
                status = vrm_check.main([str(path), "--json", *flags])
        return status, json.loads(output.getvalue())

    def test_glb_counts_and_binary_chunk(self):
        data = {"asset": {"version": "2.0"}, "materials": [{}], "images": [{}], "nodes": [{}],
                "meshes": [{"primitives": [{"targets": [{}, {}]}, {"targets": [{}, {}]}]}]}
        payload = glb(data, tail=struct.pack("<I4s", 4, b"BIN\0") + b"\0" * 4)
        status, report = self.inspect(payload, "--strict")
        self.assertEqual(status, 0)
        self.assertTrue(report["header_valid"])
        self.assertEqual(report["byte_size"], len(payload))
        self.assertEqual(report["vrm_version"], "GLB")
        self.assertEqual([report[k] for k in ("meshes", "materials", "images", "nodes")], [1] * 4)
        self.assertEqual(report["morph_target_count"], 2)

    def test_vrm1_complete_and_expressions(self):
        required = ("hips", "spine", "head", "leftUpperArm", "leftLowerArm", "leftHand",
                    "rightUpperArm", "rightLowerArm", "rightHand", "leftUpperLeg",
                    "leftLowerLeg", "leftFoot", "rightUpperLeg", "rightLowerLeg", "rightFoot")
        data = {"asset": {"version": "2.0"}, "nodes": [{} for _ in required], "extensions": {
            "VRMC_vrm": {"humanoid": {"humanBones": {k: {"node": i} for i, k in enumerate(required)}},
                         "meta": {"authors": ["Fixture"], "licenseUrl": "https://example.invalid"},
                         "expressions": {"preset": {"happy": {}}, "custom": {"smile": {}}}}
        }}
        status, report = self.inspect(glb(data), "--strict")
        self.assertEqual(status, 0)
        self.assertEqual(report["vrm_version"], "1.0")
        self.assertEqual(report["expression_count"], 2)
        self.assertEqual(set(report["required_bones_present"]), set(required))
        self.assertTrue(report["author_present"])
        self.assertTrue(report["license_present"])

    def test_vrm0_checks_extra_bones_and_missing_meta(self):
        data = {"asset": {"version": "2.0"}, "nodes": [{}], "extensions": {"VRM": {
            "humanoid": {"humanBones": [{"bone": "hips", "node": 0}, {"bone": "head", "node": 1}]},
            "blendShapeMaster": {"blendShapeGroups": [{}]},
        }}}
        payload = glb(data)
        self.assertEqual(self.inspect(payload)[0], 0)
        status, report = self.inspect(payload, "--strict")
        self.assertEqual(status, 1)
        self.assertEqual(report["vrm_version"], "0.0")
        self.assertEqual(report["expression_count"], 1)
        self.assertEqual(report["required_bones_present"], ["hips"])
        self.assertTrue({"head", "chest", "neck"}.issubset(report["required_bones_missing"]))
        self.assertFalse(report["meta_present"])

    def test_invalid_magic_version_and_truncated_chunk(self):
        doc = {"asset": {"version": "2.0"}}
        for payload in (b"", glb(doc, magic=b"FAIL"), glb(doc, version=1),
                        glb(doc)[:-1], glb(doc, tail=struct.pack("<I4s", 8, b"BIN\0"))):
            with self.subTest(payload=payload[:12]):
                status, report = self.inspect(payload, "--strict")
                self.assertEqual(status, 1)
                self.assertTrue(report["errors"])

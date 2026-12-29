#!/usr/bin/env python3
"""Офлайн-тесты новых гейтов Antigravity CLI 1.6.5.

Синтетические фрагменты машинного кода (arm64 и x64), без скачивания
релизов. Проверяют:
  1. каждый из 4 гейтов 1.6.5 матчится и патчится в обеих архитектурах;
  2. status == "patched" только когда пропатчены ВСЕ совпавшие субгейты;
  3. повторное применение патча идемпотентно (patched-сигнатуры матчатся);
  4. строгость сигнатур: старые прологи и дубли не дают ложных совпадений;
  5. обратная совместимость: старый 1.2.7-набор (w2/w4) не требует новых
     гейтов и детектится как patched после их патча.

Только стандартная библиотека Python.
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "source"))

from patcher.agy import patcher as agy  # noqa: E402
from patcher.utils.atomic import apply_patches_to_data  # noqa: E402


def h(s):
    return bytes.fromhex(s)


SEP = b"\xcc" * 64

# --- arm64 1.6.5: по одному характерному фрагменту на гейт ---
ARM_G1 = h(
    "e0 0c 00 b4 0a 20 40 39 aa 0c 00 37 0a ac 44 a9"
    "6c 1e 06 d0 8c 21 1c 91"
)
ARM_G2 = h(
    "41 18 00 b5 a0 0b 00 b4 02 20 40 39 62 0b 00 37"
    "91 81 fe 97 e0 4f 00 f9 e1 2f 00 f9"
)
ARM_G3 = h(
    "90 0b 40 f9 f1 03 03 d1 3f 02 10 eb a9 23 00 54"
    "f4 03 05 d1 9d fa 3f a9 9f 02 00 91 fd 23 00 d1"
    "e4 97 16 a9 e1 0b 15 a9"
    "a6 00 00 b0 c6 40 2e 91"
)
ARM_G4 = h(
    "90 0b 40 f9 f1 43 02 d1 3f 02 10 eb 29 32 00 54"
    "f4 43 04 d1 9d fa 3f a9 9f 02 00 91 fd 23 00 d1"
    "60 00 00 b4 03 10 41 a9"
    "03 00 00 14 e4 03 1f aa"
)

ARM_165_BLOB = SEP + ARM_G1 + SEP + ARM_G2 + SEP + ARM_G3 + SEP + ARM_G4 + SEP
ARM_165_GATES = {
    "eligibility screen off (arm64, w2)",
    "eligibility screen off (arm64, w10)",
    "consumer plan eligibility off (arm64)",
    "free tier eligibility off (arm64)",
}

# --- x64 1.6.5: по одному фрагменту на гейт ---
X64_G1 = h(
    "48 85 c0 0f 84 bb 01 00 00 80 78 08 00 0f 1f 40 00"
    "0f 85 ad 01 00 00 48 8b 48 50"
)
X64_G2 = h(
    "48 85 c9 0f 84 d0 01 00 00 80 79 08 00 0f 85 c6 01 00 00"
    "48 89 c8 e8 9a e4 f8 ff 48 8b 0c 24"
)
X64_G3 = h(
    "4c 8d a4 24 38 ff ff ff 4d 3b 66 10 0f 86 c6 06 00 00"
    "55 48 89 e5 48 81 ec 40 01 00 00 48 89 b4 24 70 01 00 00"
)
X64_G4 = h(
    "4c 8d a4 24 68 ff ff ff 4d 3b 66 10 0f 86 f9 06 00 00"
    "55 48 89 e5 48 81 ec 10 01 00 00 0f 1f 00 48 85 c0 74 0a"
)

X64_165_BLOB = SEP + X64_G1 + SEP + X64_G2 + SEP + X64_G3 + SEP + X64_G4 + SEP
X64_165_GATES = {
    "eligibility screen off (x64, 1.6.4/1.6.5)",
    "auth result eligibility off (x64)",
    "consumer plan eligibility off (x64)",
    "free tier eligibility off (x64)",
}

# --- старые 1.2.7-фрагменты (только legacy-субгейты w2/w4) ---
OLD_ARM_W2 = h(
    "81 15 00 b5 00 0c 00 b4 02 20 40 39 c2 0b 00 37"
    "e8 76 ff 97 e0 4b 00 f9 e1 2f 00 f9"
)
OLD_ARM_W4 = h(
    "e0 05 00 b4 04 20 40 39 a4 05 00 37 04 94 44 a9"
    "c6 9c 03 d0 c6 a0 2a 91"
)
OLD_ARM_BLOB = SEP + OLD_ARM_W2 + SEP + OLD_ARM_W4 + SEP
OLD_ARM_GATES = {
    "eligibility screen off (arm64, w2)",
    "eligibility screen off (arm64, w4)",
}

# Прологи 1.2.7, совпадавшие с укороченной (24 байта) сигнатурой free tier.
OLD_FREE_TIER_PROLOGUES = [
    h(
        "90 0b 40 f9 f1 43 02 d1 3f 02 10 eb 29 32 00 54"
        "f4 43 04 d1 9d fa 3f a9 9f 02 00 91 fd 23 00 d1"
        "ea 2f 15 a9 ea af 0f a9 ed bb 16 a9 ec 53 00 f9"
    ),
    h(
        "90 0b 40 f9 f1 43 02 d1 3f 02 10 eb 29 32 00 54"
        "f4 43 04 d1 9d fa 3f a9 9f 02 00 91 fd 23 00 d1"
        "e0 8f 00 f9 02 70 40 b9 1f 20 03 d5 5f 08 00 71"
    ),
]
# Дубли пролога checkConsumerPlanEligibility с другим хвостом (1.6.5).
DUP_CONSUMER_PLAN_PROLOGUES = [
    h(
        "90 0b 40 f9 f1 03 03 d1 3f 02 10 eb a9 23 00 54"
        "f4 03 05 d1 9d fa 3f a9 9f 02 00 91 fd 23 00 d1"
        "e0 a7 00 f9 e2 8f 15 a9 e1 ab 00 f9 ff 77 00 f9"
    ),
    h(
        "90 0b 40 f9 f1 03 03 d1 3f 02 10 eb a9 23 00 54"
        "f4 03 05 d1 9d fa 3f a9 9f 02 00 91 fd 23 00 d1"
        "e0 a7 00 f9 e3 83 05 39 e2 03 1f aa e4 03 1f aa"
    ),
]
# Инлайн-дубль auth-проверки внутри checkConsumerPlanEligibility (x64):
# без хвоста mov rax,rcx (48 89 c8) не должен матчиться.
X64_AUTH_DUP = h(
    "48 85 c9 0f 84 f4 02 00 00 80 79 08 00 0f 85 ea 02 00 00"
    "48 8b 94 24 70 01 00 00"
)


def resolve_entries(data):
    entries = []
    for kind, offsets, gate in agy.CLI_GATE.resolve_all(bytes(data)):
        for off in offsets:
            entries.append((kind, off, gate))
    return entries


def collect_patches(data):
    return [(off, gate) for _kind, off, gate in resolve_entries(data) if _kind == "unpatched"]


def write_temp(data):
    f = tempfile.NamedTemporaryFile(prefix="agy-synth-", delete=False)
    try:
        f.write(data)
    finally:
        f.close()
    return f.name


class SyntheticGateMixin:
    blob = b""
    expected_gates = set()

    def assert_gate_set(self, entries, expected):
        self.assertEqual({gate.desc for _kind, _off, gate in entries}, set(expected))
        for kind, _off, gate in entries:
            self.assertEqual(kind, "unpatched", gate.desc)

    def assert_status(self, data, expected):
        path = write_temp(data)
        try:
            self.assertEqual(agy.get_status(path)[0], expected)
        finally:
            os.unlink(path)

    def test_four_gates_detect_and_patch_roundtrip(self):
        entries = resolve_entries(self.blob)
        self.assert_gate_set(entries, self.expected_gates)
        self.assertEqual(len(entries), len(self.expected_gates))

        patches = collect_patches(self.blob)
        self.assertEqual(len(patches), len(self.expected_gates))
        self.assert_status(self.blob, "unpatched")

        patched = apply_patches_to_data(bytearray(self.blob), patches)
        self.assertEqual(len(patched), len(self.blob))
        self.assert_status(patched, "patched")

        # Каждый субгейт теперь в patched-форме, ровно одно вхождение.
        post = resolve_entries(patched)
        self.assertEqual({gate.desc for _kind, _off, gate in post}, set(self.expected_gates))
        for kind, off, gate in post:
            self.assertEqual(kind, "patched", gate.desc)
        self.assertEqual(len(post), len(self.expected_gates))
        self.assertEqual(
            {off for _kind, off, _gate in post},
            {off for off, _gate in patches},
        )

        # Повторный патч идемпотентен (byte-for-byte).
        again = apply_patches_to_data(
            bytearray(patched),
            [(off, gate) for _kind, off, gate in post],
        )
        self.assertEqual(again, patched)

    def test_requires_all_gates_for_patched_status(self):
        patches = collect_patches(self.blob)
        for skip in range(len(patches)):
            with self.subTest(skipped=patches[skip][1].desc):
                partial = apply_patches_to_data(
                    bytearray(self.blob),
                    [p for i, p in enumerate(patches) if i != skip],
                )
                self.assert_status(partial, "unpatched")

                kinds = {gate.desc: kind for kind, _off, gate in resolve_entries(partial)}
                for gate_desc in self.expected_gates:
                    expected_kind = "unpatched" if gate_desc == patches[skip][1].desc else "patched"
                    self.assertEqual(kinds.get(gate_desc), expected_kind, gate_desc)


class CLI165Arm64Tests(SyntheticGateMixin, unittest.TestCase):
    blob = ARM_165_BLOB
    expected_gates = ARM_165_GATES

    def test_specificity_avoids_old_and_duplicate_prologues(self):
        free_sig = agy.CLI_FREE_TIER_ARM64.sig
        for prologue in OLD_FREE_TIER_PROLOGUES:
            self.assertIsNone(free_sig.search(prologue))
        consumer_sig = agy.CLI_CONSUMER_PLAN_ARM64.sig
        for prologue in DUP_CONSUMER_PLAN_PROLOGUES:
            self.assertIsNone(consumer_sig.search(prologue))
        # Старые билды не содержат сигнатуры w10.
        w10_sig = agy.CLI_GATE_ARM64_W10.sig
        self.assertIsNone(w10_sig.search(OLD_ARM_BLOB))


class CLI165X64Tests(SyntheticGateMixin, unittest.TestCase):
    blob = X64_165_BLOB
    expected_gates = X64_165_GATES

    def test_specificity_avoids_x64_duplicates(self):
        auth_sig = agy.CLI_AUTH_RESULT_X64.sig
        self.assertIsNone(auth_sig.search(X64_AUTH_DUP))
        # В 1.6.5 x64 старая сигнатура без NOP не матчится, а новая — да.
        self.assertIsNone(agy.CLI_GATE_X64.sig.search(X64_G1))
        self.assertIsNotNone(agy.CLI_GATE_X64_NOP.sig.search(X64_G1))


class LegacyArm64CompatibilityTests(unittest.TestCase):
    """1.2.7-билд не содержит новых гейтов и патчится по-старому."""

    def test_old_gates_only_and_patched_after_legacy_patch(self):
        entries = resolve_entries(OLD_ARM_BLOB)
        self.assertEqual({gate.desc for _kind, _off, gate in entries}, OLD_ARM_GATES)
        for kind, _off, gate in entries:
            self.assertEqual(kind, "unpatched", gate.desc)

        # Новые сигнатуры не должны находить ничего в старом фрагменте.
        for gate in (
            agy.CLI_GATE_ARM64_W10,
            agy.CLI_AUTH_RESULT_X64,
            agy.CLI_CONSUMER_PLAN_ARM64,
            agy.CLI_FREE_TIER_ARM64,
        ):
            self.assertIsNone(gate.sig.search(OLD_ARM_BLOB), gate.desc)

        patches = collect_patches(OLD_ARM_BLOB)
        self.assertEqual(len(patches), 2)
        patched = apply_patches_to_data(bytearray(OLD_ARM_BLOB), patches)
        post = resolve_entries(patched)
        self.assertEqual({gate.desc for _kind, _off, gate in post}, OLD_ARM_GATES)
        self.assertTrue(all(kind == "patched" for kind, _off, _gate in post))

        path = write_temp(OLD_ARM_BLOB)
        patched_path = write_temp(patched)
        try:
            self.assertEqual(agy.get_status(path)[0], "unpatched")
            self.assertEqual(agy.get_status(patched_path)[0], "patched")
        finally:
            os.unlink(path)
            os.unlink(patched_path)


if __name__ == "__main__":
    unittest.main(verbosity=2)

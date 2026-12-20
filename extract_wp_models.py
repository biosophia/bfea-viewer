#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generic Mock-bpy / Mock-mathutils Extractor for BFEA Python Scripts
Executes legacy and modern BFEA scripts (WP2 / WP3 / WP9) safely without Blender,
capturing Formula subclass inheritance, crank keyframes, bone-parent hierarchies,
external constraints, and multi-phase / multi-step diffs into bfea_graph_v1 IRs.
"""

from pathlib import Path
import contextlib
import io
import json
import math
import re
import sys
import types
from typing import Any, Dict, List, Optional, Tuple


WP2_DIR = Path("/home/WORKS/VARIPON/Work-Plan-2-humans")

WP2_MODEL_SPECS: List[Dict[str, Any]] = [
    {
        "id": "2.10.2.2",
        "slug": "wp2_drum_major",
        "family": "2.10.2.2 Integrated - Swinging : Drum Major",
        "default_phase": "main",
        "phases": [
            {
                "key": "main",
                "label": "Drum Major",
                "model_id": "2.10.2.2",
                "path": WP2_DIR / "Task-2.10.2-Drum-Major" / "Task 2.10.2.2 Integrated - Swinging : Drum major.py",
            }
        ],
    },
    {
        "id": "2.1.3",
        "slug": "wp2_sprinting",
        "family": "2.1.3 Integrated - Sprinting (0m – 100m)",
        "default_phase": "0m",
        "phases": [
            {"key": "0m", "label": "0m", "model_id": "2.1.3.0", "path": WP2_DIR / "Task-2.1.3-Sprinting" / "Task 2.1.3 Integrated - Sprinting : 0m.py"},
            {"key": "2m", "label": "2m", "model_id": "2.1.3.2", "path": WP2_DIR / "Task-2.1.3-Sprinting" / "Task 2.1.3 Integrated - Sprinting : 2m.py"},
            {"key": "10m", "label": "10m", "model_id": "2.1.3.10", "path": WP2_DIR / "Task-2.1.3-Sprinting" / "Task 2.1.3 Integrated - Sprinting : 10m.py"},
            {"key": "18m", "label": "18m", "model_id": "2.1.3.18", "path": WP2_DIR / "Task-2.1.3-Sprinting" / "Task 2.1.3 Integrated - Sprinting : 18m.py"},
            {"key": "26m", "label": "26m", "model_id": "2.1.3.26", "path": WP2_DIR / "Task-2.1.3-Sprinting" / "Task 2.1.3 Integrated - Sprinting : 26m.py"},
            {"key": "34-100m", "label": "34-100m", "model_id": "2.1.3.34", "path": WP2_DIR / "Task-2.1.3-Sprinting" / "Task 2.1.3 Integrated - Sprinting : 34-100m.py"},
        ],
    },
    {
        "id": "2.1.2.9",
        "slug": "wp2_running",
        "family": "2.1.2.9 Integrated - Running",
        "default_phase": "main",
        "phases": [
            {
                "key": "main",
                "label": "Running",
                "model_id": "2.1.2.9",
                "path": WP2_DIR / "Task-2.1.1-2.1.2-Running" / "Task 2.1.2.9 Integrated - Running.py",
            }
        ],
    },
    {
        "id": "2.9.4.53",
        "slug": "wp2_baat_jaam_do",
        "family": "2.9.4.53 Integrated - Kung Fu : Baat Jaam Do",
        "default_phase": "step_12",
        "phases": [
            {"key": "step_12", "label": ".12", "model_id": "2.9.4.53.12", "path": WP2_DIR / "Task-2.9.4-KungFu-Baat-Jaam-Do" / "Task 2.9.4.53.12 Integrated - Kung Fu : Baat Jaam Do.py"},
            {"key": "base", "label": "Base", "model_id": "2.9.4.53", "path": WP2_DIR / "Task-2.9.4-KungFu-Baat-Jaam-Do" / "Task 2.9.4.53 Integrated - Kung Fu : Baat Jaam Do.py"},
            {"key": "step_6", "label": ".6", "model_id": "2.9.4.53.6", "path": WP2_DIR / "Task-2.9.4-KungFu-Baat-Jaam-Do" / "Task 2.9.4.53.6 Integrated - Kung Fu : Baat Jaam Do.py"},
            {"key": "step_7", "label": ".7", "model_id": "2.9.4.53.7", "path": WP2_DIR / "Task-2.9.4-KungFu-Baat-Jaam-Do" / "Task 2.9.4.53.7 Integrated - Kung Fu : Baat Jaam Do.py"},
            {"key": "step_8", "label": ".8", "model_id": "2.9.4.53.8", "path": WP2_DIR / "Task-2.9.4-KungFu-Baat-Jaam-Do" / "Task 2.9.4.53.8 Integrated - Kung Fu : Baat Jaam Do.py"},
            {"key": "step_9", "label": ".9", "model_id": "2.9.4.53.9", "path": WP2_DIR / "Task-2.9.4-KungFu-Baat-Jaam-Do" / "Task 2.9.4.53.9 Integrated - Kung Fu : Baat Jaam Do.py"},
            {"key": "step_10", "label": ".10", "model_id": "2.9.4.53.10", "path": WP2_DIR / "Task-2.9.4-KungFu-Baat-Jaam-Do" / "Task 2.9.4.53.10 Integrated - Kung Fu : Baat Jaam Do.py"},
            {"key": "step_11", "label": ".11", "model_id": "2.9.4.53.11", "path": WP2_DIR / "Task-2.9.4-KungFu-Baat-Jaam-Do" / "Task 2.9.4.53.11 Integrated - Kung Fu : Baat Jaam Do.py"},
        ],
    },
    {
        "id": "2.9.3",
        "slug": "wp2_biu_jee",
        "family": "2.9.3 Kung Fu : Biu Jee",
        "default_phase": "main",
        "phases": [
            {
                "key": "main",
                "label": "Biu Jee",
                "model_id": "2.9.3",
                "path": WP2_DIR / "Task-2.9.3-KungFu-Biu-Jee" / "Task 2.9.3 Kung Fu : Biu Jee.py",
            }
        ],
    },
    {
        "id": "2.9.2",
        "slug": "wp2_pole_arms",
        "family": "2.9.2 Kung Fu : Pole Arms (Ventral / Lateral / Caudal)",
        "default_phase": "ventral",
        "phases": [
            {"key": "ventral", "label": "Ventral", "model_id": "2.9.2.1", "path": WP2_DIR / "Task-2.9.2-KungFu-Pole-Arms" / "Task 2.9.2.1 Kung Fu : Pole arms - Ventral.py"},
            {"key": "lateral", "label": "Lateral", "model_id": "2.9.2.2", "path": WP2_DIR / "Task-2.9.2-KungFu-Pole-Arms" / "Task 2.9.2.2 Kung Fu : Pole arms - Lateral.py"},
            {"key": "caudal", "label": "Caudal", "model_id": "2.9.2.3.1", "path": WP2_DIR / "Task-2.9.2-KungFu-Pole-Arms" / "Task 2.9.2.3.1 Kung Fu : Pole arms - Caudal.py"},
        ],
    },
    {
        "id": "2.9.1",
        "slug": "wp2_chain_punch",
        "family": "2.9.1 Kung Fu : Chopping Chain Punch",
        "default_phase": "main",
        "phases": [
            {
                "key": "main",
                "label": "Chain Punch",
                "model_id": "2.9.1",
                "path": WP2_DIR / "Task-2.9.1-KungFu-Chopping-Chain-Punch" / "Task 2.9.1 Kung Fu : Chopping Chain Punch.py",
            }
        ],
    },
    {
        "id": "2.8.1",
        "slug": "wp2_butterfly",
        "family": "2.8.1 Integrated - Butterfly Stroke",
        "default_phase": "main",
        "phases": [
            {
                "key": "main",
                "label": "Butterfly",
                "model_id": "2.8.1",
                "path": WP2_DIR / "Task-2.8-Butterfly-Stroke" / "Task 2.8.1 Integrated - Butterfly stroke.py",
            }
        ],
    },
    {
        "id": "2.7.1.33",
        "slug": "wp2_breast_stroke",
        "family": "2.7.1.33 Integrated - Breast Stroke",
        "default_phase": "main",
        "phases": [
            {
                "key": "main",
                "label": "Breast Stroke",
                "model_id": "2.7.1.33",
                "path": WP2_DIR / "Task-2.7-Breast-Stroke" / "Task 2.7.1.33 Integrated - Breast stroke.py",
            }
        ],
    },
    {
        "id": "2.6.1",
        "slug": "wp2_front_crawl",
        "family": "2.6.1 Integrated - Front Crawl",
        "default_phase": "main",
        "phases": [
            {
                "key": "main",
                "label": "Front Crawl",
                "model_id": "2.6.1",
                "path": WP2_DIR / "Task-2.6-Front-Crawl" / "Task 2.6.1 Integrated - Front crawl.py",
            }
        ],
    },
]

WP3_DIR = Path("/home/WORKS/VARIPON/Work-Plan-3-multi-legs")

WP3_MODEL_SPECS: List[Dict[str, Any]] = [
    {
        "id": "3.1",
        "slug": "wp3_equestrianism",
        "family": "3.1 Integrated - Equestrianism (6 Gaits + Jump)",
        "default_phase": "walk",
        "normalize_id_patterns": [
            (r"^equestrianism-[a-z]+\.", "equestrianism."),
            (r"^w2\.mesh\.equestrianism-[a-z]+\.", "w2.mesh.equestrianism."),
        ],
        "phases": [
            {"key": "walk", "label": "Walk", "model_id": "3.1.1.2", "path": WP3_DIR / "Task-3.1-Equestrianism" / "Task 3.1.1.2 Integrated - Equestrianism : walk.py"},
            {"key": "step_pace", "label": "Step Pace", "model_id": "3.1.2.2", "path": WP3_DIR / "Task-3.1-Equestrianism" / "Task 3.1.2.2 Integrated - Equestrianism : step pace.py"},
            {"key": "pace", "label": "Pace", "model_id": "3.1.3.2", "path": WP3_DIR / "Task-3.1-Equestrianism" / "Task 3.1.3.2 Integrated - Equestrianism : pace.py"},
            {"key": "trot", "label": "Trot", "model_id": "3.1.4.2", "path": WP3_DIR / "Task-3.1-Equestrianism" / "Task 3.1.4.2 Integrated - Equestrianism : trot.py"},
            {"key": "canter", "label": "Canter", "model_id": "3.1.5.2", "path": WP3_DIR / "Task-3.1-Equestrianism" / "Task 3.1.5.2 Integrated - Equestrianism : canter.py"},
            {"key": "gallop", "label": "Gallop", "model_id": "3.1.6.2", "path": WP3_DIR / "Task-3.1-Equestrianism" / "Task 3.1.6.2 Integrated - Equestrianism : gallop.py"},
            {"key": "jump", "label": "Jump", "model_id": "3.1.7.2", "path": WP3_DIR / "Task-3.1-Equestrianism" / "Task 3.1.7.2 Integrated - Equestrianism : jump.py"},
        ],
    },
    {
        "id": "3.3",
        "slug": "wp3_dung_beetle",
        "family": "3.3 Integrated - Dung Beetle (Gait / Rolling Ball / + Flight)",
        "default_phase": "gait",
        "phases": [
            {"key": "gait", "label": "Gait (3.3.1)", "model_id": "3.3.1", "path": WP3_DIR / "Task-3.3-Dung-Beetles-Gait" / "Task 3.3.1 Integrated - DungBeetle : gait.py"},
            {"key": "rolling", "label": "Rolling Ball (3.3.2)", "model_id": "3.3.2", "path": WP3_DIR / "Task-3.3-Dung-Beetles-Gait" / "Task 3.3.2 Integrated - DungBeetle : gait - Rolling poop.py"},
            {"key": "gait_flight", "label": "Gait + Flight", "model_id": "3.3.1+9.1.1", "path": WP3_DIR / "Task-3.3-Dung-Beetles-Gait" / "Task 3.3.1 + 9.1.1 Integrated - DungBeetle : gait and flight.py"},
            {"key": "rolling_flight", "label": "Rolling + Flight", "model_id": "3.3.2+9.1.1", "path": WP3_DIR / "Task-3.3-Dung-Beetles-Gait" / "Task 3.3.2+9.1.1 Integrated - DungBeetle : gait and flight.py"},
        ],
    },
    {
        "id": "3.4",
        "slug": "wp3_millipede",
        "family": "3.4.1 Integrated - Millipede : Gait",
        "default_phase": "main",
        "phases": [
            {"key": "main", "label": "Millipede", "model_id": "3.4.1", "path": WP3_DIR / "Task-3.4-Millipede-Gait" / "Task 3.4.1 Integrated - Millipede : gait.py"},
        ],
    },
]

WP9_DIR = Path("/home/WORKS/VARIPON/Work-Plan-9-divine-flight")

WP9_MODEL_SPECS: List[Dict[str, Any]] = [
    {
        "id": "9.1",
        "slug": "wp9_dung_beetle_flight",
        "family": "9.1 Integrated - Dung Beetle : Flight (+ Gait Unified)",
        "default_phase": "flight",
        "phases": [
            {"key": "flight", "label": "Flight (9.1.1)", "model_id": "9.1.1", "path": WP9_DIR / "Task-9.1-Dung-Beetles-Flight" / "Task 9.1.1 Integrated - DungBeetle : flight.py"},
            {"key": "gait_flight", "label": "Gait + Flight", "model_id": "3.3.1+9.1.1", "path": WP9_DIR / "Task-9.1-Dung-Beetles-Flight" / "Task 3.3.1 + 9.1.1 Integrated - DungBeetle : gait and flight.py"},
            {"key": "rolling_flight", "label": "Rolling + Flight", "model_id": "3.3.2+9.1.1", "path": WP9_DIR / "Task-9.1-Dung-Beetles-Flight" / "Task 3.3.2+9.1.1 Integrated - DungBeetle : gait and flight.py"},
        ],
    },
    {
        "id": "9.2",
        "slug": "wp9_damselfly",
        "family": "9.2 Damselflies : Thrust",
        "default_phase": "main",
        "phases": [
            {"key": "main", "label": "Thrust", "model_id": "9.2", "path": WP9_DIR / "Task-9.2-Damselflies" / "Task 9.2 Damselflies : Thrust.py"},
        ],
    },
    {
        "id": "9.4",
        "slug": "wp9_bats",
        "family": "9.4 Bats : Thrust & Lift Modes",
        "default_phase": "thrust",
        "phases": [
            {"key": "thrust", "label": "Thrust", "model_id": "9.4.1", "path": WP9_DIR / "Task-9.4-Bats" / "Task 9.4.1 Bats : Thrust.py"},
            {"key": "lift_minimal", "label": "Lift · Minimal", "model_id": "9.4.2", "path": WP9_DIR / "Task-9.4-Bats" / "Task 9.4.2 Bats : Lift(minimal).py"},
            {"key": "lift_mean", "label": "Lift · Mean", "model_id": "9.4.3", "path": WP9_DIR / "Task-9.4-Bats" / "Task 9.4.3 Bats : Lift(mean).py"},
            {"key": "lift_impact", "label": "Lift · Impact", "model_id": "9.4.4", "path": WP9_DIR / "Task-9.4-Bats" / "Task 9.4.4 Bats : Lift(impact).py"},
        ],
    },
]


# ---------------------------------------------------------------------------
# Pure-Python Mock mathutils
# ---------------------------------------------------------------------------
def _make_mock_mathutils():
    mod = types.ModuleType("mathutils")

    class Vector:
        def __init__(self, seq=(0.0, 0.0, 0.0)):
            if isinstance(seq, Vector):
                self._v = list(seq._v)
            else:
                self._v = [float(x) for x in seq]
            if len(self._v) == 2:
                self._v.append(0.0)

        def _get(self, i):
            return self._v[i] if i < len(self._v) else 0.0

        @property
        def x(self):
            return self._get(0)

        @x.setter
        def x(self, val):
            self._v[0] = float(val)

        @property
        def y(self):
            return self._get(1)

        @y.setter
        def y(self, val):
            self._v[1] = float(val)

        @property
        def z(self):
            return self._get(2)

        @z.setter
        def z(self, val):
            while len(self._v) < 3:
                self._v.append(0.0)
            self._v[2] = float(val)

        @property
        def length(self):
            return math.sqrt(sum(c * c for c in self._v))

        @property
        def length_squared(self):
            return sum(c * c for c in self._v)

        @length.setter
        def length(self, val):
            cur = self.length
            if cur > 1e-12:
                s = float(val) / cur
                self._v = [c * s for c in self._v]

        def normalized(self):
            cur = self.length
            if cur < 1e-12:
                return Vector([0.0] * len(self._v))
            return Vector([c / cur for c in self._v])

        def normalize(self):
            cur = self.length
            if cur >= 1e-12:
                self._v = [c / cur for c in self._v]

        def copy(self):
            return Vector(self._v)

        def dot(self, other):
            o = other if isinstance(other, Vector) else Vector(other)
            return sum(a * b for a, b in zip(self._v, o._v))

        def cross(self, other):
            o = other if isinstance(other, Vector) else Vector(other)
            return Vector((
                self.y * o.z - self.z * o.y,
                self.z * o.x - self.x * o.z,
                self.x * o.y - self.y * o.x,
            ))

        def to_tuple(self, precision=None):
            if precision is not None:
                return tuple(round(c, precision) for c in self._v)
            return tuple(self._v)

        def __len__(self):
            return len(self._v)

        def __iter__(self):
            return iter(self._v)

        def __getitem__(self, idx):
            return self._v[idx]

        def __setitem__(self, idx, val):
            self._v[idx] = float(val)

        def __neg__(self):
            return Vector([-c for c in self._v])

        def __pos__(self):
            return Vector(self._v)

        def __add__(self, other):
            o = other if isinstance(other, (Vector, tuple, list)) else [other] * len(self._v)
            return Vector([a + b for a, b in zip(self._v, o)])

        def __radd__(self, other):
            return self.__add__(other)

        def __sub__(self, other):
            o = other if isinstance(other, (Vector, tuple, list)) else [other] * len(self._v)
            return Vector([a - b for a, b in zip(self._v, o)])

        def __rsub__(self, other):
            o = other if isinstance(other, (Vector, tuple, list)) else [other] * len(self._v)
            return Vector([b - a for a, b in zip(self._v, o)])

        def __mul__(self, other):
            if isinstance(other, (int, float)):
                return Vector([c * float(other) for c in self._v])
            if isinstance(other, Matrix):
                return other.__rmul__(self)
            return Vector([a * b for a, b in zip(self._v, other)])

        def __rmul__(self, other):
            if isinstance(other, (int, float)):
                return Vector([float(other) * c for c in self._v])
            if isinstance(other, Matrix):
                return other.__mul__(self)
            return self.__mul__(other)

        def __truediv__(self, other):
            return Vector([c / float(other) for c in self._v])

        def __repr__(self):
            return f"Vector({tuple(self._v)})"

    class Euler:
        def __init__(self, angles=(0.0, 0.0, 0.0), order="XYZ"):
            if isinstance(angles, Euler):
                self._v = list(angles._v)
                self.order = angles.order
            else:
                self._v = [float(x) for x in angles]
                while len(self._v) < 3:
                    self._v.append(0.0)
                self.order = str(order)

        @property
        def x(self):
            return self._v[0]

        @x.setter
        def x(self, val):
            self._v[0] = float(val)

        @property
        def y(self):
            return self._v[1]

        @y.setter
        def y(self, val):
            self._v[1] = float(val)

        @property
        def z(self):
            return self._v[2]

        @z.setter
        def z(self, val):
            self._v[2] = float(val)

        def copy(self):
            return Euler(self._v, self.order)

        def to_matrix(self):
            cx, sx = math.cos(self._v[0]), math.sin(self._v[0])
            cy, sy = math.cos(self._v[1]), math.sin(self._v[1])
            cz, sz = math.cos(self._v[2]), math.sin(self._v[2])
            rx = Matrix([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
            ry = Matrix([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
            rz = Matrix([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
            mats = {"X": rx, "Y": ry, "Z": rz}
            res = Matrix.Identity(3)
            for ch in reversed(self.order):
                res = res @ mats[ch]
            return res

        def __len__(self):
            return 3

        def __iter__(self):
            return iter(self._v)

        def __getitem__(self, idx):
            return self._v[idx]

        def __setitem__(self, idx, val):
            self._v[idx] = float(val)

        def __repr__(self):
            return f"Euler({tuple(self._v)}, '{self.order}')"

    class Matrix:
        def __init__(self, rows=None):
            if rows is None:
                self._m = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]
            elif isinstance(rows, Matrix):
                self._m = [list(r) for r in rows._m]
            else:
                self._m = [[float(x) for x in r] for r in rows]

        @classmethod
        def Identity(cls, size=4):
            return cls([[1.0 if i == j else 0.0 for j in range(size)] for i in range(size)])

        @classmethod
        def Translation(cls, vec):
            v = Vector(vec)
            return cls([[1.0, 0.0, 0.0, v.x], [0.0, 1.0, 0.0, v.y], [0.0, 0.0, 1.0, v.z], [0.0, 0.0, 0.0, 1.0]])

        @classmethod
        def Rotation(cls, angle, size, axis):
            c, s = math.cos(float(angle)), math.sin(float(angle))
            if isinstance(axis, str):
                ax = axis.upper()
                if ax == "X":
                    m3 = [[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]]
                elif ax == "Y":
                    m3 = [[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]]
                else:
                    m3 = [[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]]
            else:
                u = Vector(axis).normalized()
                ux, uy, uz = u.x, u.y, u.z
                oc = 1.0 - c
                m3 = [
                    [c + ux * ux * oc, ux * uy * oc - uz * s, ux * uz * oc + uy * s],
                    [uy * ux * oc + uz * s, c + uy * uy * oc, uy * uz * oc - ux * s],
                    [uz * ux * oc - uy * s, uz * uy * oc + ux * s, c + uz * uz * oc],
                ]
            if size == 4:
                return cls([m3[0] + [0.0], m3[1] + [0.0], m3[2] + [0.0], [0.0, 0.0, 0.0, 1.0]])
            return cls(m3)

        def copy(self):
            return Matrix(self._m)

        def to_4x4(self):
            if len(self._m) == 4:
                return self.copy()
            return Matrix([self._m[0][:3] + [0.0], self._m[1][:3] + [0.0], self._m[2][:3] + [0.0], [0.0, 0.0, 0.0, 1.0]])

        @property
        def translation(self):
            return self.to_translation()

        def to_3x3(self):
            return Matrix([r[:3] for r in self._m[:3]])

        def to_translation(self):
            if len(self._m) >= 4:
                return Vector((self._m[0][3], self._m[1][3], self._m[2][3]))
            return Vector((0.0, 0.0, 0.0))

        def to_euler(self, order="XYZ"):
            sy = -self._m[2][0]
            if abs(sy) < 0.999999:
                y = math.asin(max(-1.0, min(1.0, sy)))
                x = math.atan2(self._m[2][1], self._m[2][2])
                z = math.atan2(self._m[1][0], self._m[0][0])
            else:
                y = math.pi / 2 if sy > 0 else -math.pi / 2
                x = math.atan2(-self._m[1][2], self._m[1][1])
                z = 0.0
            return Euler((x, y, z), order)

        def inverted(self):
            n = len(self._m)
            a = [self._m[i][:] + [1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
            for i in range(n):
                piv = max(range(i, n), key=lambda r: abs(a[r][i]))
                a[i], a[piv] = a[piv], a[i]
                div = a[i][i]
                if abs(div) < 1e-12:
                    return Matrix.Identity(n)
                a[i] = [v / div for v in a[i]]
                for r in range(n):
                    if r != i:
                        f = a[r][i]
                        a[r] = [a[r][c] - f * a[i][c] for c in range(2 * n)]
            return Matrix([row[n:] for row in a])

        def transposed(self):
            n = len(self._m)
            return Matrix([[self._m[j][i] for j in range(n)] for i in range(n)])

        def to_quaternion(self):
            return Quaternion()

        def decompose(self):
            return (self.to_translation(), self.to_3x3().to_quaternion(), Vector((1.0, 1.0, 1.0)))

        def __matmul__(self, other):
            if isinstance(other, Matrix):
                n = len(self._m)
                return Matrix([[sum(self._m[i][k] * other._m[k][j] for k in range(n)) for j in range(n)] for i in range(n)])
            if isinstance(other, Vector):
                v = list(other._v)
                n = len(self._m)
                while len(v) < n:
                    v.append(1.0)
                out = [sum(self._m[i][j] * v[j] for j in range(n)) for i in range(n)]
                return Vector(out[:len(other._v)] if len(other._v) < n else out)
            return self.copy()

        def __mul__(self, other):
            return self.__matmul__(other)

        def __rmul__(self, other):
            if isinstance(other, Vector):
                return self.__matmul__(other)
            return self.copy()

        def __getitem__(self, idx):
            return self._m[idx]

    class Quaternion:
        def __init__(self, seq=(1.0, 0.0, 0.0, 0.0)):
            self._q = [float(x) for x in seq]

        def to_matrix(self):
            return Matrix.Identity(3)

        def to_euler(self, order="XYZ"):
            return Euler((0.0, 0.0, 0.0), order)

    mod.Vector = Vector
    mod.Euler = Euler
    mod.Matrix = Matrix
    mod.Quaternion = Quaternion
    return mod


# ---------------------------------------------------------------------------
# Pure-Python Mock bpy
# ---------------------------------------------------------------------------
def _make_mock_bpy(mu):
    bpy_mod = types.ModuleType("bpy")

    def _to_vec(val):
        return val if isinstance(val, mu.Vector) else mu.Vector(val)

    def _to_euler(val):
        return val if isinstance(val, mu.Euler) else mu.Euler(val)

    class MockKeyframe:
        def __init__(self, frame, value):
            self.co = (float(frame), float(value))
            self.interpolation = "LINEAR"

    class MockModifier:
        def __init__(self, mtype="CYCLES", name=""):
            self.type = mtype
            self.name = name or mtype
            self.mode_before = "NONE"
            self.mode_after = "NONE"
            self.object = None
            self.use_bone_envelopes = False
            self.use_vertex_groups = True

    class MockModifierList(list):
        def new(self, *args, **kwargs):
            mtype = kwargs.get("type", args[1] if len(args) > 1 else (args[0] if args else "CYCLES"))
            name = kwargs.get("name", args[0] if len(args) > 1 else mtype)
            m = MockModifier(mtype, name)
            self.append(m)
            return m

    class MockFCurve:
        def __init__(self, data_path, array_index=0):
            self.data_path = data_path
            self.array_index = array_index
            self.keyframe_points = []
            self.modifiers = MockModifierList()

    class MockChannelbag:
        def __init__(self, fcurves):
            self.fcurves = fcurves

    class MockStrip:
        def __init__(self, fcurves):
            self._fcurves = fcurves

        def channelbag(self, slot=None):
            return MockChannelbag(self._fcurves)

    class MockLayer:
        def __init__(self, fcurves):
            self.strips = [MockStrip(fcurves)]

    class MockAction:
        def __init__(self, name="Action"):
            self.name = name
            self.fcurves = []
            self.layers = [MockLayer(self.fcurves)]

    class MockAnimData:
        def __init__(self):
            self.action = MockAction()
            self.action_slot = object()
            self.drivers = []

    class MockConstraint:
        def __init__(self, ctype, name=None):
            self.type = ctype
            self.name = name or ctype
            self.target = None
            self.subtarget = ""
            self.influence = 1.0
            self.chain_count = 0
            self.pole_target = None
            self.pole_subtarget = ""
            self.pole_angle = 0.0
            self.track_axis = "TRACK_Y"
            self.up_axis = "UP_Z"
            self.use_x = True
            self.use_y = True
            self.use_z = True
            self.use_offset = False
            self.owner_space = "WORLD"
            self.target_space = "WORLD"
            self.mute = False

    class MockConstraintList(list):
        def new(self, type="COPY_LOCATION"):
            c = MockConstraint(type, type)
            self.append(c)
            return c

        def get(self, name, default=None):
            for c in self:
                if c.name == name or c.type == name:
                    return c
            return default

        def remove(self, c):
            if c in self:
                list.remove(self, c)

    class MockCollection(list):
        def __init__(self, name="Collection", on_new=None):
            super().__init__()
            self.name = name
            self._by_name = {}
            self._on_new = on_new
            self.active = None

        def _unique_name(self, name):
            if name not in self._by_name:
                return name
            i = 1
            while f"{name}.{i:03d}" in self._by_name:
                i += 1
            return f"{name}.{i:03d}"

        def link(self, item):
            if item not in self:
                self.append(item)
            self._by_name[item.name] = item
            return item

        def unlink(self, item):
            if item in self:
                list.remove(self, item)
            if self._by_name.get(item.name) is item:
                del self._by_name[item.name]

        def remove(self, item, do_unlink=True):
            self.unlink(item)

        def new(self, *args, **kwargs):
            if self._on_new:
                item = self._on_new(*args, **kwargs)
                self.link(item)
                self.active = item
                return item
            raise NotImplementedError("new() not configured")

        def get(self, key, default=None):
            if key in self._by_name:
                return self._by_name[key]
            for item in self:
                if getattr(item, "name", None) == key:
                    self._by_name[key] = item
                    return item
            return default

        def keys(self):
            return [getattr(x, "name", "") for x in self]

        def values(self):
            return list(self)

        def items(self):
            return [(getattr(x, "name", ""), x) for x in self]

        def __contains__(self, key):
            if isinstance(key, str):
                return self.get(key) is not None
            return list.__contains__(self, key)

        def __getitem__(self, key):
            if isinstance(key, str):
                found = self.get(key)
                if found is not None:
                    return found
                if getattr(self, "_auto_mesh", False):
                    m = MockMesh(key)
                    ob = MockObject(key, m)
                    self.link(ob)
                    return ob
                if getattr(self, "_auto_col", False):
                    return _new_collection(key)
                raise KeyError(key)
            return list.__getitem__(self, key)

    class MockEditBone:
        def __init__(self, name, armature):
            self.name = name
            self._armature = armature
            self._head = mu.Vector((0.0, 0.0, 0.0))
            self._tail = mu.Vector((0.0, 1.0, 0.0))
            self.parent = None
            self.use_connect = False
            self.roll = 0.0
            self.use_deform = True
            self.layers = [True] + [False] * 31
            self.select = False
            self.select_head = False
            self.select_tail = False
            self.hide = False

        @property
        def head(self):
            return self._head

        @head.setter
        def head(self, val):
            self._head = _to_vec(val)

        @property
        def tail(self):
            return self._tail

        @tail.setter
        def tail(self, val):
            self._tail = _to_vec(val)

        @property
        def length(self):
            return (self._tail - self._head).length

        @property
        def matrix(self):
            d = (self._tail - self._head).normalized()
            if d.length < 1e-9:
                d = mu.Vector((0.0, 1.0, 0.0))
            up = mu.Vector((0.0, 0.0, 1.0)) if abs(d.z) < 0.99 else mu.Vector((1.0, 0.0, 0.0))
            x = d.cross(up).normalized()
            z = x.cross(d).normalized()
            return mu.Matrix([
                [x.x, d.x, z.x, self._head.x],
                [x.y, d.y, z.y, self._head.y],
                [x.z, d.z, z.z, self._head.z],
                [0.0, 0.0, 0.0, 1.0],
            ])

        def align_roll(self, vector):
            pass

    class MockBone:
        def __init__(self, name, armature=None):
            self.name = name
            self._armature = armature
            self.parent = None
            self.select = False
            self.hide = False
            self.hide_select = False
            self.use_deform = True
            self.layers = [True] + [False] * 31

        @property
        def matrix_local(self):
            if self._armature and self.name in self._armature.edit_bones:
                return self._armature.edit_bones[self.name].matrix
            return mu.Matrix.Identity(4)

    class MockPoseBone:
        def __init__(self, name, rig_obj):
            self.name = name
            self._rig_obj = rig_obj
            self.rotation_mode = "XYZ"
            self._rotation_euler = mu.Euler((0.0, 0.0, 0.0))
            self._location = mu.Vector((0.0, 0.0, 0.0))
            self._scale = mu.Vector((1.0, 1.0, 1.0))
            self.constraints = MockConstraintList()
            self.custom_shape = None
            self.custom_shape_scale_xyz = mu.Vector((1.0, 1.0, 1.0))
            self.lock_ik_x = False
            self.lock_ik_y = False
            self.lock_ik_z = False
            self._keyframes = []  # list of (frame, [rx, ry, rz])

        @property
        def bone(self):
            return self._rig_obj.data.bones.get(self.name)

        @property
        def id_data(self):
            return self._rig_obj

        @property
        def matrix(self):
            b = self.bone
            if b is not None:
                return b.matrix_local
            return mu.Matrix.Identity(4)

        @property
        def rotation_euler(self):
            return self._rotation_euler

        @rotation_euler.setter
        def rotation_euler(self, val):
            self._rotation_euler = _to_euler(val)

        @property
        def location(self):
            return self._location

        @location.setter
        def location(self, val):
            self._location = _to_vec(val)

        @property
        def scale(self):
            return self._scale

        @scale.setter
        def scale(self, val):
            self._scale = _to_vec(val)

        def keyframe_insert(self, data_path="rotation_euler", index=-1, frame=0, **kwargs):
            f = int(round(float(frame)))
            if "rotation" in data_path:
                self._keyframes.append((f, list(self._rotation_euler)))
            ad = self._rig_obj.animation_data
            if ad is None:
                ad = self._rig_obj.animation_data_create()
            dp = f'pose.bones["{self.name}"].{data_path}'
            idxs = [0, 1, 2] if index == -1 else [int(index)]
            vals = list(self._rotation_euler) if "rotation" in data_path else list(self._location)
            for ax in idxs:
                fc = next((c for c in ad.action.fcurves if c.data_path == dp and c.array_index == ax), None)
                if fc is None:
                    fc = MockFCurve(dp, ax)
                    ad.action.fcurves.append(fc)
                fc.keyframe_points.append(MockKeyframe(f, vals[ax] if ax < len(vals) else 0.0))
            return True

    class MockPose:
        def __init__(self, rig_obj):
            self._rig_obj = rig_obj
            self.bones = MockCollection("PoseBones")

        def ensure_bone(self, name):
            if name not in self.bones:
                pb = MockPoseBone(name, self._rig_obj)
                self.bones.link(pb)
            return self.bones[name]

    class MockBoneCollection(MockCollection):
        def __init__(self, name, on_new=None, mirror_on_active=None):
            self._mirror_on_active = mirror_on_active
            super().__init__(name, on_new)

        @property
        def active(self):
            return self._active

        @active.setter
        def active(self, val):
            self._active = val
            if self._mirror_on_active:
                self._mirror_on_active(val)

    class MockArmature:
        def __init__(self, name="Armature"):
            self.name = name
            self.display_type = "OCTAHEDRAL"
            self.show_names = False
            self.show_axes = False
            self.layers = [True] + [False] * 31
            self._linked_objects = []
            self.bones = MockBoneCollection("Bones")

            def _sync_active(eb):
                if eb is not None and eb.name in self.bones:
                    self.bones.active = self.bones[eb.name]

            def _new_edit_bone(bname):
                bname = self.edit_bones._unique_name(bname)
                eb = MockEditBone(bname, self)
                if bname not in self.bones:
                    self.bones.link(MockBone(bname, self))
                for ob in self._linked_objects:
                    if ob.pose:
                        ob.pose.ensure_bone(bname)
                return eb

            self.edit_bones = MockBoneCollection("EditBones", on_new=_new_edit_bone, mirror_on_active=_sync_active)

        def copy(self):
            dup = MockArmature(self.name + ".copy")
            dup.display_type = self.display_type
            dup.show_names = self.show_names
            dup.show_axes = self.show_axes
            for eb in self.edit_bones:
                neb = dup.edit_bones.new(eb.name)
                neb.head = eb.head.copy()
                neb.tail = eb.tail.copy()
                neb.use_connect = eb.use_connect
                neb.roll = eb.roll
            return dup

    class MockMesh:
        def __init__(self, name="Mesh"):
            self.name = name
            self.vertices = []
            self.edges = []
            self.polygons = []
            self.materials = []

        @property
        def users(self):
            return max(1, sum(1 for ob in data_objects if getattr(ob, "data", None) is self))

        def from_pydata(self, verts, edges, faces):
            self.vertices = list(verts)
            self.edges = list(edges)
            self.polygons = list(faces)

        def transform(self, mat):
            pass

        def update(self):
            pass

        def copy(self):
            return MockMesh(self.name + ".copy")

    class MockObject:
        def __init__(self, name="Object", data=None):
            self.name = name
            self._data = None
            self.pose = None
            self.data = data

        @property
        def data(self):
            return self._data

        @data.setter
        def data(self, val):
            self._data = val
            if isinstance(val, MockArmature):
                self.type = "ARMATURE"
                if self not in val._linked_objects:
                    val._linked_objects.append(self)
                self.pose = MockPose(self)
                for b in val.edit_bones:
                    self.pose.ensure_bone(b.name)
            elif isinstance(val, MockMesh):
                self.type = "MESH"
                if not hasattr(self, "pose"):
                    self.pose = None
            else:
                self.type = "EMPTY"
                if not hasattr(self, "pose"):
                    self.pose = None
            self.empty_display_type = "PLAIN_AXES"
            self.empty_display_size = 1.0
            self._location = mu.Vector((0.0, 0.0, 0.0))
            self._rotation_euler = mu.Euler((0.0, 0.0, 0.0))
            self._scale = mu.Vector((1.0, 1.0, 1.0))
            self.rotation_mode = "XYZ"
            self.parent = None
            self.parent_type = "OBJECT"
            self.parent_bone = ""
            self.constraints = MockConstraintList()
            self.modifiers = MockModifierList()
            self.animation_data = None
            self._selected = False
            self.hide_viewport = False
            self.hide_render = False
            self.show_in_front = False
            self.layers = [True] + [False] * 31
            self.matrix_parent_inverse = mu.Matrix.Identity(4)

        def animation_data_create(self):
            if self.animation_data is None:
                self.animation_data = MockAnimData()
            return self.animation_data

        @property
        def location(self):
            return self._location

        @location.setter
        def location(self, val):
            self._location = _to_vec(val)

        @property
        def rotation_euler(self):
            return self._rotation_euler

        @rotation_euler.setter
        def rotation_euler(self, val):
            self._rotation_euler = _to_euler(val)

        @property
        def scale(self):
            return self._scale

        @scale.setter
        def scale(self, val):
            self._scale = _to_vec(val)

        @property
        def matrix_local(self):
            rot = self._rotation_euler.to_matrix().to_4x4()
            tr = mu.Matrix.Translation(self._location)
            return tr @ rot

        @property
        def matrix_world(self):
            if self.parent is None:
                return self.matrix_local
            return self.parent.matrix_world @ self.matrix_local

        @property
        def select(self):
            return self._selected

        @select.setter
        def select(self, state):
            self._selected = bool(state)
            if self._selected and self not in scene_objects:
                scene_objects.link(self)

        def select_set(self, state=True, view_layer=None):
            self.select = bool(state)

        def select_get(self):
            return self._selected

        @property
        def users_collection(self):
            cols = [c for c in data_collections if self in c.objects]
            return cols or [scene_collection]

        def copy(self):
            c = MockObject(data_objects._unique_name(self.name + ".copy"), self.data)
            c.location = self._location.copy()
            c.rotation_euler = self._rotation_euler.copy()
            c.scale = self._scale.copy()
            data_objects.link(c)
            return c

        def keyframe_insert(self, data_path="location", index=-1, frame=0, **kwargs):
            return True

    class MockLayerCollection:
        def __init__(self, name="Collection"):
            self.name = name
            self.children = MockCollection("Children")
            self.objects = MockCollection("Objects")

    scene_objects = MockCollection("SceneObjects")
    data_armatures = MockCollection("Armatures", on_new=lambda name="Armature": MockArmature(data_armatures._unique_name(name)))
    data_meshes = MockCollection("Meshes", on_new=lambda name="Mesh": MockMesh(data_meshes._unique_name(name)))
    data_actions = MockCollection("Actions", on_new=lambda name="Action": MockAction(data_actions._unique_name(name)))

    def _new_object(name, data=None):
        name = data_objects._unique_name(name)
        return MockObject(name, data)

    data_objects = MockCollection("Objects", on_new=_new_object)
    data_objects._auto_mesh = True

    class MockSceneCollection:
        def __init__(self, name="Scene Collection"):
            self.name = name
            self.objects = scene_objects
            self.children = MockCollection("SceneCols")

    scene_collection = MockSceneCollection()

    def _new_collection(name="Collection"):
        cname = data_collections._unique_name(name)
        c = MockSceneCollection(cname)
        c.objects = MockCollection(cname + "_Objects")
        data_collections.link(c)
        scene_collection.children.link(c)
        return c

    data_collections = MockCollection("Collections", on_new=_new_collection)
    data_collections._auto_col = True

    class MockData:
        armatures = data_armatures
        meshes = data_meshes
        actions = data_actions
        objects = data_objects
        collections = data_collections

    class MockViewObjectsProxy:
        @property
        def active(self):
            return scene_objects.active

        @active.setter
        def active(self, ob):
            scene_objects.active = ob

        def link(self, ob):
            return scene_objects.link(ob)

        def unlink(self, ob):
            return scene_objects.unlink(ob)

        def get(self, name, default=None):
            return data_objects.get(name, default)

        def __iter__(self):
            return iter(data_objects)

        def __contains__(self, item):
            return item in data_objects

        def __getitem__(self, key):
            return data_objects[key]

    view_objects_proxy = MockViewObjectsProxy()

    class MockViewLayer:
        objects = view_objects_proxy

        def update(self):
            pass

    class MockScene:
        name = "Scene"
        frame_current = 0
        frame_start = 0
        frame_end = 250
        collection = scene_collection
        objects = view_objects_proxy
        cursor = types.SimpleNamespace(location=mu.Vector((0.0, 0.0, 0.0)))
        layers = [True] + [False] * 19

        def frame_set(self, f):
            self.frame_current = int(f)

        def update(self):
            pass

    class MockContext:
        scene = MockScene()
        view_layer = MockViewLayer()
        collection = scene_collection
        mode = "OBJECT"

        @property
        def active_object(self):
            return scene_objects.active

        @active_object.setter
        def active_object(self, ob):
            scene_objects.active = ob

        @property
        def object(self):
            return scene_objects.active

        @property
        def selected_objects(self):
            return [o for o in data_objects if o.select_get()]

    ctx = MockContext()

    def _sync_armature_bones(ob):
        if ob and isinstance(ob.data, MockArmature):
            for eb in ob.data.edit_bones:
                if eb.name not in ob.data.bones:
                    ob.data.bones.link(MockBone(eb.name, ob.data))
                b = ob.data.bones[eb.name]
                b.parent = ob.data.bones.get(eb.parent.name) if eb.parent else None
                if ob.pose:
                    ob.pose.ensure_bone(eb.name)

    class MockOpsArmature:
        @staticmethod
        def calculate_roll(**kwargs):
            return {"FINISHED"}

        @staticmethod
        def select_all(**kwargs):
            return {"FINISHED"}

    class MockOpsObject:
        @staticmethod
        def mode_set(mode="OBJECT", **kwargs):
            ctx.mode = mode
            _sync_armature_bones(ctx.active_object)
            return {"FINISHED"}

        @staticmethod
        def editmode_toggle(**kwargs):
            if ctx.mode == "EDIT":
                ctx.mode = "OBJECT"
            else:
                ctx.mode = "EDIT"
            _sync_armature_bones(ctx.active_object)
            return {"FINISHED"}

        @staticmethod
        def select_all(action="DESELECT", **kwargs):
            flag = action == "SELECT"
            for o in data_objects:
                o.select_set(flag)
            return {"FINISHED"}

        @staticmethod
        def origin_set(**kwargs):
            return {"FINISHED"}

        @staticmethod
        def make_single_user(**kwargs):
            return {"FINISHED"}

        @staticmethod
        def parent_set(type="OBJECT", keep_transform=False, **kwargs):
            parent = ctx.active_object
            if parent is None:
                return {"CANCELLED"}
            _sync_armature_bones(parent)
            p_bone = ""
            if type == "BONE" and isinstance(parent.data, MockArmature):
                eb_act = parent.data.edit_bones.active
                b_act = parent.data.bones.active
                if eb_act is not None:
                    p_bone = eb_act.name
                elif b_act is not None:
                    p_bone = b_act.name
            for ob in data_objects:
                if ob is not parent and ob.select_get():
                    ob.parent = parent
                    ob.parent_type = type
                    if type == "BONE":
                        ob.parent_bone = p_bone
            return {"FINISHED"}

    class MockOpsPose:
        @staticmethod
        def select_all(**kwargs):
            return {"FINISHED"}

    class MockOps:
        armature = MockOpsArmature()
        object = MockOpsObject()
        pose = MockOpsPose()

    class MockApp:
        version = (3, 6, 0)

    bpy_mod.data = MockData()
    bpy_mod.context = ctx
    bpy_mod.ops = MockOps()
    bpy_mod.app = MockApp()
    bpy_mod.types = types.SimpleNamespace(Object=MockObject, PoseBone=MockPoseBone, Armature=MockArmature)
    return bpy_mod


# ---------------------------------------------------------------------------
# Graph Normalization
# ---------------------------------------------------------------------------
def classify_anatomical_group(part: str, ob_name: str, helicity: str) -> str:
    txt = f"{part} {ob_name}".lower()
    if any(k in txt for k in ("head", "neck", "spine", "costa", "thoracic", "body", "pitch", "yaw", "posture", "jump", "alignment", "tail", "equestrian")):
        return "spine_head"
    is_anterior = any(k in txt for k in ("foreleg", "forelimb", "forewing"))
    if not is_anterior and any(k in txt for k in ("sacrum", "ilium", "hindwing", "hindlimb", "hindleg", "middleleg", "middlewing", "middleankle", "middletarsus", "tarsus", "leg", "thigh", "shin", "ankle", "heel", "foot", "footwork", "lowerbod")):
        return "pelvis_legs"
    # Upper / anterior limbs / center / weapon arms: strip trailing helicity suffix before checking left/right
    ob_stem = re.sub(r"\.(left|right)$", "", ob_name.lower())
    txt_lr = f"{part} {ob_stem}".lower()
    if "right" in txt_lr and "left" not in txt_lr:
        return "right_grip"
    if "left" in txt_lr and "right" not in txt_lr:
        return "left_arm"
    if helicity == "left" and "center" not in txt_lr:
        return "left_arm"
    return "right_grip"


def classify_formula_category(class_name: str, ob_name: str, bones: List[str]) -> str:
    cl = class_name.lower()
    on = ob_name.lower()
    if "guide" in on or "guide" in cl or len(bones) <= 3:
        return "Guide"
    if any(b.startswith("g_") for b in bones) or "wing" in cl or "shoulder" in cl or "scapula" in cl or "hip" in cl or "yaw" in cl or "pitch" in cl:
        return "GimbalWing"
    if "a1b1" in bones and "a2a1" not in bones:
        return "GimbalLimb"
    return "StandardLinkage"


def extract_crank_params(ob, frame_start: int, frame_end: int, rig_meta: Dict[str, Any]) -> Dict[str, Any]:
    kfs: List[Tuple[int, float]] = []
    if ob.pose and "a1b1" in ob.pose.bones:
        pb = ob.pose.bones["a1b1"]
        for f, rot in pb._keyframes:
            kfs.append((int(f), round(math.degrees(rot[2]), 4)))
        if not kfs and ob.animation_data and ob.animation_data.action:
            for fc in ob.animation_data.action.fcurves:
                if 'pose.bones["a1b1"]' in fc.data_path and fc.array_index == 2:
                    for kp in fc.keyframe_points:
                        kfs.append((int(round(kp.co[0])), round(math.degrees(kp.co[1]), 4)))
    # Deduplicate by frame (keep last write per frame)
    by_f: Dict[int, float] = {}
    for f, deg in kfs:
        by_f[f] = deg
    pts = sorted(by_f.items())
    if pts:
        sd = pts[0][1]
        ed = pts[-1][1]
        fs = pts[0][0]
        fe = pts[-1][0]
        mids = [{"frame": f, "angle_deg": d} for f, d in pts[1:-1]]
    else:
        sd = float(rig_meta.get("start") or 0.0)
        ed = float(rig_meta.get("end") or 0.0)
        fs = frame_start
        fe = frame_end
        mids = []
    A = float(rig_meta.get("A") or 1.0)
    P = float(rig_meta.get("P") or 0.0)
    return {
        "A": round(A, 6),
        "P": round(P, 6),
        "P_over_A": round(P / A, 6) if abs(A) > 1e-12 else 0.0,
        "start_deg": round(sd, 4),
        "end_deg": round(ed, 4),
        "delta_deg": round(ed - sd, 4),
        "frame_start": fs,
        "frame_end": fe,
        "mid_keyframes": mids,
    }


def extract_single_phase_mock(py_path: Path, key: str, label: str, model_id: str) -> Dict[str, Any]:
    mu = _make_mock_mathutils()
    mock_bpy = _make_mock_bpy(mu)
    src = py_path.read_text(encoding="utf-8", errors="ignore")

    old_bpy = sys.modules.get("bpy")
    old_mu = sys.modules.get("mathutils")
    sys.modules["bpy"] = mock_bpy
    sys.modules["mathutils"] = mu
    rig_meta: Dict[str, Dict[str, Any]] = {}
    rig_var_hints: Dict[str, str] = {}

    try:
        ns: Dict[str, Any] = {"__name__": "__bfea_extract__", "__file__": str(py_path)}
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(src, str(py_path), "exec"), ns)

            # Hook __init__ on Formula and every Formula subclass defining __init__ (WP2 subclasses often override without super())
            f_cls = ns.get("Formula")
            if isinstance(f_cls, type):
                for cls in list(ns.values()):
                    if isinstance(cls, type) and issubclass(cls, f_cls) and "__init__" in cls.__dict__:
                        orig_init = cls.__dict__["__init__"]

                        def make_wrapper(fn):
                            def wrapped_init(self, *args, **kwargs):
                                before_arms = {ob.name for ob in mock_bpy.data.objects if ob.type == "ARMATURE"}
                                fn(self, *args, **kwargs)
                                after_arms = [ob for ob in mock_bpy.data.objects if ob.type == "ARMATURE" and ob.name not in before_arms]
                                rig_ob = getattr(self, "rig", None)
                                if rig_ob is None and len(after_arms) == 1:
                                    rig_ob = after_arms[0]
                                real_cls = type(self)
                                mro_bases = [c.__name__ for c in real_cls.__mro__[1:] if c is not object]
                                base_cls = mro_bases[0] if mro_bases else "Formula"
                                meta = {
                                    "class_name": real_cls.__name__,
                                    "base_class": base_cls,
                                    "P": getattr(self, "P", 0.0),
                                    "A": getattr(self, "A", 1.0),
                                    "J": getattr(self, "J", 6),
                                    "move": getattr(self, "move", ""),
                                    "part": getattr(self, "part", ""),
                                    "helicity": getattr(self, "helicity", "none"),
                                    "start": getattr(self, "start", 0.0),
                                    "end": getattr(self, "end", 0.0),
                                }
                                targets = []
                                if rig_ob is not None:
                                    targets.append(rig_ob.name)
                                for ob in after_arms:
                                    if ob.name not in targets:
                                        targets.append(ob.name)
                                for tname in targets:
                                    rig_meta[tname] = meta
                            return wrapped_init

                        cls.__init__ = make_wrapper(orig_init)

            if "main" in ns and callable(ns["main"]):
                ns["main"]((0.0, 0.0, 0.0))

        # Capture module-level global variable names holding armature objects or instances with .rig
        for gname, gval in ns.items():
            if hasattr(gval, "type") and getattr(gval, "type", None) == "ARMATURE":
                rig_var_hints.setdefault(gval.name, gname)
            elif hasattr(gval, "rig") and getattr(getattr(gval, "rig", None), "type", None) == "ARMATURE":
                rig_var_hints.setdefault(gval.rig.name, gname)

        frame_start = int(ns.get("frame_start", mock_bpy.context.scene.frame_start or 0))
        frame_end = int(ns.get("frame_end", mock_bpy.context.scene.frame_end or 250))

        link_col_objs = set(mock_bpy.data.collections["link"].objects) if "link" in mock_bpy.data.collections else set()
        arm_obs = [
            ob for ob in mock_bpy.data.objects
            if ob.type == "ARMATURE" and ".link" not in ob.name and ob not in link_col_objs
        ]
        arm_set = set(arm_obs)
        # Include connected EMPTY/MESH alignment helpers (e.g. sacrum_alignment, foot_left_alignment)
        bridge_obs = []
        for ob in mock_bpy.data.objects:
            if ob.type != "ARMATURE" and ".link" not in ob.name:
                has_arm_child = any(c.parent is ob and c in arm_set for c in mock_bpy.data.objects)
                has_arm_cns = any(getattr(cns, "target", None) in arm_set for cns in ob.constraints)
                if has_arm_child or has_arm_cns:
                    bridge_obs.append(ob)
        arm_obs.extend(bridge_obs)
        arm_names = {ob.name for ob in arm_obs}

        nodes: List[Dict[str, Any]] = []
        for ob in arm_obs:
            meta = rig_meta.get(ob.name, {})
            bones = [b.name for b in ob.data.bones] if (ob.type == "ARMATURE" and ob.data) else []
            if not bones and ob.type == "ARMATURE" and ob.data:
                bones = [b.name for b in ob.data.edit_bones]
            # Infer part / move / helicity from ob.name if metadata missing
            parts_dot = ob.name.split(".")
            move = str(meta.get("move") or (parts_dot[0] if len(parts_dot) >= 1 else "move"))
            part = str(meta.get("part") or (parts_dot[1] if len(parts_dot) >= 2 else ob.name))
            helicity = str(meta.get("helicity") or (parts_dot[2] if len(parts_dot) >= 3 else "none"))
            class_name = str(meta.get("class_name") or ("AlignmentHelper" if ob.type != "ARMATURE" else "FormulaRig"))
            base_class = str(meta.get("base_class") or ("Object" if ob.type != "ARMATURE" else "Formula"))
            f_cat = classify_formula_category(class_name, ob.name, bones)
            anat = classify_anatomical_group(part, ob.name, helicity)

            # Internal IKs
            internal_iks = []
            if ob.pose:
                for pb in ob.pose.bones:
                    for cns in pb.constraints:
                        if cns.type == "IK" and cns.target is ob:
                            internal_iks.append(f"{pb.name}->{cns.subtarget}")

            params = extract_crank_params(ob, frame_start, frame_end, meta)
            # Also store object rest location/rot for step diffs (e.g. Baat Jaam Do steps)
            loc = [round(float(x), 4) for x in ob.location]
            rot = [round(math.degrees(float(x)), 3) for x in ob.rotation_euler]
            params["obj_loc"] = loc
            params["obj_rot_deg"] = rot

            nodes.append({
                "id": ob.name,
                "var_name": rig_var_hints.get(ob.name, ob.name),
                "node_kind": "movement_rig",
                "builder_group": anat,
                "anatomical_group": anat,
                "class_name": class_name,
                "base_class": base_class,
                "formula_category": f_cat,
                "is_guide": f_cat == "Guide",
                "build_links": len(bones) >= 8,
                "joint_link_scale_factor": 1.0,
                "move": move,
                "part": part,
                "helicity": helicity,
                "params": params,
                "internal": {
                    "bone_count": len(bones),
                    "bones": bones,
                    "has_crank_a1b1": "a1b1" in bones,
                    "internal_ik_count": len(internal_iks),
                    "internal_iks": internal_iks,
                },
            })

        # Edges
        edges: List[Dict[str, Any]] = []
        edge_counter = 0
        seen_ext = set()

        for ob in arm_obs:
            if ob.parent is not None and ob.parent.name in arm_names:
                edge_counter += 1
                edges.append({
                    "id": f"e{edge_counter}",
                    "edge_kind": "parent_bone",
                    "type": "PARENT_BONE",
                    "name": f"parent:{ob.parent_bone or 'origin'}",
                    "source": ob.parent.name,
                    "target": ob.name,
                    "source_bone": ob.parent_bone or "origin",
                    "target_bone": "origin",
                    "local_offset": [round(float(x), 4) for x in ob.location],
                    "local_rot_deg": [round(math.degrees(float(x)), 3) for x in ob.rotation_euler],
                })

            # PoseBone external constraints
            if ob.pose:
                for pb in ob.pose.bones:
                    for cns in pb.constraints:
                        tgt = cns.target
                        if tgt is not None and tgt is not ob and tgt.name in arm_names:
                            dedup_key = (cns.type, tgt.name, ob.name, cns.subtarget or "", pb.name)
                            if dedup_key in seen_ext:
                                continue
                            seen_ext.add(dedup_key)
                            edge_counter += 1
                            e_obj = {
                                "id": f"e{edge_counter}",
                                "edge_kind": "external_constraint",
                                "type": cns.type,
                                "name": cns.name or cns.type,
                                "source": tgt.name,
                                "target": ob.name,
                                "source_bone": cns.subtarget or "origin",
                                "target_bone": pb.name,
                                "influence": round(float(getattr(cns, "influence", 1.0)), 4),
                            }
                            if cns.pole_target is not None:
                                e_obj["pole_target"] = cns.pole_target.name
                                e_obj["pole_subtarget"] = cns.pole_subtarget or ""
                                e_obj["pole_angle_deg"] = round(math.degrees(float(getattr(cns, "pole_angle", 0.0))), 2)
                            edges.append(e_obj)

            # Object-level constraints (e.g. Baat Jaam Do foot_left / foot_right -> footwork)
            for cns in ob.constraints:
                tgt = cns.target
                if tgt is not None and tgt is not ob and tgt.name in arm_names:
                    dedup_key = (cns.type, tgt.name, ob.name, cns.subtarget or "object", "object")
                    if dedup_key in seen_ext:
                        continue
                    seen_ext.add(dedup_key)
                    edge_counter += 1
                    edges.append({
                        "id": f"e{edge_counter}",
                        "edge_kind": "external_constraint",
                        "type": cns.type,
                        "name": cns.name or cns.type,
                        "source": tgt.name,
                        "target": ob.name,
                        "source_bone": cns.subtarget or "object",
                        "target_bone": "object",
                        "influence": round(float(getattr(cns, "influence", 1.0)), 4),
                    })

        has_parent_in = {e["target"] for e in edges if e["edge_kind"] == "parent_bone"}
        root_ids = sorted([n["id"] for n in nodes if n["id"] not in has_parent_in])

        counts = {
            "total_nodes": len(nodes),
            "movement_rigs": len(nodes),
            "ui_controls": 0,
            "movement_roots": len(root_ids),
            "root_ids": root_ids,
            "parent_bone_edges": sum(1 for e in edges if e["edge_kind"] == "parent_bone"),
            "external_constraint_edges": sum(1 for e in edges if e["edge_kind"] == "external_constraint"),
            "ui_driver_edges": 0,
            "mid_keyframe_rigs": sum(1 for n in nodes if len(n["params"]["mid_keyframes"]) > 0),
            "guide_rigs": sum(1 for n in nodes if n["is_guide"]),
        }

        return {
            "key": key,
            "label": label,
            "model_id": model_id,
            "frame_start": frame_start,
            "frame_end": frame_end,
            "nodes": nodes,
            "edges": edges,
            "counts": counts,
        }
    finally:
        if old_bpy is not None:
            sys.modules["bpy"] = old_bpy
        else:
            sys.modules.pop("bpy", None)
        if old_mu is not None:
            sys.modules["mathutils"] = old_mu
        else:
            sys.modules.pop("mathutils", None)


def _node_constraint_sig(phase: Dict[str, Any], nid: str) -> List[Tuple[str, str, str, str, str]]:
    sigs = []
    for e in phase["edges"]:
        if e["edge_kind"] == "external_constraint" and (e["source"] == nid or e["target"] == nid):
            sigs.append((e["type"], e["source"], e["target"], e["source_bone"], e["target_bone"]))
    return sorted(sigs)


def compute_multiphase_diffs(phases: Dict[str, Dict[str, Any]], ref_key: str) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Any]]:
    """Compute per-phase diffs vs ref_key + aggregated phase_diff across all phases."""
    ref = phases[ref_key]
    ref_nodes = {n["id"]: n for n in ref["nodes"]}
    per_phase: Dict[str, Dict[str, Any]] = {}
    agg_nodes: Dict[str, Dict[str, Any]] = {}
    agg_changed = set()

    for pk, ph in phases.items():
        pnodes = {n["id"]: n for n in ph["nodes"]}
        diff_map: Dict[str, Any] = {}
        all_ids = sorted(set(ref_nodes.keys()) | set(pnodes.keys()))
        for nid in all_ids:
            rn = ref_nodes.get(nid)
            pn = pnodes.get(nid)
            tags = []
            if rn is None or pn is None:
                tags.append("topology-change")
            else:
                rp, pp = rn["params"], pn["params"]
                if abs(pp["start_deg"] - rp["start_deg"]) > 1e-4:
                    tags.append("start-shift")
                if abs(pp["delta_deg"] - rp["delta_deg"]) > 1e-4 or abs(pp["end_deg"] - rp["end_deg"]) > 1e-4:
                    tags.append("span-change")
                if pp.get("mid_keyframes") != rp.get("mid_keyframes"):
                    tags.append("mid-keyframe")
                rloc = rp.get("obj_loc") or [0, 0, 0]
                ploc = pp.get("obj_loc") or [0, 0, 0]
                if any(abs(a - b) > 1e-3 for a, b in zip(rloc, ploc)):
                    tags.append("pos-shift")
                rrot = rp.get("obj_rot_deg") or [0, 0, 0]
                prot = pp.get("obj_rot_deg") or [0, 0, 0]
                if any(abs(a - b) > 1e-2 for a, b in zip(rrot, prot)):
                    tags.append("rot-shift")
                if _node_constraint_sig(ref, nid) != _node_constraint_sig(ph, nid):
                    tags.append("constraint-change")
            changed = len(tags) > 0
            diff_map[nid] = {"changed": changed, "summary_tags": tags}
            if changed:
                agg_changed.add(nid)
                prev = agg_nodes.get(nid, {"changed": True, "summary_tags": []})
                merged = sorted(set(prev["summary_tags"]) | set(tags))
                agg_nodes[nid] = {"changed": True, "summary_tags": merged}
            elif nid not in agg_nodes:
                agg_nodes[nid] = {"changed": False, "summary_tags": []}
        per_phase[pk] = diff_map

    summary = {
        "changed_node_count": len(agg_changed),
        "changed_node_ids": sorted(agg_changed),
        "nodes": agg_nodes,
    }
    return per_phase, summary


def compact_generic_model(ir: Dict[str, Any]) -> Dict[str, Any]:
    """Deduplicate bone sets into compact generic_v1 bootstrap format."""
    bone_sets: Dict[str, List[str]] = {}
    bone_lookup: Dict[Tuple[str, ...], str] = {}

    def _bkey(bones: List[str]) -> str:
        t = tuple(bones)
        if t not in bone_lookup:
            k = f"bs{len(bone_lookup)}"
            bone_lookup[t] = k
            bone_sets[k] = list(bones)
        return bone_lookup[t]

    comp_phases = {}
    for pk, ph in ir["phases"].items():
        cnodes = []
        for n in ph["nodes"]:
            p = n["params"]
            cnodes.append([
                n["id"],
                n["var_name"],
                n["builder_group"],
                n["anatomical_group"],
                n["class_name"],
                n["base_class"],
                n["formula_category"],
                1 if n["is_guide"] else 0,
                1 if n["build_links"] else 0,
                n["joint_link_scale_factor"],
                n["move"],
                n["part"],
                n["helicity"],
                p["A"],
                p["P"],
                p["start_deg"],
                p["end_deg"],
                [[m["frame"], m["angle_deg"]] for m in p["mid_keyframes"]],
                p.get("obj_loc", [0, 0, 0]),
                p.get("obj_rot_deg", [0, 0, 0]),
                _bkey(n["internal"]["bones"]),
                n["internal"]["internal_iks"],
            ])
        cedges = []
        for e in ph["edges"]:
            if e["edge_kind"] == "parent_bone":
                cedges.append(["p", e["id"], e["source"], e["target"], e["source_bone"], e["local_offset"], e["local_rot_deg"]])
            else:
                cedges.append([
                    "e", e["id"], e["type"], e["name"], e["source"], e["target"],
                    e["source_bone"], e["target_bone"], e["influence"],
                    e.get("pole_target"), e.get("pole_subtarget"), e.get("pole_angle_deg"),
                ])
        comp_phases[pk] = {
            "key": ph["key"],
            "label": ph["label"],
            "model_id": ph["model_id"],
            "frame_start": ph["frame_start"],
            "frame_end": ph["frame_end"],
            "root_ids": ph["counts"]["root_ids"],
            "nodes": cnodes,
            "edges": cedges,
        }

    return {
        "format": "generic_v1",
        "id": ir["id"],
        "model_family": ir["model_family"],
        "default_phase": ir["default_phase"],
        "phase_order": ir["phase_order"],
        "bone_sets": bone_sets,
        "phases": comp_phases,
        "phase_diff": ir["phase_diff"],
        "phase_diffs": ir["phase_diffs"],
    }


def _apply_id_normalizations(phase: Dict[str, Any], patterns: Optional[List[Tuple[str, str]]]) -> None:
    if not patterns:
        return

    def _remap(val: str) -> str:
        out = val
        for pat, repl in patterns:
            out = re.sub(pat, repl, out)
        return out

    id_map: Dict[str, str] = {}
    for n in phase["nodes"]:
        old = n["id"]
        new = _remap(old)
        id_map[old] = new
        n["id"] = new
        if n.get("parent_id"):
            n["parent_id"] = id_map.get(n["parent_id"], _remap(n["parent_id"]))
    for e in phase["edges"]:
        e["source"] = id_map.get(e["source"], _remap(e["source"]))
        e["target"] = id_map.get(e["target"], _remap(e["target"]))
        if e.get("pole_target"):
            e["pole_target"] = id_map.get(e["pole_target"], _remap(e["pole_target"]))
    phase["counts"]["root_ids"] = [id_map.get(r, _remap(r)) for r in phase["counts"]["root_ids"]]


def _extract_model_specs(
    specs: List[Dict[str, Any]],
    data_dir: Path,
    wp_label: str,
) -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Dict[str, int]]]:
    """Extract a list of model specs and write individual JSON IRs to data_dir."""
    full_models: Dict[str, Any] = {}
    compact_models: Dict[str, Any] = {}
    meta_counts: Dict[str, Dict[str, int]] = {}

    for spec in specs:
        mid = spec["id"]
        patterns = spec.get("normalize_id_patterns")
        phases: Dict[str, Dict[str, Any]] = {}
        phase_order: List[str] = []
        for pspec in spec["phases"]:
            pk = pspec["key"]
            phase_order.append(pk)
            ph = extract_single_phase_mock(pspec["path"], pk, pspec["label"], pspec["model_id"])
            _apply_id_normalizations(ph, patterns)
            phases[pk] = ph

        per_phase_diff, agg_diff = compute_multiphase_diffs(phases, spec["default_phase"])
        ir = {
            "schema": "bfea_graph_v1",
            "project": "BIOSOPHIA / BFEA Voluntary Movement Models",
            "id": mid,
            "model_family": spec["family"],
            "default_phase": spec["default_phase"],
            "phase_order": phase_order,
            "phases": phases,
            "phase_diff": agg_diff,
            "phase_diffs": per_phase_diff,
        }
        out_path = data_dir / f"{spec['slug']}.json"
        out_path.write_text(json.dumps(ir, ensure_ascii=False, indent=2), encoding="utf-8")

        def_ph = phases[spec["default_phase"]]
        meta_counts[mid] = {
            "node_count": def_ph["counts"]["movement_rigs"],
            "constraint_count": def_ph["counts"]["external_constraint_edges"],
            "phase_count": len(phase_order),
        }
        full_models[mid] = ir
        compact_models[mid] = compact_generic_model(ir)
        print(
            f"[OK] {wp_label} {mid:8s} ({len(phase_order)} phase(s)) -> {out_path.name} "
            f"[nodes={meta_counts[mid]['node_count']}, ext={meta_counts[mid]['constraint_count']}, diff={agg_diff['changed_node_count']}]"
        )

    return full_models, compact_models, meta_counts


def extract_wp2_models(data_dir: Path) -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Dict[str, int]]]:
    """Extract all 10 WP2 latest model families and write individual JSON IRs to data_dir."""
    return _extract_model_specs(WP2_MODEL_SPECS, data_dir, "WP2")


def extract_wp3_models(data_dir: Path) -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Dict[str, int]]]:
    """Extract all 3 WP3 Integrated model families and write individual JSON IRs to data_dir."""
    return _extract_model_specs(WP3_MODEL_SPECS, data_dir, "WP3")


def extract_wp9_models(data_dir: Path) -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Dict[str, int]]]:
    """Extract all 3 WP9 divine-flight model families and write individual JSON IRs to data_dir."""
    return _extract_model_specs(WP9_MODEL_SPECS, data_dir, "WP9")


if __name__ == "__main__":
    out_dir = Path("/home/WORKS/VARIPON/BFEA_Viewer/data")
    out_dir.mkdir(parents=True, exist_ok=True)
    extract_wp2_models(out_dir)
    extract_wp3_models(out_dir)
    extract_wp9_models(out_dir)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BFEA Holistic & Model Graph IR Extractor & Bundler
(bfea_catalog_v1 / bfea_graph_v1 / bfea_formula_v1)

Parses integrated BFEA Blender Python scripts statically via Python AST (without
requiring Blender/bpy) and generates:
  1. catalog.json               -- master registry of Pinned Formulas, Work Plans, and Models (en / fr / zh-Hant)
  2. data/driver_shot.json      -- bfea_graph_v1 IR for Task 2.10.1.3 Driver Shot (Downswing & Backswing)
  3. data/formula_canonical.json-- bfea_formula_v1 exact math for Canonical Formula (J=6)
  4. data/formula_octagonal.json-- bfea_formula_v1 exact math for Octagonal Full Formula / Karman Twin-Vortex (J=20)
  5. index.html                 -- self-contained entry point bundled from viewer_template.html
"""

import ast
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

VIEWER_DIR = Path("/home/WORKS/VARIPON") / "BFEA_Viewer"
if str(VIEWER_DIR) not in sys.path:
    sys.path.insert(0, str(VIEWER_DIR))
from build_documents import build_documents
from extract_wp_models import extract_wp2_models, extract_wp3_models, extract_wp9_models
from i18n_hi import inject_catalog_hi, inject_formula_hi
from i18n_ar import inject_catalog_ar, inject_formula_ar


BASE_DIR = Path("/home/WORKS/VARIPON")
DRIVER_SHOT_DIR = BASE_DIR / "HOMOSAPIENS" / "Swinging" / "DriverShot"
VIEWER_DIR = BASE_DIR / "BFEA_Viewer"
DATA_DIR = VIEWER_DIR / "data"

PHASES_CONFIG = [
    {
        "key": "downswing",
        "label": "Downswing",
        "model_id": "2.10.1.3.1",
        "title": "Integrated - Swinging : Driver shot - Downswing",
        "path": DRIVER_SHOT_DIR / "2 10 1 3 1  Integrated - Swinging : Driver shot - Downswing.py",
    },
    {
        "key": "backswing",
        "label": "Backswing",
        "model_id": "2.10.1.3.2",
        "title": "Integrated - Swinging : Driver shot - Backswing",
        "path": DRIVER_SHOT_DIR / "2 10 1 3 2  Integrated - Swinging : Driver shot - Backswing.py",
    },
]

BUILDER_FUNCTIONS = [
    "hands",
    "wrists",
    "arms",
    "forewings",
    "head",
    "neck",
    "shoulder",
    "costa",
    "heels",
    "foots",
    "legs",
    "hindwings",
    "ilium",
    "spine",
    "posture",
    "sacrum",
]

# Known 11-character YouTube video IDs from playlist PLDDbMnZXrLrlsyuxuatHk04Xc1Id449Lv
YOUTUBE_IDS: Dict[str, str] = {
    # Foundations, Pinned Formulas & WebGL Lab
    "introduction": "ceEhPnQwGcc",
    "formula-canonical": "38E8JKCXHag",
    "formula-octagonal": "1BXL2sa3kuk",
    "formula-divine": "GzYZXYPRflk",
    "formula-diamond": "Sm3YHjhPVqY",
    "webgl-lab": "GMsa5WWRcyc",
    # WP1
    "1.1": "MkbKmUHhd0w",
    "1.2": "qDebvB-YLTk",
    # WP2
    "2.1.2.9": "BebA3FtHX4Y",
    "2.1.3": "jOc3cS7sWYo",
    "2.2": "g-S3nkj0Js0",
    "2.3": "SQf8lzkgP74",
    "2.4": "CqQtPgtEOs4",
    "2.5": "f9hs7KoX0Z4",
    "2.6": "mExIjo3UznU",
    "2.6.1": "mExIjo3UznU",
    "2.7": "sW2QMhW7020",
    "2.7.1.33": "sW2QMhW7020",
    "2.8": "YOd-Ozl0Fzo",
    "2.8.1": "YOd-Ozl0Fzo",
    "2.9": "jh1PMx95Jl0",
    "2.9.1": "1Jr6qbJEo1w",
    "2.9.2": "x-7dJYmCggc",
    "2.9.3": "shGIZr9FbuM",
    "2.9.4.53": "jh1PMx95Jl0",
    "2.10.1.3": "j9Nkq-tBp08",
    "2.10.2": "6MEHgF5ldGc",
    "2.10.2.2": "6MEHgF5ldGc",
    # WP3
    "3.1": "RWz2Q8_Ds4o",
    "3.2": "12RKKF5AhyM",
    "3.3": "FvsQtLq0e5Q",
    "3.4": "NFVMZN7TRkw",
    # WP4 & WP5
    "4.1": "hUXYbH6TARc",
    "5.1": "TfF80Kv_meg",
    # WP6
    "6.1": "38E8JKCXHag",
    "6.1a": "GzYZXYPRflk",
    "6.2": "1BXL2sa3kuk",
    "6.3": "Sm3YHjhPVqY",
    "6.4": "Mmi4DTDy0a8",
    "6.5": "Sm3YHjhPVqY",
    # WP7
    "7.1": "L4FcjRzYSHE",
    # WP8
    "8.1": "20mkHALqTqw",
    "8.2": "xNbaHOJ7GGk",
    "8.3": "Q9B3eKy0y-M",
    "8.4": "nrH_E0OHdak",
    "8.5": "nrH_E0OHdak",
    "8.6": "VqqeqLJmahY",
    "8.7": "AgEUlFF1GiU",
    # WP9
    "9.1": "p5JP6NwOX5Q",
    "9.2": "iqDwqHi8FvE",
    "9.3": "ZfgGjmk9E_4",
    "9.4": "YhnCr8MqOSs",
    "9.5": "DuAY_h-MT6g",
    "9.6": "aJlQAFBQN0M",
    # WP10
    "10.1": "37b6hytSn8E",
    "10.2": "1r7zOWraMCg",
}


def detect_py_copyright_years() -> Dict[str, str]:
    """Scan local BFEA .py script headers for `# Copyright (c) YYYY` years (latest revision per task)."""
    found: Dict[str, int] = {}

    def _record(tid: str, year: int) -> None:
        if tid not in found or year > found[tid]:
            found[tid] = year

    scan_dirs = [
        BASE_DIR / "HOMOSAPIENS" / "Swinging" / "DriverShot",
        BASE_DIR / "Work-Plan-2-humans",
        BASE_DIR / "Work-Plan-3-multi-legs",
        BASE_DIR / "Work-Plan-9-divine-flight",
    ]
    task_prefixes = ("2.10.2", "2.1.3", "2.6", "2.7", "2.8", "2.9", "3.1", "3.3", "3.4", "9.1", "9.2", "9.4")

    for sdir in scan_dirs:
        if not sdir.exists():
            continue
        for py_path in sorted(sdir.rglob("*.py")):
            try:
                head = "\n".join(py_path.read_text(encoding="utf-8", errors="ignore").splitlines()[:25])
            except Exception:
                continue
            m_cpy = re.search(r"Copyright\s*\(c\)\s*([0-9]{4}(?:\s*[-–,]\s*[0-9]{4})*)", head, re.I)
            if not m_cpy:
                continue
            yr = max(int(y) for y in re.findall(r"[0-9]{4}", m_cpy.group(1)))
            fname = py_path.name
            if "2 10 1 3 " in fname:
                _record("2.10.1.3", yr)
                continue
            for tid in task_prefixes:
                if re.search(rf"(?:Task\s*|\+| ){re.escape(tid)}(?:[.\s+]|$)", fname):
                    _record(tid, yr)

    formula_py = BASE_DIR / "Formula_updated.py"
    if formula_py.exists():
        head = "\n".join(formula_py.read_text(encoding="utf-8", errors="ignore").splitlines()[:25])
        m_cpy = re.search(r"Copyright\s*\(c\)\s*([0-9]{4}(?:\s*[-–,]\s*[0-9]{4})*)", head, re.I)
        if m_cpy:
            _record("6.1", max(int(y) for y in re.findall(r"[0-9]{4}", m_cpy.group(1))))

    return {k: str(v) for k, v in found.items()}


def _round_num(val: float, digits: int = 6) -> float:
    return round(float(val), digits)


def _get_call_name(func_node: ast.AST) -> str:
    if isinstance(func_node, ast.Name):
        return func_node.id
    if isinstance(func_node, ast.Attribute):
        parts = []
        cur = func_node
        while isinstance(cur, ast.Attribute):
            parts.append(cur.attr)
            cur = cur.value
        if isinstance(cur, ast.Name):
            parts.append(cur.id)
        return ".".join(reversed(parts))
    return ""


def safe_eval_ast(node: ast.AST, env: Dict[str, Any]) -> Any:
    """Safely evaluate arithmetic, mathutils.Euler, math.radians, tuples, lists, and env lookups."""
    if isinstance(node, ast.Constant):
        return node.value

    if isinstance(node, ast.Name):
        if node.id in env:
            return env[node.id]
        if node.id == "True":
            return True
        if node.id == "False":
            return False
        if node.id == "None":
            return None
        raise KeyError(f"Unknown identifier in AST eval: {node.id}")

    if isinstance(node, ast.UnaryOp):
        operand = safe_eval_ast(node.operand, env)
        if isinstance(node.op, ast.UAdd):
            return +operand
        if isinstance(node.op, ast.USub):
            return -operand
        if isinstance(node.op, ast.Not):
            return not operand

    if isinstance(node, ast.BinOp):
        left = safe_eval_ast(node.left, env)
        right = safe_eval_ast(node.right, env)
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            return left / right
        if isinstance(node.op, ast.FloorDiv):
            return left // right
        if isinstance(node.op, ast.Pow):
            return left ** right

    if isinstance(node, ast.Tuple):
        return tuple(safe_eval_ast(e, env) for e in node.elts)

    if isinstance(node, ast.List):
        return [safe_eval_ast(e, env) for e in node.elts]

    if isinstance(node, ast.Attribute):
        val = safe_eval_ast(node.value, env)
        if isinstance(val, dict) and "__rig_var__" in val:
            return {"__rig_attr__": node.attr, "var": val["__rig_var__"], "rig_id": val.get("rig_id")}
        raise ValueError(f"Unsupported attribute access: {ast.dump(node)}")

    if isinstance(node, ast.Call):
        func_name = _get_call_name(node.func)
        if func_name in ("math.radians", "radians"):
            arg = safe_eval_ast(node.args[0], env)
            return {"__deg__": _round_num(arg, 4)}
        if func_name in ("mathutils.Euler", "Euler"):
            vec = safe_eval_ast(node.args[0], env)
            deg_vals = []
            for item in vec:
                if isinstance(item, dict) and "__deg__" in item:
                    deg_vals.append(item["__deg__"])
                else:
                    deg_vals.append(_round_num(math.degrees(float(item)), 4))
            order = safe_eval_ast(node.args[1], env) if len(node.args) > 1 else "XYZ"
            return {"__euler_deg__": deg_vals, "order": order}
        if func_name in ("mathutils.Vector", "Vector"):
            vec = safe_eval_ast(node.args[0], env)
            return [round(float(x), 6) for x in vec]
        if func_name == "sqrt":
            return math.sqrt(float(safe_eval_ast(node.args[0], env)))

    raise ValueError(f"Unsupported AST expression: {ast.unparse(node)}")


def infer_anatomical_group(part: str, helicity: str, builder_group: str) -> str:
    p = part.lower()
    if p in ("posture-center", "spine", "costa", "sacrum", "ilium-center"):
        return "trunk"
    if p in ("head", "neck"):
        return "head_neck"
    if p in ("right-shoulder", "forewing-center", "center-arm", "right-arm", "wrist-left", "wrist-right"):
        return "right_arm_grip"
    if p in ("left-shoulder", "left-shoulder-right", "left-arm", "left-shoulder-guide"):
        return "left_arm"
    if builder_group == "hands":
        return "hand_left" if helicity == "left" else "hand_right"
    if p in ("ilium-left", "ilium-left-guide", "hindwing-left", "leg-left"):
        return "pelvis_legs_left"
    if p in ("ilium-right", "hindwing-right", "leg-right"):
        return "pelvis_legs_right"
    if p in ("foot-left", "heel-left"):
        return "foot_left"
    if p in ("foot-right", "heel-right"):
        return "foot_right"
    return builder_group


def extract_class_metadata(tree: ast.Module, source_text: str) -> Dict[str, Dict[str, Any]]:
    """Extract per-class Formula subclass metadata, internal bones, internal IKs, and setParent bone map."""
    classes_meta: Dict[str, Dict[str, Any]] = {}

    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        if node.name in ("Formula", "ParentConnector"):
            continue

        bases = [ast.unparse(b) for b in node.bases]
        base_class = bases[0] if bases else "Formula"

        scale_factor = 1.0
        for item in node.body:
            if isinstance(item, ast.Assign):
                for tgt in item.targets:
                    if isinstance(tgt, ast.Name) and tgt.id == "JOINT_LINK_SCALE_FACTOR":
                        try:
                            scale_factor = float(safe_eval_ast(item.value, {}))
                        except Exception:
                            pass

        init_fn = next((m for m in node.body if isinstance(m, ast.FunctionDef) and m.name == "__init__"), None)
        construct_fn = next((m for m in node.body if isinstance(m, ast.FunctionDef) and m.name == "constructMovement"), None)
        set_parent_fn = next((m for m in node.body if isinstance(m, ast.FunctionDef) and m.name == "setParent"), None)

        build_links = True
        if init_fn is not None:
            init_src = ast.get_source_segment(source_text, init_fn) or ""
            if "'build_links'] = False" in init_src or '"build_links"] = False' in init_src or "build_links = False" in init_src:
                build_links = False
        is_guide = ("guide" in node.name.lower()) or (not build_links)

        internal_bones: List[str] = []
        internal_iks: List[Dict[str, Any]] = []
        if construct_fn is not None:
            construct_src = ast.get_source_segment(source_text, construct_fn) or ""
            internal_bones = re.findall(r"edit_bones\.new\(['\"]([^'\"]+)['\"]\)", construct_src)

            cur_ik: Optional[Dict[str, Any]] = None

            def _scan_ik_stmts(stmts: List[ast.stmt]) -> None:
                nonlocal cur_ik
                for st in stmts:
                    st_src = ast.get_source_segment(source_text, st) or ""
                    if isinstance(st, ast.Assign) and len(st.targets) == 1:
                        m_new = re.search(
                            r"pose\.bones\[['\"]([^'\"]+)['\"]\]\.constraints\.new\(['\"]([^'\"]+)['\"]\)",
                            st_src,
                        )
                        if m_new:
                            if cur_ik is not None:
                                internal_iks.append(cur_ik)
                            cur_ik = {
                                "owner_bone": m_new.group(1),
                                "type": m_new.group(2),
                                "subtarget_bone": None,
                                "chain_count": 2,
                            }
                            continue
                        if cur_ik is not None and isinstance(st.targets[0], ast.Attribute):
                            attr = st.targets[0].attr
                            if attr == "subtarget":
                                try:
                                    cur_ik["subtarget_bone"] = safe_eval_ast(st.value, {})
                                except Exception:
                                    pass
                            elif attr == "chain_count":
                                try:
                                    cur_ik["chain_count"] = int(safe_eval_ast(st.value, {}))
                                except Exception:
                                    pass
                    elif isinstance(st, ast.For):
                        _scan_ik_stmts(st.body)

            _scan_ik_stmts(construct_fn.body)
            if cur_ik is not None:
                internal_iks.append(cur_ik)

        if "g_0.y" in internal_bones:
            formula_category = "GimbalWing"
        elif "o1w1" in internal_bones:
            formula_category = "GimbalLimb"
        elif is_guide:
            formula_category = "Guide"
        else:
            formula_category = "StandardLinkage"

        set_parent_map: List[Dict[str, str]] = []
        if set_parent_fn is not None:
            cur_bone = None
            for stmt in set_parent_fn.body:
                stmt_src = ast.get_source_segment(source_text, stmt) or ""
                m_bone = re.search(r"parent_bone\s*=\s*['\"]([^'\"]+)['\"]", stmt_src)
                if m_bone:
                    cur_bone = m_bone.group(1)
                m_disc = re.search(r"\b(disciple\d*)\.rig\.select_set", stmt_src)
                if m_disc and cur_bone:
                    set_parent_map.append({"param_name": m_disc.group(1), "parent_bone": cur_bone})

        classes_meta[node.name] = {
            "class_name": node.name,
            "base_class": base_class,
            "joint_link_scale_factor": scale_factor,
            "build_links": build_links,
            "is_guide": is_guide,
            "formula_category": formula_category,
            "has_crank_a1b1": "a1b1" in internal_bones,
            "internal_bones": internal_bones,
            "internal_iks": internal_iks,
            "set_parent_map": set_parent_map,
        }

    return classes_meta


def parse_phase_file(phase_cfg: Dict[str, Any]) -> Dict[str, Any]:
    """Parse one DriverShot integrated .py file into a bfea_graph_v1 phase object."""
    path: Path = phase_cfg["path"]
    source_text = path.read_text(encoding="utf-8", errors="ignore")
    tree = ast.parse(source_text, filename=str(path))

    classes_meta = extract_class_metadata(tree, source_text)

    frame_start = 0
    frame_end = 491
    main_fn = next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main"), None)
    if main_fn is not None:
        for stmt in main_fn.body:
            if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
                if stmt.targets[0].id == "frame_start":
                    frame_start = int(safe_eval_ast(stmt.value, {}))
                elif stmt.targets[0].id == "frame_end":
                    frame_end = int(safe_eval_ast(stmt.value, {}))

    nodes: List[Dict[str, Any]] = []
    node_by_id: Dict[str, Dict[str, Any]] = {}
    node_by_var: Dict[str, Dict[str, Any]] = {}
    edges: List[Dict[str, Any]] = []
    edge_seq = 0

    def next_edge_id(prefix: str) -> str:
        nonlocal edge_seq
        edge_seq += 1
        return f"{prefix}_{edge_seq:03d}"

    fn_map = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    for bname in BUILDER_FUNCTIONS:
        fn = fn_map.get(bname)
        if fn is None:
            continue

        env: Dict[str, Any] = {}
        for vname, n_obj in node_by_var.items():
            env[vname] = {"__rig_var__": vname, "rig_id": n_obj["id"]}

        for stmt in fn.body:
            if isinstance(stmt, ast.Global):
                for gname in stmt.names:
                    if gname in node_by_var:
                        env[gname] = {"__rig_var__": gname, "rig_id": node_by_var[gname]["id"]}
                continue

            if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
                var_name = stmt.targets[0].id
                val_node = stmt.value
                if isinstance(val_node, ast.Call) and isinstance(val_node.func, ast.Name) and val_node.func.id in classes_meta:
                    cls_name = val_node.func.id
                    cmeta = classes_meta[cls_name]
                    args_eval = [safe_eval_ast(a, env) for a in val_node.args]
                    P_val, A_val, move_val, part_val, helicity_val, start_val, end_val = args_eval[:7]

                    rig_id = f"{move_val}.{part_val}.{helicity_val}"
                    a_num = _round_num(A_val, 6)
                    p_num = _round_num(P_val, 6)
                    p_over_a = _round_num(p_num / a_num, 6) if abs(a_num) > 1e-12 else 0.0
                    start_deg = _round_num(start_val, 4)
                    end_deg = _round_num(end_val, 4)
                    delta_deg = _round_num(end_deg - start_deg, 4)

                    node_obj = {
                        "id": rig_id,
                        "var_name": var_name,
                        "node_kind": "movement_rig",
                        "builder_group": bname,
                        "anatomical_group": infer_anatomical_group(part_val, helicity_val, bname),
                        "class_name": cls_name,
                        "base_class": cmeta["base_class"],
                        "formula_category": cmeta["formula_category"],
                        "is_guide": cmeta["is_guide"],
                        "build_links": cmeta["build_links"],
                        "joint_link_scale_factor": cmeta["joint_link_scale_factor"],
                        "move": move_val,
                        "part": part_val,
                        "helicity": helicity_val,
                        "params": {
                            "A": a_num,
                            "P": p_num,
                            "P_over_A": p_over_a,
                            "start_deg": start_deg,
                            "end_deg": end_deg,
                            "delta_deg": delta_deg,
                            "frame_start": frame_start,
                            "frame_end": frame_end,
                            "mid_keyframes": [],
                        },
                        "internal": {
                            "bone_count": len(cmeta["internal_bones"]),
                            "bones": cmeta["internal_bones"],
                            "has_crank_a1b1": cmeta["has_crank_a1b1"],
                            "internal_ik_count": len(cmeta["internal_iks"]),
                            "internal_iks": cmeta["internal_iks"],
                        },
                    }
                    nodes.append(node_obj)
                    node_by_id[rig_id] = node_obj
                    node_by_var[var_name] = node_obj
                    env[var_name] = {"__rig_var__": var_name, "rig_id": rig_id}

                    extra_args = args_eval[7:]
                    sp_map = cmeta["set_parent_map"]
                    if extra_args:
                        assert len(extra_args) % 3 == 0, f"Unexpected extra arg count in {cls_name}: {len(extra_args)}"
                        num_children = len(extra_args) // 3
                        assert len(sp_map) == num_children, (
                            f"setParent mismatch in {cls_name}: sp_map={len(sp_map)} vs children={num_children}"
                        )
                        for idx in range(num_children):
                            c_loc = extra_args[idx * 3]
                            c_rot = extra_args[idx * 3 + 1]
                            c_ref = extra_args[idx * 3 + 2]
                            child_id = c_ref["rig_id"]
                            parent_bone = sp_map[idx]["parent_bone"]
                            rot_deg = c_rot["__euler_deg__"] if isinstance(c_rot, dict) and "__euler_deg__" in c_rot else c_rot
                            loc_vec = [round(float(x), 6) for x in c_loc]
                            edges.append(
                                {
                                    "id": next_edge_id("parent"),
                                    "edge_kind": "parent_bone",
                                    "type": "PARENT_BONE",
                                    "name": f"parent:{parent_bone}",
                                    "source": rig_id,
                                    "target": child_id,
                                    "source_bone": parent_bone,
                                    "target_bone": "origin",
                                    "local_offset": loc_vec,
                                    "local_rot_deg": rot_deg,
                                }
                            )
                else:
                    try:
                        env[var_name] = safe_eval_ast(val_node, env)
                    except Exception:
                        pass

            elif isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
                call = stmt.value
                if isinstance(call.func, ast.Name) and call.func.id == "apply_mid_keyframes":
                    rig_ref = safe_eval_ast(call.args[0], env)
                    mid_list = safe_eval_ast(call.args[1], env)
                    rig_id = rig_ref["rig_id"]
                    n_obj = node_by_id[rig_id]
                    n_obj["params"]["mid_keyframes"] = [
                        {"frame": _round_num(f_v, 4), "angle_deg": _round_num(a_v, 4)}
                        for f_v, a_v in mid_list
                    ]

    cns_fn = fn_map.get("connect_external_constraints")
    if cns_fn is not None:
        cns_env: Dict[str, Any] = {v: {"__rig_var__": v, "rig_id": n["id"]} for v, n in node_by_var.items()}
        cur_cns: Optional[Dict[str, Any]] = None

        for stmt in cns_fn.body:
            if isinstance(stmt, ast.Global):
                continue
            if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
                tgt = stmt.targets[0]
                if isinstance(tgt, ast.Name) and tgt.id == "cns" and isinstance(stmt.value, ast.Call):
                    if cur_cns is not None:
                        edges.append(cur_cns)
                    stmt_src = ast.get_source_segment(source_text, stmt) or ""
                    m_cns = re.search(
                        r"(\w+)\.rig\.pose\.bones\[['\"]([^'\"]+)['\"]\]\.constraints\.new\(['\"]([^'\"]+)['\"]\)",
                        stmt_src,
                    )
                    if not m_cns:
                        raise ValueError(f"Unrecognized constraint.new statement: {stmt_src}")
                    owner_var, owner_bone, cns_type = m_cns.groups()
                    owner_rig_id = node_by_var[owner_var]["id"]
                    cur_cns = {
                        "id": next_edge_id("ext"),
                        "edge_kind": "external_constraint",
                        "type": cns_type,
                        "name": cns_type,
                        "source": owner_rig_id,
                        "target": None,
                        "source_bone": owner_bone,
                        "target_bone": None,
                        "influence": 1.0,
                    }
                elif cur_cns is not None and isinstance(tgt, ast.Attribute) and isinstance(tgt.value, ast.Name) and tgt.value.id == "cns":
                    attr = tgt.attr
                    val = safe_eval_ast(stmt.value, cns_env)
                    if attr == "name":
                        cur_cns["name"] = str(val)
                    elif attr == "target":
                        cur_cns["target"] = val["rig_id"] if isinstance(val, dict) and "rig_id" in val else str(val)
                    elif attr == "subtarget":
                        cur_cns["target_bone"] = str(val)
                    elif attr == "influence":
                        cur_cns["influence"] = _round_num(val, 4)
                    elif attr == "head_tail":
                        cur_cns["head_tail"] = _round_num(val, 4)
                    elif attr == "chain_count":
                        cur_cns["chain_count"] = int(val)
                    elif attr == "iterations":
                        cur_cns["iterations"] = int(val)
                    elif attr == "use_stretch":
                        cur_cns["use_stretch"] = bool(val)
                    elif attr == "track_axis":
                        cur_cns["track_axis"] = str(val)
                    elif attr == "up_axis":
                        cur_cns["up_axis"] = str(val)
                    elif attr == "pole_target":
                        cur_cns["pole_target"] = val["rig_id"] if isinstance(val, dict) and "rig_id" in val else str(val)
                    elif attr == "pole_subtarget":
                        cur_cns["pole_subtarget"] = str(val)
                    elif attr == "pole_angle":
                        cur_cns["pole_angle_deg"] = val["__deg__"] if isinstance(val, dict) and "__deg__" in val else _round_num(math.degrees(val), 4)
                    elif attr in ("target_space", "owner_space"):
                        cur_cns[attr] = str(val)

        if cur_cns is not None:
            edges.append(cur_cns)

    ui_specs_val: List[Dict[str, Any]] = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id == "UI_CONTROLS_SPECS":
                ui_specs_val = ast.literal_eval(node.value)
                break

    for ui_spec in ui_specs_val:
        cfg = ui_spec.get("config", {})
        arm_name = ui_spec.get("armature_name", cfg.get("armature_name", "UI.VoluntaryMovement"))
        fcurves = ui_spec.get("fcurves", [])
        sliders = cfg.get("sliders", [])

        slider_kfs: Dict[str, List[Dict[str, float]]] = {}
        for fc in fcurves:
            dp = fc.get("data_path", "")
            m_sl = re.search(r'UI\.slider\.([^"\']+)', dp)
            if m_sl:
                sid = m_sl.group(1)
                slider_kfs[sid] = [
                    {"frame": _round_num(kp["frame"], 4), "value": _round_num(kp["value"], 4)}
                    for kp in fc.get("keyframes", [])
                ]

        ui_node = {
            "id": arm_name,
            "var_name": "ui_voluntary_movement",
            "node_kind": "ui_control",
            "builder_group": "ui_control",
            "anatomical_group": "ui_control",
            "class_name": "VoluntaryMovementUI",
            "base_class": "UIControl",
            "formula_category": "UIControl",
            "is_guide": False,
            "build_links": False,
            "joint_link_scale_factor": 1.0,
            "move": "ui",
            "part": "voluntary-movement",
            "helicity": "none",
            "params": {
                "A": 1.0,
                "P": 0.0,
                "P_over_A": 0.0,
                "start_deg": 0.0,
                "end_deg": 0.0,
                "delta_deg": 0.0,
                "frame_start": frame_start,
                "frame_end": frame_end,
                "mid_keyframes": [],
                "sliders": sliders,
                "fcurves": fcurves,
                "panel_title": cfg.get("panel_title", "Voluntary Movement UI"),
            },
            "internal": {
                "bone_count": 1 + len(sliders) * 2,
                "bones": ["UI.panel.root"] + [f"UI.rail.{s['id']}" for s in sliders] + [f"UI.slider.{s['id']}" for s in sliders],
                "has_crank_a1b1": False,
                "internal_ik_count": 0,
                "internal_iks": [],
            },
        }
        nodes.append(ui_node)
        node_by_id[arm_name] = ui_node

        for sl in sliders:
            sid = sl["id"]
            kfs = slider_kfs.get(sid, [{"frame": float(frame_start), "value": float(sl.get("default_x", 0.0))}])
            for tgt in sl.get("targets", []):
                edges.append(
                    {
                        "id": next_edge_id("ui"),
                        "edge_kind": "ui_driver",
                        "type": "UI_DRIVER",
                        "name": f"UI Slider -> {tgt['constraint']}",
                        "source": arm_name,
                        "target": tgt["object"],
                        "source_bone": f"UI.slider.{sid}",
                        "target_bone": tgt["bone"],
                        "target_constraint": tgt["constraint"],
                        "property": tgt["property"],
                        "expression": tgt["expression"],
                        "track_length": sl.get("track_length", 10.0),
                        "keyframes": kfs,
                    }
                )

    parent_targets = {e["target"] for e in edges if e["edge_kind"] == "parent_bone"}
    movement_roots = [
        n["id"]
        for n in nodes
        if n["node_kind"] == "movement_rig" and n["id"] not in parent_targets
    ]

    counts = {
        "total_nodes": len(nodes),
        "movement_rigs": sum(1 for n in nodes if n["node_kind"] == "movement_rig"),
        "ui_controls": sum(1 for n in nodes if n["node_kind"] == "ui_control"),
        "movement_roots": len(movement_roots),
        "root_ids": movement_roots,
        "parent_bone_edges": sum(1 for e in edges if e["edge_kind"] == "parent_bone"),
        "external_constraint_edges": sum(1 for e in edges if e["edge_kind"] == "external_constraint"),
        "ui_driver_edges": sum(1 for e in edges if e["edge_kind"] == "ui_driver"),
        "mid_keyframe_rigs": sum(1 for n in nodes if n["params"]["mid_keyframes"]),
        "guide_rigs": sum(1 for n in nodes if n["is_guide"]),
    }

    return {
        "key": phase_cfg["key"],
        "label": phase_cfg["label"],
        "model_id": phase_cfg["model_id"],
        "title": phase_cfg["title"],
        "source_file": str(path),
        "frame_start": frame_start,
        "frame_end": frame_end,
        "counts": counts,
        "nodes": nodes,
        "edges": edges,
    }


def compute_phase_diff(downswing: Dict[str, Any], backswing: Dict[str, Any]) -> Dict[str, Any]:
    """Compare Downswing and Backswing node-by-node."""
    ds_nodes = {n["id"]: n for n in downswing["nodes"]}
    bs_nodes = {n["id"]: n for n in backswing["nodes"]}

    node_diffs: Dict[str, Dict[str, Any]] = {}
    changed_ids: List[str] = []

    for nid in sorted(set(ds_nodes.keys()) | set(bs_nodes.keys())):
        dn = ds_nodes.get(nid)
        bn = bs_nodes.get(nid)
        if not dn or not bn:
            node_diffs[nid] = {"changed": True, "summary_tags": ["presence-diff"]}
            changed_ids.append(nid)
            continue

        if dn["node_kind"] == "ui_control":
            ds_kfs = dn["params"].get("fcurves", [{}])[0].get("keyframes", [])
            bs_kfs = bn["params"].get("fcurves", [{}])[0].get("keyframes", [])
            ui_anim_diff = len(ds_kfs) != len(bs_kfs) or ds_kfs != bs_kfs
            tags = ["ui-animated"] if ui_anim_diff else []
            node_diffs[nid] = {
                "changed": ui_anim_diff,
                "crank_changed": False,
                "has_mid_keyframes_diff": False,
                "ui_driver_animated_diff": ui_anim_diff,
                "delta_start_deg": 0.0,
                "delta_span_deg": 0.0,
                "summary_tags": tags,
            }
            if ui_anim_diff:
                changed_ids.append(nid)
            continue

        dp = dn["params"]
        bp = bn["params"]
        d_start = _round_num(dp["start_deg"] - bp["start_deg"], 4)
        d_end = _round_num(dp["end_deg"] - bp["end_deg"], 4)
        d_span = _round_num(dp["delta_deg"] - bp["delta_deg"], 4)
        mid_diff = dp["mid_keyframes"] != bp["mid_keyframes"]
        crank_changed = abs(d_start) > 1e-4 or abs(d_end) > 1e-4 or abs(d_span) > 1e-4 or mid_diff
        tags: List[str] = []
        if mid_diff:
            tags.append("mid-keyframe")
        if abs(d_start) > 1e-4:
            tags.append("start-shift")
        if abs(d_span) > 1e-4:
            tags.append("span-change")
        if (abs(dp["delta_deg"]) > 1e-4) != (abs(bp["delta_deg"]) > 1e-4):
            tags.append("motion-state-flip")

        node_diffs[nid] = {
            "changed": crank_changed,
            "crank_changed": crank_changed,
            "has_mid_keyframes_diff": mid_diff,
            "ui_driver_animated_diff": False,
            "delta_start_deg": d_start,
            "delta_end_deg": d_end,
            "delta_span_deg": d_span,
            "summary_tags": tags,
        }
        if crank_changed:
            changed_ids.append(nid)

    return {
        "changed_node_count": len(changed_ids),
        "changed_node_ids": changed_ids,
        "mid_keyframe_node_ids": [nid for nid, d in node_diffs.items() if d.get("has_mid_keyframes_diff")],
        "nodes": node_diffs,
    }


def generate_formula_ir(
    formula_id: str,
    title_i18n: Dict[str, str],
    subtitle_i18n: Dict[str, str],
    J: int,
    twin_vortex: bool = False,
    P: float = 0.0,
    A: float = 1.0,
) -> Dict[str, Any]:
    """
    Compute exact canonical Formula geometry from Formula_updated.py (Formula.configMovement)
    for interactive kinematic simulation & Bone/IK graph visualization.
    """
    B = A * 2.0 * math.sqrt(2.0)
    C = B + (B * math.sqrt(2.0))
    D = C * math.sqrt(2.0)
    E = C + D

    a1 = [P, A]
    a2 = [A, -A]
    b: Dict[int, List[float]] = {1: [-A, A]}
    o: Dict[int, List[float]] = {1: [A, A]}
    y: Dict[int, List[float]] = {1: [-A, -A]}
    e1 = [-A - E + (D * 0.5), -A - (D * 0.5)]

    b[2] = [e1[0] + E + (A * 2.0), e1[1] + (A * 2.0)]
    b[3] = [e1[0] + E - (D * 0.5), e1[1] - (A * 2.0)]
    y[2] = [e1[0] + E, e1[1]]
    y[3] = [e1[0] + E - (D * 0.5), e1[1] - (D * 0.5)]
    o[2] = [e1[0] + E + (A * 2.0), e1[1] - (A * 2.0)]
    o[3] = [e1[0] + E - (D * 0.5) - (A * 2.0), e1[1] - (D * 0.5) - (A * 2.0)]

    rad = math.radians(-45.0)
    cs, sn = math.cos(rad), math.sin(rad)

    def _rot_about_e1(pt: List[float]) -> List[float]:
        dx = pt[0] - e1[0]
        dy = pt[1] - e1[1]
        return [e1[0] + dx * cs - dy * sn, e1[1] + dx * sn + dy * cs]

    for j in range(2, J - 2):
        y[j + 2] = _rot_about_e1(y[j])
        b[j + 2] = _rot_about_e1(b[j])
        o[j + 2] = _rot_about_e1(o[j])

    def _pt(v: List[float]) -> List[float]:
        return [_round_num(v[0], 6), _round_num(v[1], 6)]

    joints = {
        "a1": _pt(a1),
        "a2": _pt(a2),
        "e1": _pt(e1),
        "b": {str(k): _pt(v) for k, v in sorted(b.items())},
        "y": {str(k): _pt(v) for k, v in sorted(y.items())},
        "o": {str(k): _pt(v) for k, v in sorted(o.items())},
    }

    links: List[Dict[str, Any]] = [
        {"name": "a2a1", "head": "a2", "tail": "a1", "color_group": "gold", "parent": None, "ik_target": None},
        {"name": "a1b1", "head": "a1", "tail": "b1", "color_group": "blue", "parent": "a2a1", "ik_target": None, "is_crank": True},
        {"name": "b1y1", "head": "b1", "tail": "y1", "color_group": "green", "parent": "a1b1", "ik_target": None},
        {"name": "y1a2", "head": "y1", "tail": "a2", "color_group": "silver", "parent": "b1y1", "ik_target": "a2a1"},
        {"name": "a2o1", "head": "a2", "tail": "o1", "color_group": "copper", "parent": "y1a2", "ik_target": None},
        {"name": "o1b2", "head": "o1", "tail": "b2", "color_group": "blue", "parent": "a2o1", "ik_target": None},
        {"name": "y1y2", "head": "y1", "tail": "y2", "color_group": "gold", "parent": "b1y1", "ik_target": None},
    ]

    for j in range(2, J - 1):
        links.append({"name": f"b{j}y{j}", "head": f"b{j}", "tail": f"y{j}", "color_group": "green", "parent": f"o{j-1}b{j}", "ik_target": f"y{j}o{j}"})
        links.append({"name": f"y{j}o{j}", "head": f"y{j}", "tail": f"o{j}", "color_group": "copper", "parent": f"y{j-1}y{j}", "ik_target": None})
        links.append({"name": f"y{j}y{j+1}", "head": f"y{j}", "tail": f"y{j+1}", "color_group": "gold", "parent": f"b{j}y{j}", "ik_target": None})
        if j < J - 2:
            links.append({"name": f"o{j}b{j+1}", "head": f"o{j}", "tail": f"b{j+1}", "color_group": "blue", "parent": f"y{j}o{j}", "ik_target": None})

    return {
        "schema": "bfea_formula_v1",
        "id": formula_id,
        "title": title_i18n,
        "subtitle": subtitle_i18n,
        "P": P,
        "A": A,
        "J": J,
        "step_deg": -45.0,
        "twin_vortex": twin_vortex,
        "constants": {
            "B": _round_num(B, 6),
            "C": _round_num(C, 6),
            "D": _round_num(D, 6),
            "E": _round_num(E, 6),
        },
        "joints": joints,
        "links": links,
    }


def build_catalog(wp2_meta: Optional[Dict[str, Dict[str, int]]] = None) -> Dict[str, Any]:
    """Build master bfea_catalog_v1 registry (Theorem, Anamnesis, WP1-WP10, Lineage, WebGL Lab)."""
    pinned_formulas = [
        {
            "id": "introduction",
            "kind": "intro",
            "doc_id": "introduction",
            "status": "foundation",
            "data_url": None,
            "J": None,
            "twin_vortex": False,
            "badge": "INTRO",
            "resonates_with": ["all"],
            "title": {
                "en": "Introduction · Vision & Next-Generation Renaissance",
                "fr": "Introduction · Vision & Renaissance de nouvelle génération",
                "zh-Hant": "導論 · 願景與次世代文藝復興",
            },
            "desc": {
                "en": "Visitor introduction bridging Suisse Romande horology & automata (Breguet 1811, Jaquet-Droz, Neuchâtel) with Chinese internal martial arts (Cornelia Gruber, Tai Chi, Kung Fu) and the method for assisting invention.",
                "fr": "Introduction générale unissant l'horlogerie et les automates de Suisse romande (Breguet 1811, Jaquet-Droz, Neuchâtel) aux arts martiaux internes chinois et à la méthode d'aide à l'invention.",
                "zh-Hant": "全站總導覽：貫通瑞士法語區精密製錶與自動人偶工藝（寶璣 1811 年論文、雅克·德羅、納沙泰爾）與中國內家武術生物力學及發明輔助方法論。",
            },
            "quote": {
                "en": "\"Vision: A retro-futuristic Next Generation of the Renaissance combining Western experimental quantitative tradition with Chinese spontaneous, self-organizing naturalism.\"",
                "fr": "« Vision : Une Nouvelle Génération de la Renaissance rétro-futuriste alliant tradition expérimentale occidentale et naturalisme spontané auto-organisé. »",
                "zh-Hant": "「願景：融匯西方精密實驗數理傳統與東方自然自組織哲學，開創復古未來主義之新世代文藝復興。」",
            },
        },
        {
            "id": "essay-anamnesis",
            "kind": "essay",
            "doc_id": "essay-anamnesis",
            "status": "foundation",
            "data_url": None,
            "J": None,
            "twin_vortex": False,
            "badge": "ESSAY",
            "resonates_with": ["1.1", "1.2", "2.2", "2.3", "2.4", "2.5", "3.1", "3.2", "4.1", "5.1", "6.1", "6.2"],
            "title": {
                "en": "Essay · Anamnesis",
                "fr": "Essai · Anamnesis",
                "zh-Hant": "哲思隨筆 · 想起 (Anamnesis)",
            },
            "desc": {
                "en": "Philosophical chronicle of how early empirical inventions (WP1–WP5: 1.1–1.2, 2.2–2.5, 3.1–3.2, 4.1, 5.1) converged into the WP6 Formula — echoing Plato's Anamnesis and Laozi's insight of knowing without having been taught.",
                "fr": "Récit philosophique montrant comment les premières inventions (WP1–WP5 : 1.1–1.2, 2.2–2.5, 3.1–3.2, 4.1, 5.1) convergèrent vers la Formule WP6, en écho à Platon et Lao-Tseu.",
                "zh-Hant": "記述研究者如何自 WP1–WP5 初期諸多實驗模型（1.1–1.2、2.2–2.5、3.1–3.2、4.1、5.1）喚起內在直觀、最終發現 WP6 統一公式之心路歷程，遙契柏拉圖「想起說」與老子哲學。",
            },
            "quote": {
                "en": "\"Despite not being taught by anyone, I feel that I knew it from long ago. Ancient philosophers like Laozi in China and Plato in Greece explained what I felt... called Anamnesis.\"",
                "fr": "« Bien que personne ne me l'ait enseigné, je sens que je le savais depuis longtemps. Lao-Tseu en Chine et Platon en Grèce l'ont nommé Anamnèse. »",
                "zh-Hant": "「雖未曾受教於人，卻覺太古以來早已熟稔。中國之老子與希臘之柏拉圖皆曾闡明此境……古希臘哲人稱之為『想起』（Anamnesis）。」",
            },
        },
        {
            "id": "fundamental-theorem",
            "kind": "theorem",
            "doc_id": "fundamental-theorem",
            "status": "foundation",
            "data_url": None,
            "J": None,
            "twin_vortex": False,
            "badge": "THEOREM",
            "resonates_with": ["all"],
            "title": {
                "en": "The Fundamental Theorem",
                "fr": "Le Théorème fondamental",
                "zh-Hant": "隨意運動基本定理",
            },
            "desc": {
                "en": "Fundamental theorem of voluntary movements of natural animal bodies: a universal biomechanical linkage of N link elements coupled via joints γ(n), β(n), δ(n), discovered prior to WP6 Formula and uniting European horology/automata with classical Chinese centerline theory.",
                "fr": "Théorème fondamental des mouvements volontaires des corps animaux naturels : un mécanisme biomécanique universel à N éléments reliés par les articulations γ(n), β(n), δ(n), découvert avant la Formule du WP6 et reliant l'horlogerie européenne à la théorie classique de la ligne centrale.",
                "zh-Hant": "自然生物隨意運動基本定理：由 N 組連桿單元經關節 γ(n)、β(n)、δ(n) 耦合而成之普遍生物力學機構，早於 WP6 公式被發現，貫通歐洲鐘錶自動人偶傳統與中華傳統中線理論。",
            },
            "quote": {
                "en": "Universal biomechanical link mechanism of N elements (γ_n, β_n, δ_n) pursued from WP1 toward Kármán vortex dynamics, culminating in the unified WP6 Formula.",
                "fr": "Mécanisme universel à N chaînons (γ_n, β_n, δ_n) poursuivi dès le WP1 vers les tourbillons de Kármán jusqu'à l'unification par la Formule du WP6.",
                "zh-Hant": "自 WP1 起即依據此定理（γ_n、β_n、δ_n 連桿結構）反覆試錯逼近卡門渦街動力學，最終於 WP6 昇華為統一數理公式。",
            },
        },
        {
            "id": "formula-canonical",
            "kind": "formula",
            "status": "interactive",
            "data_url": "data/formula_canonical.json",
            "J": 6,
            "twin_vortex": False,
            "badge": "WP6 · 6.1",
            "url": "https://varipon.com/index.php/art-work-plan/",
            "resonates_with": ["all"],
            "title": {
                "en": "Task 6.1 · Canonical Formula (J=6)",
                "fr": "Tâche 6.1 · Formule canonique (J=6)",
                "zh-Hant": "Task 6.1 · 基本四連桿公式 (J=6)",
            },
            "desc": {
                "en": "Base recursive planar 4-bar linkage discovered in WP6 with -45° logarithmic spiral expansion and single constant-velocity crank a1b1.",
                "fr": "Mécanisme planaire récursif à 4 barres découvert au WP6 avec expansion en spirale à -45° et manivelle unique a1b1 à vitesse constante.",
                "zh-Hant": "於 WP6 發現之核心遞迴平面四連桿公式：具 -45° 對數螺線展開與單一等角速度曲柄 a1b1。",
            },
        },
        {
            "id": "formula-octagonal",
            "kind": "formula",
            "status": "interactive",
            "data_url": "data/formula_octagonal.json",
            "J": 20,
            "twin_vortex": True,
            "badge": "WP6 · 6.2 · J=20",
            "url": "https://varipon.com/index.php/art-work-plan/",
            "resonates_with": ["all"],
            "title": {
                "en": "Task 6.2 · Octagonal Formula (J=20) · Kármán Twin-Vortex",
                "fr": "Tâche 6.2 · Formule octogonale (J=20) · Double tourbillon",
                "zh-Hant": "Task 6.2 · 八角完全版公式 (J=20) · 卡門雙渦機構",
            },
            "desc": {
                "en": "Complete closed 360° star-octagon cascade (J=20, 74 links) paired with its counter-rotating twin helicity, revealing Kármán twin-vortex locomotion.",
                "fr": "Octogone étoilé complet fermé sur 360° (J=20, 74 chaînons) couplé à son hélicité jumelle contrarotative en double tourbillon de Kármán.",
                "zh-Hant": "完整閉合 360° 正八角星形連桿級聯（J=20，74 組連桿）配對反向雙螺旋，呈現猶如卡門渦街雙渦之交替推進機制。",
            },
        },
        {
            "id": "formula-divine",
            "kind": "formula",
            "status": "reference",
            "data_url": None,
            "J": None,
            "twin_vortex": False,
            "badge": "WP6 · 6.1a ↺ WP9",
            "url": "https://varipon.com/index.php/art-work-plan/",
            "resonates_with": ["6.1a", "9.1", "9.2", "9.3", "9.4", "9.5", "9.6", "10.1", "10.2"],
            "title": {
                "en": "Task 6.1a · The Divine Formula (Nested)",
                "fr": "Tâche 6.1a · La Formule divine (imbriquée)",
                "zh-Hant": "Task 6.1a · 神聖嵌套公式 (Divine Formula)",
            },
            "desc": {
                "en": "Feedback from WP9 (Divine Flight) back into WP6: two proportional mechanisms—limbs/wings (ω1) and torso/body (ω2)—arranged in a nested hierarchical Formula.",
                "fr": "Rétroaction du WP9 (Vol divin) vers le WP6 : deux mécanismes proportionnels — membres/ailes (ω1) et corps (ω2) — imbriqués hiérarchiquement.",
                "zh-Hant": "源自 WP9（神聖飛翔）回饋至 WP6 之昇華版本：將四肢／羽翼（ω1）與軀幹（ω2）構成雙重比例嵌套之遞迴結構。",
            },
        },
        {
            "id": "formula-diamond",
            "kind": "formula",
            "status": "reference",
            "data_url": None,
            "J": None,
            "twin_vortex": False,
            "badge": "WP6 · 6.3–6.5",
            "url": "https://varipon.com/index.php/art-work-plan/",
            "resonates_with": ["6.3", "6.4", "6.5", "7.1", "8.1", "8.2", "8.3", "8.4", "8.5", "8.6", "8.7"],
            "title": {
                "en": "Tasks 6.3–6.5 · IK, Trig Flow & Diamond Rhombus",
                "fr": "Tâches 6.3–6.5 · IK, Flux trigo & Losange",
                "zh-Hant": "Task 6.3–6.5 · 逆運動學、三角流與菱形構型",
            },
            "desc": {
                "en": "Complementary WP6 formulations unifying Inverse Kinematics closure (6.3), trigonometric flow parameterization (6.4), and diamond-rhombus geometry (6.5) supporting WP7–WP8.",
                "fr": "Formulations complémentaires du WP6 unifiant cinématique inverse (6.3), flux trigonométrique (6.4) et géométrie en losange (6.5) pour les WP7–WP8.",
                "zh-Hant": "WP6 延伸公式群：統整逆向運動學閉鏈（6.3）、三角函數流動分析（6.4）與菱形構型（6.5），直接支撐 WP7 蛇行與 WP8 魚鰭演化。",
            },
        },
        {
            "id": "formula-gimbal-wing",
            "kind": "formula",
            "status": "reference",
            "data_url": None,
            "J": 5,
            "twin_vortex": False,
            "badge": "3-Axis",
            "url": "https://github.com/biosophia/Work-Plan-2-humans",
            "resonates_with": ["2.10.1.3", "2.1.3", "2.1.2.9", "2.6.1", "2.7.1.33", "2.8.1", "2.9.3", "2.9.4.53", "3.1", "3.3", "3.4", "5.1", "9.1", "9.2", "9.4"],
            "title": {
                "en": "GimbalWing Formula (3-Axis Gimbal)",
                "fr": "Formule GimbalWing (cardan 3 axes)",
                "zh-Hant": "三軸萬向翼公式 (GimbalWing)",
            },
            "desc": {
                "en": "Derived from StandardLinkageFormula with 3-axis spherical gimbal (g_0.y, g_1.y, g_2.x, g_3.z, fulcrum) for shoulder, hip, and wing joints.",
                "fr": "Dérivée de StandardLinkageFormula avec cardan sphérique à 3 axes (g_0.y, g_1.y, g_2.x, g_3.z, fulcrum) pour épaules, hanches et ailes.",
                "zh-Hant": "繼承自標準連桿公式，加入三軸球面萬向節（g_0.y, g_1.y, g_2.x, g_3.z, 支點）以驅動肩胛、髖關節與振翅運動。",
            },
        },
        {
            "id": "formula-gimbal-limb",
            "kind": "formula",
            "status": "reference",
            "data_url": None,
            "J": 5,
            "twin_vortex": False,
            "badge": "o1w1→IK",
            "url": "https://github.com/biosophia/Work-Plan-2-humans",
            "resonates_with": ["2.10.1.3", "2.10.2.2", "2.1.3"],
            "title": {
                "en": "GimbalLimb Formula (Posture & Limb IK)",
                "fr": "Formule GimbalLimb (posture et membres IK)",
                "zh-Hant": "萬向四肢控制公式 (GimbalLimb)",
            },
            "desc": {
                "en": "Non-a2a1 gimbal chain (o1w1 → o1b2 → b2y3 → .gimbal IK) used for upper/lower limbs, pole tracking, and posture-center stabilization.",
                "fr": "Chaîne cardan sans a2a1 (o1w1 → o1b2 → b2y3 → .gimbal IK) dédiée aux membres, au suivi de pôle et au contrôle postural central.",
                "zh-Hant": "無 a2a1 之萬向肢體鏈（o1w1 → o1b2 → b2y3 → .gimbal IK），專責四肢極向量追蹤與中央姿態穩定控制。",
            },
        },
    ]

    work_plans = [
        {
            "id": "WP1",
            "code": "WP1",
            "order": 1,
            "epoch": "pre",
            "color": "#94a3b8",
            "has_github": False,
            "repo_url": "https://varipon.com/index.php/art-work-plan/",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "title": {
                "en": "Work Plan 1 · Universal Link Mechanism",
                "fr": "Plan de travail 1 · Mécanisme universel",
                "zh-Hant": "工作計畫 1 · 普遍生物力學連桿機構",
            },
            "desc": {
                "en": "Pre-Formula origin built from the Fundamental Theorem alone — iterative embodiments pursuing Kármán vortex dynamics.",
                "fr": "Origine pré-Formule bâtie sur le seul Théorème fondamental — tentatives successives vers le tourbillon de Kármán.",
                "zh-Hant": "WP6 公式發現前之起點：僅憑基本定理進行試錯與機構具象化，致力逼近卡門渦街動力學。",
            },
        },
        {
            "id": "WP2",
            "code": "WP2",
            "order": 2,
            "epoch": "pre",
            "color": "#38bdf8",
            "has_github": True,
            "repo_url": "https://github.com/biosophia/Work-Plan-2-humans",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "title": {
                "en": "Work Plan 2 · Humans",
                "fr": "Plan de travail 2 · Humains",
                "zh-Hant": "工作計畫 2 · 雙足人類模擬",
            },
            "desc": {
                "en": "Biomechanical simulation of human voluntary movements: locomotion, swimming, martial arts, and tool swinging.",
                "fr": "Simulation biomécanique des mouvements volontaires humains : locomotion, natation, arts martiaux et lancer/frappe.",
                "zh-Hant": "人類隨意運動之生物力學數理模擬：包含奔跑、步行、泳姿、武術與揮擊動作。",
            },
        },
        {
            "id": "WP3",
            "code": "WP3",
            "order": 3,
            "epoch": "pre",
            "color": "#f59e0b",
            "has_github": True,
            "repo_url": "https://github.com/biosophia/Work-Plan-3-multi-legs",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "title": {
                "en": "Work Plan 3 · Multi-Legs",
                "fr": "Plan de travail 3 · Multipèdes",
                "zh-Hant": "工作計畫 3 · 多足生物模擬",
            },
            "desc": {
                "en": "Biomechanical simulation of quadrupeds, hexapods, and myriapods across gaits and metachronal waves.",
                "fr": "Simulation biomécanique des quadrupèdes, hexapodes et myriapodes à travers leurs allures et ondes métachronales.",
                "zh-Hant": "四足動物、六足昆蟲與多足類之步態與異時波協調模擬。",
            },
        },
        {
            "id": "WP4",
            "code": "WP4",
            "order": 4,
            "epoch": "pre",
            "color": "#06b6d4",
            "has_github": False,
            "repo_url": "https://varipon.com/index.php/art-work-plan/",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "title": {
                "en": "Work Plan 4 · Fishes",
                "fr": "Plan de travail 4 · Poissons",
                "zh-Hant": "工作計畫 4 · 魚類游動模擬",
            },
            "desc": {
                "en": "Biomechanical simulation of axial fish swimming invented during the Pre-Formula exploration era.",
                "fr": "Simulation biomécanique de la nage des poissons inventée durant la période exploratoire pré-Formule.",
                "zh-Hant": "於公式發現前之探索期所發明之魚類軀幹波浪推進數理模型。",
            },
        },
        {
            "id": "WP5",
            "code": "WP5",
            "order": 5,
            "epoch": "pre",
            "color": "#fb7185",
            "has_github": False,
            "repo_url": "https://varipon.com/index.php/art-work-plan/",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "title": {
                "en": "Work Plan 5 · Birds",
                "fr": "Plan de travail 5 · Oiseaux",
                "zh-Hant": "工作計畫 5 · 鳥類振翅模擬",
            },
            "desc": {
                "en": "Biomechanical simulation of avian flapping flight (Falcon flapping), completing the Pre-Formula synthesis before WP6.",
                "fr": "Simulation biomécanique du vol battu aviaire (Faucon), achevant la synthèse pré-Formule avant le WP6.",
                "zh-Hant": "隼鳥振翅飛行模擬，標誌著 WP6 統一公式誕生前之生物體機構集大成。",
            },
        },
        {
            "id": "WP6",
            "code": "WP6",
            "order": 6,
            "epoch": "breakthrough",
            "color": "#eab308",
            "has_github": False,
            "repo_url": "https://varipon.com/index.php/art-work-plan/",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "title": {
                "en": "Work Plan 6 · The Formula (Breakthrough)",
                "fr": "Plan de travail 6 · La Formule (Percée)",
                "zh-Hant": "工作計畫 6 · 隨意運動之統一公式",
            },
            "desc": {
                "en": "Historic turning point via Anamnesis: unified mathematical Formula governing all prior empirical rigs (Tasks 6.1–6.5 & Divine 6.1a).",
                "fr": "Tournant historique par l'Anamnèse : Formule mathématique unifiée régissant toutes les mécaniques antérieures (6.1–6.5 & Divine 6.1a).",
                "zh-Hant": "經由「想起」（Anamnesis）達成之關鍵突破：統一先前所有運動構造之數理公式群（Task 6.1–6.5 與神聖公式 6.1a）。",
            },
        },
        {
            "id": "WP7",
            "code": "WP7",
            "order": 7,
            "epoch": "post",
            "color": "#10b981",
            "has_github": False,
            "repo_url": "https://varipon.com/index.php/art-work-plan/",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "title": {
                "en": "Work Plan 7 · Serpents",
                "fr": "Plan de travail 7 · Serpents",
                "zh-Hant": "工作計畫 7 · 蛇類蛇行模擬",
            },
            "desc": {
                "en": "First direct post-Formula invention: serpent undulation derived purely from WP6 harmonic phase cascade.",
                "fr": "Première invention directe post-Formule : ondulation du serpent dérivée de la cascade de phase WP6.",
                "zh-Hant": "發現 WP6 公式後首項直接衍生發明：純粹由連桿相位級聯生成之蛇類蜿蜒推進。",
            },
        },
        {
            "id": "WP8",
            "code": "WP8",
            "order": 8,
            "epoch": "post",
            "color": "#14b8a6",
            "has_github": False,
            "repo_url": "https://varipon.com/index.php/art-work-plan/",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "title": {
                "en": "Work Plan 8 · Fins in Fishes",
                "fr": "Plan de travail 8 · Nageoires de poissons",
                "zh-Hant": "工作計畫 8 · 魚鰭波浪推進模擬",
            },
            "desc": {
                "en": "Evolved from WP7 serpent undulation into traveling fin waves across Rays, Anomalocaris, Sea Turtles, and Jellyfishes.",
                "fr": "Évolution de l'ondulation WP7 appliquée aux nageoires : Raies, Anomalocaris, Tortues marines, Méduses.",
                "zh-Hant": "將 WP7 蛇行機制發展至水中生物波狀鰭片：涵蓋鰩魚、奇蝦、海龜與水母等七種構型。",
            },
        },
        {
            "id": "WP9",
            "code": "WP9",
            "order": 9,
            "epoch": "post",
            "color": "#a855f7",
            "has_github": True,
            "repo_url": "https://github.com/biosophia/Work-Plan-9-divine-flight",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "title": {
                "en": "Work Plan 9 · Divine Flight",
                "fr": "Plan de travail 9 · Vol divin",
                "zh-Hant": "工作計畫 9 · 神聖飛翔模擬",
            },
            "desc": {
                "en": "Extended from WP8 fin waves to insect, bat, and hummingbird wingbeat kinematics; fed back into WP6 to yield Task 6.1a (Divine Formula).",
                "fr": "Extension du WP8 au vol battu des insectes, chauves-souris et colibris ; rétroaction vers le WP6 créant la Formule divine (6.1a).",
                "zh-Hant": "自 WP8 水中波狀鰭昇華至昆蟲、蝙蝠與蜂鳥振翅飛翔，並逆向回饋深化 WP6 成為神聖嵌套公式（Task 6.1a）。",
            },
        },
        {
            "id": "WP10",
            "code": "WP10",
            "order": 10,
            "epoch": "post",
            "color": "#ec4899",
            "has_github": False,
            "repo_url": "https://varipon.com/index.php/art-work-plan/",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "title": {
                "en": "Work Plan 10 · Molecular Machines",
                "fr": "Plan de travail 10 · Machines moléculaires",
                "zh-Hant": "工作計畫 10 · 分子機器模擬",
            },
            "desc": {
                "en": "Culmination of the holistic plan: applying Formula kinematics to sub-cellular biomotors (ATP Synthase and Myosin).",
                "fr": "Aboutissement du plan holistique : application de la Formule aux moteurs biomoléculaires (ATP synthase et Myosine).",
                "zh-Hant": "整體研究計畫之最終巔峰：將隨意運動公式拓展至微觀生命動力核心（ATP 合成酶與肌球蛋白）。",
            },
        },
    ]

    lineage_links = [
        {"source": "WP1", "target": "WP2", "kind": "pre_formula"},
        {"source": "WP1", "target": "WP3", "kind": "pre_formula"},
        {"source": "WP1", "target": "WP4", "kind": "pre_formula"},
        {"source": "WP1", "target": "WP5", "kind": "pre_formula"},
        {"source": "WP5", "target": "WP6", "kind": "anamnesis"},
        {"source": "WP6", "target": "WP7", "kind": "post_formula"},
        {"source": "WP7", "target": "WP8", "kind": "post_formula"},
        {"source": "WP8", "target": "WP9", "kind": "post_formula"},
        {"source": "WP9", "target": "WP10", "kind": "post_formula"},
        {"source": "WP9", "target": "WP6", "kind": "feedback"},
        {"source": "WP6", "target": "WP2", "kind": "feedback"},
    ]

    webgl_lab = {
        "id": "webgl-lab",
        "status": "roadmap",
        "badge": "Three.js · Beta",
        "turbulence_url": "https://github.com/lo-th/Turbulence",
        "site_url": "https://varipon.com/index.php/art-work-plan/",
        "title": {
            "en": "3D WebGL Lab · Turbulence Revival",
            "fr": "Labo WebGL 3D · Renaissance de Turbulence",
            "zh-Hant": "3D WebGL 實驗室 · Turbulence 計畫重啟",
        },
        "subtitle": {
            "en": "Three.js 3D Biomechanical Simulator Initiative",
            "fr": "Initiative de simulateur biomécanique 3D sous Three.js",
            "zh-Hant": "Three.js 即時三維生物力學模擬重啟計畫",
        },
        "desc": {
            "en": "Originally pioneered as the WebGL artificial-life simulator \"Turbulence\" with French JavaScript specialist Lo-Th, now set for active revival with Gemini & Antigravity atop the shared bfea_graph_v1 / bfea_formula_v1 JSON IR.",
            "fr": "Initié sous le nom « Turbulence » avec le développeur WebGL français Lo-Th, ce simulateur 3D Three.js reprend désormais vie avec Gemini et Antigravity sur la base commune JSON IR (bfea_graph_v1 / bfea_formula_v1).",
            "zh-Hant": "昔日與法國頂尖 JavaScript 開發者 Lo-Th 合作構思之 Three.js 人工生命模擬器「Turbulence」，如今透過共通的 JSON 中間表示（bfea_graph_v1 / bfea_formula_v1）與 Gemini／Antigravity 正式重啟開發。",
        },
        "roadmap": [
            {
                "phase": "Stage 1",
                "title": {
                    "en": "WP6 Formula 3D Live Kernel (J=6, J=20 Twin-Vortex, 6.1a Nested)",
                    "fr": "Noyau 3D Formule WP6 (J=6, Double tourbillon J=20, 6.1a Imbriqué)",
                    "zh-Hant": "第一階段：WP6 公式三維即時運算核心（J=6／J=20 卡門雙渦／6.1a 嵌套）",
                },
            },
            {
                "phase": "Stage 2",
                "title": {
                    "en": "Continuous Undulation (WP7 Serpent & WP8 Manta / Ray Fin Waves)",
                    "fr": "Ondulations continues (WP7 Serpent & WP8 Nageoires de Raie)",
                    "zh-Hant": "第二階段：連續行波聯動（WP7 蛇行與 WP8 鰩魚波浪鰭）",
                },
            },
            {
                "phase": "Stage 3",
                "title": {
                    "en": "Full Closed-Chain Rigs (WP2 Driver Shot & WP10 ATP Synthase)",
                    "fr": "Chaînes fermées complètes (WP2 Driver Shot & WP10 ATP synthase)",
                    "zh-Hant": "第三階段：完整閉運動鏈三維模擬（WP2 高爾夫揮桿與 WP10 ATP 合成酶）",
                },
            },
        ],
    }

    # All 41 tasks spanning WP1 through WP10
    models = [
        # --- WP1 ---
        {
            "id": "1.1",
            "task": "Task 1.1",
            "wp": "WP1",
            "updated_at": "2010-06-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["fundamental-theorem"],
            "node_count": 8,
            "constraint_count": 2,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Primary Embodiment (Fundamental Theorem)",
                "fr": "Incarnation primaire (Théorème fondamental)",
                "zh-Hant": "初代具體化機構 (基本定理實驗)",
            },
            "desc": {
                "en": "Earliest mechanical linkage realizing the Fundamental Theorem (γ_n, β_n) prior to discovering WP6 Formula.",
                "fr": "Premier mécanisme réalisant le Théorème fondamental (γ_n, β_n) avant la découverte de la Formule WP6.",
                "zh-Hant": "WP6 公式發現前最初期依據基本定理（γ_n、β_n）試作之普遍機械連桿構造。",
            },
        },
        {
            "id": "1.2",
            "task": "Task 1.2",
            "wp": "WP1",
            "updated_at": "2011-02-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["fundamental-theorem"],
            "node_count": 10,
            "constraint_count": 4,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Secondary Embodiment (Toward Kármán Vortex)",
                "fr": "Incarnation secondaire (Vers le tourbillon de Kármán)",
                "zh-Hant": "二代具象化機構 (逼近卡門渦街)",
            },
            "desc": {
                "en": "Refined Theorem-based linkage iterating toward dual Kármán vortex street kinematics before WP6 symmetry emerged.",
                "fr": "Liaison affinée itérant vers la cinématique en allée de Kármán avant l'émergence de la symétrie WP6.",
                "zh-Hant": "於統一公式誕生前反覆改良以逼近卡門渦街雙渦動力幾何之進階機構。",
            },
        },
        # --- WP2 / WP3 / WP9 verified GitHub & live models ---
        {
            "id": "2.10.1.3",
            "task": "Task 2.10.1",
            "wp": "WP2",
            "updated_at": "2026-12-16",
            "is_new": True,
            "status": "interactive",
            "data_url": "data/driver_shot.json",
            "formulas": ["fundamental-theorem", "formula-canonical", "formula-octagonal", "formula-gimbal-wing", "formula-gimbal-limb"],
            "node_count": 38,
            "constraint_count": 13,
            "video_url": "https://bit.ly/3gJcLgW",
            "github_url": "https://github.com/biosophia/Work-Plan-2-humans/tree/master/Task-2.10.1-Driver-shot",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Swinging : Driver Shot (Downswing & Backswing)",
                "fr": "Swing : Driver Shot (Downswing & Backswing)",
                "zh-Hant": "高爾夫開球揮桿 (下桿與上桿)",
            },
            "desc": {
                "en": "37 Formula rigs + UI.VoluntaryMovement slider, 13 closed-chain external constraints, and 14 piecewise-linear mid-keyframes (Blender 5.x).",
                "fr": "37 armatures Formula + curseur UI.VoluntaryMovement, 13 contraintes externes en chaîne fermée et 14 images-clés intermédiaires linéaires.",
                "zh-Hant": "由 37 組 Formula 骨架與 UI.VoluntaryMovement 滑桿構成，含 13 條閉運動鏈外部約束與 14 組分段線性中割關鍵影格。",
            },
        },
        {
            "id": "2.10.2.2",
            "task": "Task 2.10.2",
            "wp": "WP2",
            "updated_at": "2022",
            "is_new": False,
            "status": "interactive",
            "data_url": "data/wp2_drum_major.json",
            "formulas": ["formula-canonical", "formula-gimbal-wing", "formula-gimbal-limb"],
            "node_count": 41,
            "constraint_count": 11,
            "video_url": "https://bit.ly/38fvHSK",
            "github_url": "https://github.com/biosophia/Work-Plan-2-humans/tree/master/Task-2.10.2-Drum-Major",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Swinging : Drum Major",
                "fr": "Maniement : Tambour-major",
                "zh-Hant": "軍樂隊指揮杖揮舞",
            },
            "desc": {
                "en": "Baton-alignment external tracking coupled with dual-arm and foot-jump coordination.",
                "fr": "Suivi externe d'alignement du bâton couplé à la coordination des bras et du saut.",
                "zh-Hant": "結合指揮杖對齊外部追蹤與雙臂、足部跳躍協調之揮舞數理模型。",
            },
        },
        {
            "id": "2.1.3",
            "task": "Task 2.1.3",
            "wp": "WP2",
            "updated_at": "2023",
            "is_new": False,
            "status": "interactive",
            "data_url": "data/wp2_sprinting.json",
            "formulas": ["formula-canonical", "formula-gimbal-wing", "formula-gimbal-limb"],
            "node_count": 45,
            "constraint_count": 1,
            "video_url": "https://lnkd.in/fHg_dkz",
            "github_url": "https://github.com/biosophia/Work-Plan-2-humans/tree/master/Task-2.1.3-Sprinting",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "The Sprint (0m – 100m Phases)",
                "fr": "Le Sprint (phases 0m – 100m)",
                "zh-Hant": "百米短跑衝刺 (0m–100m 分段)",
            },
            "desc": {
                "en": "Progressive acceleration stages (0m, 2m, 10m, 18m, 26m, 34–100m) with stride & pitch alignment.",
                "fr": "Phases d'accélération progressive (0m, 2m, 10m, 18m, 26m, 34–100m) avec alignement de foulée.",
                "zh-Hant": "涵蓋起跑至極速區間（0m 至 100m）之步幅與俯仰軸推進模擬。",
            },
        },
        {
            "id": "2.1.2.9",
            "task": "Task 2.1.2.9",
            "wp": "WP2",
            "updated_at": "2020",
            "is_new": False,
            "status": "interactive",
            "data_url": "data/wp2_running.json",
            "formulas": ["formula-canonical", "formula-gimbal-wing"],
            "node_count": 28,
            "constraint_count": 0,
            "video_url": None,
            "github_url": "https://github.com/biosophia/Work-Plan-2-humans/tree/master/Task-2.1.1-2.1.2-Running",
            "cross_links": [],
            "title": {
                "en": "Integrated Running (2.1.2.9)",
                "fr": "Course intégrée (2.1.2.9)",
                "zh-Hant": "整合全身跑步 (2.1.2.9)",
            },
            "desc": {
                "en": "Full-body coordinated distance running model bridging bilateral arms, forewings, hindwings, and iliac pitch.",
                "fr": "Modèle complet de course à pied coordonnant bras bilatéraux, ailes antérieures/postérieures et tangage iliaque.",
                "zh-Hant": "協調雙臂、前翼／後翼平衡桿與骨盆俯仰軸之整合型全身跑步數理模型。",
            },
        },
        {
            "id": "3.4",
            "task": "Task 3.4",
            "wp": "WP3",
            "updated_at": "2025-08-10",
            "is_new": False,
            "status": "interactive",
            "data_url": "data/wp3_millipede.json",
            "formulas": ["formula-canonical", "formula-octagonal", "formula-gimbal-wing"],
            "node_count": 56,
            "constraint_count": 0,
            "video_url": "http://bit.ly/3l0LjAw",
            "github_url": "https://github.com/biosophia/Work-Plan-3-multi-legs/tree/master/Task-3.4-Millipede-Gait",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Millipede Gait (Metachronal Wave)",
                "fr": "Allure du mille-pattes (onde métachronale)",
                "zh-Hant": "馬陸步態 (異時波推進)",
            },
            "desc": {
                "en": "Multi-segment serial linkage chain with constant 36° phase delay per body segment.",
                "fr": "Chaîne segmentaire en série avec déphasage constant de 36° par anneau corporel.",
                "zh-Hant": "體節串聯結構，各節以固定 36° 相位延遲產生流暢之異時波步態。",
            },
        },
        {
            "id": "3.3",
            "task": "Task 3.3",
            "wp": "WP3",
            "updated_at": "2025-07-20",
            "is_new": False,
            "status": "interactive",
            "data_url": "data/wp3_dung_beetle.json",
            "formulas": ["formula-canonical", "formula-gimbal-wing"],
            "node_count": 20,
            "constraint_count": 0,
            "video_url": "https://bit.ly/3coWpKC",
            "github_url": "https://github.com/biosophia/Work-Plan-3-multi-legs/tree/master/Task-3.3-Dung-Beetles-Gait",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": ["9.1"],
            "title": {
                "en": "Dung Beetles Gait (Walk & Ball Rolling)",
                "fr": "Allure du bousier (marche et roulage)",
                "zh-Hant": "糞金龜步態 (步行與推球)",
            },
            "desc": {
                "en": "Hexapod tripod gait and hind-leg ball rolling, directly unified with Task 9.1 flight kinematics.",
                "fr": "Allure tripode hexapode et roulage de boulette, directement unifiés avec le vol (Task 9.1).",
                "zh-Hant": "六足三腳架步態與推球動作，並與 Task 9.1 飛翔模型直接整合。",
            },
        },
        {
            "id": "9.1",
            "task": "Task 9.1",
            "wp": "WP9",
            "updated_at": "2022",
            "is_new": False,
            "status": "interactive",
            "data_url": "data/wp9_dung_beetle_flight.json",
            "formulas": ["formula-canonical", "formula-divine", "formula-gimbal-wing"],
            "node_count": 20,
            "constraint_count": 0,
            "video_url": "https://youtu.be/p5JP6NwOX5Q",
            "github_url": "https://github.com/biosophia/Work-Plan-9-divine-flight/tree/master/Task-9.1-Dung-Beetles-Flight",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": ["3.3"],
            "title": {
                "en": "Dung Beetles Flight (Gait + Flight Unified)",
                "fr": "Vol du bousier (marche + vol unifiés)",
                "zh-Hant": "糞金龜飛翔 (步態與飛行統合)",
            },
            "desc": {
                "en": "Integrated terrestrial gait and elytra/hindwing flight transition within one Formula hierarchy.",
                "fr": "Transition unifiée entre marche terrestre et vol des élytres/ailes postérieures.",
                "zh-Hant": "於單一 Formula 階層中統合地面步行與鞘翅／後翅展翅飛行之轉換。",
            },
        },
        # --- WP6 Canonical & Octagonal live tasks ---
        {
            "id": "6.1",
            "task": "Task 6.1",
            "wp": "WP6",
            "updated_at": "2026-12-16",
            "is_new": True,
            "status": "interactive",
            "formula_target": "formula-canonical",
            "data_url": "data/formula_canonical.json",
            "formulas": ["fundamental-theorem", "essay-anamnesis", "formula-canonical"],
            "node_count": 18,
            "constraint_count": 4,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "The Formula (Canonical J=6 Linkage)",
                "fr": "La Formule (Liaison canonique J=6)",
                "zh-Hant": "隨意運動公式 (基本 6 階連桿)",
            },
            "desc": {
                "en": "Core analytical four-bar cascade discovered via Anamnesis — interactively verifiable in the Formula simulator.",
                "fr": "Cascade analytique fondamentale découverte par Anamnèse — simulée en temps réel.",
                "zh-Hant": "經由 Anamnesis 發現之核心平面四連桿級聯公式，可直接於公式模擬器中即時驅動驗證。",
            },
        },
        {
            "id": "6.2",
            "task": "Task 6.2",
            "wp": "WP6",
            "updated_at": "2026-12-16",
            "is_new": True,
            "status": "interactive",
            "formula_target": "formula-octagonal",
            "data_url": "data/formula_octagonal.json",
            "formulas": ["fundamental-theorem", "formula-octagonal"],
            "node_count": 74,
            "constraint_count": 18,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "The Octagonal Formula (J=20 Kármán Twin-Vortex)",
                "fr": "La Formule octogonale (Double tourbillon J=20)",
                "zh-Hant": "八角完全版公式 (J=20 卡門雙渦)",
            },
            "desc": {
                "en": "Complete closed 360° octagonal Formula (J=20, 74 links) paired with its mirror helicity, completing the WP1 Kármán vortex pursuit.",
                "fr": "Formule octogonale complète fermée sur 360° (J=20, 74 chaînons) couplée à son image en miroir, achevant la quête du WP1.",
                "zh-Hant": "完整閉合 360° 八角形公式（J=20，74 組連桿）配對鏡像反向螺旋，圓滿實現自 WP1 起追尋之卡門渦街雙渦機制。",
            },
        },
        {
            "id": "2.9.4.53",
            "task": "Task 2.9.4.53",
            "wp": "WP2",
            "updated_at": "2021",
            "is_new": False,
            "status": "interactive",
            "data_url": "data/wp2_baat_jaam_do.json",
            "formulas": ["formula-canonical", "formula-gimbal-wing"],
            "node_count": 34,
            "constraint_count": 5,
            "video_url": "https://goo.gl/kTnwRU",
            "github_url": "https://github.com/biosophia/Work-Plan-2-humans/tree/master/Task-2.9.4-KungFu-Baat-Jaam-Do",
            "cross_links": [],
            "title": {
                "en": "Kung Fu : Baat Jaam Do (Steps .6 – .12)",
                "fr": "Kung-fu : Baat Jaam Do (Pas .6 – .12)",
                "zh-Hant": "詠春八斬刀 (步法 .6 – .12)",
            },
            "desc": {
                "en": "8 sequential combat steps (Base, .6–.12) switching stance-foot COPY_LOCATION (foot_left ↔ foot_right → footwork) with double-blade coordination.",
                "fr": "8 étapes de déplacement (Base, .6–.12) basculant la contrainte d'appui (foot_left ↔ foot_right → footwork) avec maniement des deux lames.",
                "zh-Hant": "收錄 8 段連貫步法（Base 及 .6 至 .12），完整追蹤支撐腳（左足 ↔ 右足 → footwork）約束切換與雙刀協同軌跡。",
            },
        },
        {
            "id": "2.9.3",
            "task": "Task 2.9.3",
            "wp": "WP2",
            "updated_at": "2019",
            "is_new": False,
            "status": "interactive",
            "data_url": "data/wp2_biu_jee.json",
            "formulas": ["formula-canonical", "formula-gimbal-wing"],
            "node_count": 24,
            "constraint_count": 2,
            "video_url": None,
            "github_url": "https://github.com/biosophia/Work-Plan-2-humans/tree/master/Task-2.9.3-KungFu-Biu-Jee",
            "cross_links": [],
            "title": {
                "en": "Kung Fu : Biu Jee",
                "fr": "Kung-fu : Biu Jee",
                "zh-Hant": "詠春標指 (Biu Jee)",
            },
            "desc": {
                "en": "Wing Chun Biu Jee form with dual-arm linkage coupling and foot-grounding IK constraints.",
                "fr": "Forme Biu Jee du Wing Chun avec couplage des deux bras et contraintes IK d'ancrage au sol.",
                "zh-Hant": "詠春拳標指套路數理模型，具雙臂連桿耦合與足部接地 IK 約束。",
            },
        },
        {
            "id": "2.9.2",
            "task": "Task 2.9.2",
            "wp": "WP2",
            "updated_at": "2018",
            "is_new": False,
            "status": "interactive",
            "data_url": "data/wp2_pole_arms.json",
            "formulas": ["formula-canonical", "formula-gimbal-wing"],
            "node_count": 6,
            "constraint_count": 10,
            "video_url": None,
            "github_url": "https://github.com/biosophia/Work-Plan-2-humans/tree/master/Task-2.9.2-KungFu-Pole-Arms",
            "cross_links": [],
            "title": {
                "en": "Kung Fu : Pole Arms (Ventral / Lateral / Caudal)",
                "fr": "Kung-fu : Maniement du bâton (Ventral / Latéral / Caudal)",
                "zh-Hant": "中華武術長棍功 (腹／側／尾向階段)",
            },
            "desc": {
                "en": "3-directional martial pole mechanics (2.9.2.1 Ventral, 2.9.2.2 Lateral, 2.9.2.3.1 Caudal) with full-body closed-loop constraints.",
                "fr": "Mécanique de maniement du bâton en 3 directions (Ventral, Latéral, Caudal) avec contraintes en boucle fermée.",
                "zh-Hant": "涵蓋腹向、側向與尾向三個方位階段之長棍全身閉鏈約束數理模型。",
            },
        },
        {
            "id": "2.9.1",
            "task": "Task 2.9.1",
            "wp": "WP2",
            "updated_at": "2018",
            "is_new": False,
            "status": "interactive",
            "data_url": "data/wp2_chain_punch.json",
            "formulas": ["formula-canonical", "formula-gimbal-wing"],
            "node_count": 15,
            "constraint_count": 7,
            "video_url": None,
            "github_url": "https://github.com/biosophia/Work-Plan-2-humans/tree/master/Task-2.9.1-KungFu-Chopping-Chain-Punch",
            "cross_links": [],
            "title": {
                "en": "Kung Fu : Chopping Chain Punch",
                "fr": "Kung-fu : Poing en chaîne (Chopping Chain Punch)",
                "zh-Hant": "詠春連環日字衝拳",
            },
            "desc": {
                "en": "Early direct Formula-inheritance model coupling yaw/pitch spinal axis, punching arm, and 10 articulated finger rigs.",
                "fr": "Modèle fondateur à héritage direct de Formula reliant axe lacet/tangage, bras de frappe et 10 doigts articulés.",
                "zh-Hant": "早期直接繼承 Formula 之連環衝拳機構，串聯偏航／俯仰脊椎軸、擊拳臂與十指關節。",
            },
        },
        {
            "id": "2.8.1",
            "task": "Task 2.8.1",
            "wp": "WP2",
            "updated_at": "2020",
            "is_new": False,
            "status": "interactive",
            "data_url": "data/wp2_butterfly.json",
            "formulas": ["formula-canonical", "formula-gimbal-wing"],
            "node_count": 26,
            "constraint_count": 0,
            "video_url": "https://goo.gl/3RzstG",
            "github_url": "https://github.com/biosophia/Work-Plan-2-humans/tree/master/Task-2.8-Butterfly-Stroke",
            "cross_links": [],
            "title": {
                "en": "Swimming : Butterfly Stroke",
                "fr": "Natation : Papillon",
                "zh-Hant": "游泳：蝶式",
            },
            "desc": {
                "en": "In-phase bilateral arm sweep coupled with undulatory spine-pelvis dolphin wave; shoulder articulation shares the exact same Formula linkage mechanism as insect wing flight (WP6 → WP2 feedback).",
                "fr": "Mouvement bilatéral en phase des bras couplé à l'ondulation colonne-bassin ; l'articulation de l'épaule partage exactement la même mécanique Formula que le vol des insectes (rétroaction WP6 → WP2).",
                "zh-Hant": "雙臂同相位劃水結合脊椎與骨盆海豚式波浪推進；其肩關節採用與昆蟲飛翔完全相同之 Formula 連桿機構（WP6 → WP2 回饋突破）。",
            },
        },
        {
            "id": "2.7.1.33",
            "task": "Task 2.7.1.33",
            "wp": "WP2",
            "updated_at": "2020",
            "is_new": False,
            "status": "interactive",
            "data_url": "data/wp2_breast_stroke.json",
            "formulas": ["formula-canonical", "formula-gimbal-wing"],
            "node_count": 28,
            "constraint_count": 0,
            "video_url": "https://bit.ly/3aqazX0",
            "github_url": "https://github.com/biosophia/Work-Plan-2-humans/tree/master/Task-2.7-Breast-Stroke",
            "cross_links": [],
            "title": {
                "en": "Swimming : Breast Stroke",
                "fr": "Natation : Brasse",
                "zh-Hant": "游泳：蛙式",
            },
            "desc": {
                "en": "Symmetric cyclic arm pull and whip-kick phase coordination; both shoulder sweep and breaststroke hip-opening rotation apply the same Formula mechanism as insect flight (WP6 → WP2 feedback).",
                "fr": "Coordination cyclique symétrique des bras et du ciseau de jambes ; le mouvement de l'épaule et l'ouverture de la hanche en brasse appliquent la même mécanique Formula que le vol des insectes (rétroaction WP6 → WP2).",
                "zh-Hant": "對稱週期性手臂劃水與雙腿蹬夾相位協調；其肩部動作與蛙式開胯之髖關節運動皆運用與昆蟲飛翔相同之 Formula 機構（WP6 → WP2 回饋突破）。",
            },
        },
        {
            "id": "2.6.1",
            "task": "Task 2.6.1",
            "wp": "WP2",
            "updated_at": "2019",
            "is_new": False,
            "status": "interactive",
            "data_url": "data/wp2_front_crawl.json",
            "formulas": ["formula-canonical", "formula-gimbal-wing"],
            "node_count": 27,
            "constraint_count": 0,
            "video_url": "https://goo.gl/MpI1po",
            "github_url": "https://github.com/biosophia/Work-Plan-2-humans/tree/master/Task-2.6-Front-Crawl",
            "cross_links": [],
            "title": {
                "en": "Swimming : Front Crawl",
                "fr": "Natation : Crawl",
                "zh-Hant": "游泳：自由式",
            },
            "desc": {
                "en": "180° anti-phase alternating arm stroke with axial body roll and flutter kick; shoulder rotation applies the exact same Formula linkage mechanism as insect wing flight (WP6 → WP2 feedback).",
                "fr": "Alternance des bras en opposition de phase à 180°, roulis axial et battements ; la rotation de l'épaule applique exactement la même mécanique Formula que le vol des insectes (rétroaction WP6 → WP2).",
                "zh-Hant": "雙臂 180° 反相位交替劃水配合體軸滾轉與打水；其肩關節旋轉採用與昆蟲飛翔完全相同之 Formula 連桿機構（WP6 → WP2 回饋突破）。",
            },
        },
        {
            "id": "2.5",
            "task": "Task 2.5",
            "wp": "WP2",
            "updated_at": "2024-07-12",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-canonical"],
            "node_count": 12,
            "constraint_count": 0,
            "video_url": "https://goo.gl/MnUWgX",
            "github_url": "https://github.com/biosophia/Work-Plan-2-humans",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Hands : Automatism in Orthopedics",
                "fr": "Mains : Automatisme en orthopédie",
                "zh-Hant": "手部骨科自動連動機構",
            },
            "desc": {
                "en": "Five-digit recursive phalanx curl and opposable thumb linkage derived from Formula.",
                "fr": "Flexion récursive des cinq doigts et opposition du pouce dérivées de Formula.",
                "zh-Hant": "由 Formula 衍生之五指指骨遞迴屈伸與拇指對掌連動機構。",
            },
        },
        {
            "id": "2.4",
            "task": "Task 2.4",
            "wp": "WP2",
            "updated_at": "2024-05-18",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-canonical"],
            "node_count": 13,
            "constraint_count": 0,
            "video_url": "http://goo.gl/0OqMXi",
            "github_url": "https://github.com/biosophia/Work-Plan-2-humans",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Feminine Walking",
                "fr": "Marche féminine",
                "zh-Hant": "女性步態模擬",
            },
            "desc": {
                "en": "Pelvic counter-rotation and subtle center-of-mass phase tuning in human gait.",
                "fr": "Contre-rotation pelvienne et réglage fin de phase du centre de gravité.",
                "zh-Hant": "骨盆反向旋轉與重心相位微調之人類步行變化模型。",
            },
        },
        {
            "id": "2.3",
            "task": "Task 2.3",
            "wp": "WP2",
            "updated_at": "2024-04-08",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-canonical"],
            "node_count": 13,
            "constraint_count": 0,
            "video_url": "http://goo.gl/tSKt14",
            "github_url": "https://github.com/biosophia/Work-Plan-2-humans",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Funkyman Running",
                "fr": "Course « Funkyman »",
                "zh-Hant": "律動奔跑 (Funkyman Running)",
            },
            "desc": {
                "en": "Expressive rhythmic running demonstrating phase-offset variation in Formula.",
                "fr": "Course rythmique expressive illustrant la variation de déphasage dans Formula.",
                "zh-Hant": "展現 Formula 相位偏移變化與節奏感之奔跑數理模型。",
            },
        },
        {
            "id": "2.2",
            "task": "Task 2.2",
            "wp": "WP2",
            "updated_at": "2024-03-02",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-canonical"],
            "node_count": 13,
            "constraint_count": 0,
            "video_url": "http://goo.gl/xsq9Mg",
            "github_url": "https://github.com/biosophia/Work-Plan-2-humans",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "The Walk",
                "fr": "La Marche",
                "zh-Hant": "標準步行 (The Walk)",
            },
            "desc": {
                "en": "Foundational bipedal walking model built purely from constant-velocity crank inputs.",
                "fr": "Modèle fondamental de marche bipède construit uniquement par manivelles à vitesse constante.",
                "zh-Hant": "純粹以等角速度曲柄輸入建構之雙足步行基礎模型。",
            },
        },
        {
            "id": "3.1",
            "task": "Task 3.1",
            "wp": "WP3",
            "updated_at": "2024-02-14",
            "is_new": False,
            "status": "interactive",
            "data_url": "data/wp3_equestrianism.json",
            "formulas": ["formula-canonical", "formula-gimbal-wing"],
            "node_count": 15,
            "constraint_count": 0,
            "video_url": "https://varipon.com/index.php/work-plan-3/task-31/",
            "github_url": "https://github.com/biosophia/Work-Plan-3-multi-legs/tree/master/Task-3.1-Equestrianism",
            "site_url": "https://varipon.com/index.php/work-plan-3/task-31/",
            "cross_links": [],
            "title": {
                "en": "Equestrianism (6 Gaits + Jump)",
                "fr": "Équitation (6 allures + saut)",
                "zh-Hant": "馬術步態 (六種步法與跳躍)",
            },
            "desc": {
                "en": "Walk, step pace, pace, trot, canter, gallop, and jump generated by phase shifts across four limbs.",
                "fr": "Pas, amble rompu, amble, trot, galop de chasse, grand galop et saut par déphasage des membres.",
                "zh-Hant": "透過四肢曲柄相位差切換慢步、側對步、快步、跑步、襲步與跳躍。",
            },
        },
        {
            "id": "3.2",
            "task": "Task 3.2",
            "wp": "WP3",
            "updated_at": "2024-01-19",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-canonical"],
            "node_count": 15,
            "constraint_count": 0,
            "video_url": "http://goo.gl/MYirCz",
            "github_url": "https://github.com/biosophia/Work-Plan-3-multi-legs",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Leopard Running",
                "fr": "Course du léopard",
                "zh-Hant": "獵豹奔馳模擬",
            },
            "desc": {
                "en": "High-flexion spine bounding and rotary gallop kinematics in felines.",
                "fr": "Flexion vertébrale ample et galop rotatoire félin.",
                "zh-Hant": "貓科動物脊椎大幅屈伸與旋轉襲步動力學模擬。",
            },
        },
        {
            "id": "9.4",
            "task": "Task 9.4",
            "wp": "WP9",
            "updated_at": "2023-11-28",
            "is_new": False,
            "status": "interactive",
            "data_url": "data/wp9_bats.json",
            "formulas": ["formula-canonical", "formula-divine", "formula-gimbal-wing"],
            "node_count": 4,
            "constraint_count": 0,
            "video_url": "https://goo.gl/fiS1kK",
            "github_url": "https://github.com/biosophia/Work-Plan-9-divine-flight/tree/master/Task-9.4-Bats",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Bats : Thrust & Lift Modes",
                "fr": "Chauves-souris : poussée et portance",
                "zh-Hant": "蝙蝠飛翔：推力與升力模式",
            },
            "desc": {
                "en": "Minimal 4-class architecture (Formula, Arm, Shoulder, Body) producing thrust and lift regimes.",
                "fr": "Architecture minimale à 4 classes générant poussée et portance (minimal / mean / impact).",
                "zh-Hant": "僅以 4 類骨架組件重現蝙蝠推力與最小／平均／衝擊升力飛行狀態。",
            },
        },
        {
            "id": "9.2",
            "task": "Task 9.2",
            "wp": "WP9",
            "updated_at": "2023-10-10",
            "is_new": False,
            "status": "interactive",
            "data_url": "data/wp9_damselfly.json",
            "formulas": ["formula-canonical", "formula-divine", "formula-gimbal-wing"],
            "node_count": 3,
            "constraint_count": 0,
            "video_url": "https://bit.ly/3leonJ6",
            "github_url": "https://github.com/biosophia/Work-Plan-9-divine-flight/tree/master/Task-9.2-Damselflies",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Dragonflies & Damselflies : Thrust",
                "fr": "Libellules et demoiselles : poussée",
                "zh-Hant": "蜻蜓與豆娘飛翔：推力機構",
            },
            "desc": {
                "en": "Minimal 3-class model (Formula, Wing, Body) demonstrating tandem-wing thrust phase coupling.",
                "fr": "Modèle minimal à 3 classes illustrant le couplage de phase des ailes en tandem.",
                "zh-Hant": "極簡 3 類結構展現前後雙翼相位耦合推進機構。",
            },
        },
        {
            "id": "9.3",
            "task": "Task 9.3",
            "wp": "WP9",
            "updated_at": "2023-08-22",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-canonical", "formula-divine"],
            "node_count": 4,
            "constraint_count": 0,
            "video_url": "https://goo.gl/gavztu",
            "github_url": "https://github.com/biosophia/Work-Plan-9-divine-flight",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Bees : Hovering & Figure-8 Wing Stroke",
                "fr": "Abeilles : vol stationnaire en 8",
                "zh-Hant": "蜜蜂振翅：八字形懸停軌跡",
            },
            "desc": {
                "en": "High-frequency figure-8 wingtip locus emerging directly from planar crank rotation.",
                "fr": "Trajectoire en huit de l'extrémité alaire issue directement d'une rotation planaire.",
                "zh-Hant": "由平面曲柄等速旋轉自然湧現之高頻八字形翼尖懸停軌跡。",
            },
        },
        {
            "id": "9.5",
            "task": "Task 9.5",
            "wp": "WP9",
            "updated_at": "2023-06-15",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-canonical", "formula-divine"],
            "node_count": 4,
            "constraint_count": 0,
            "video_url": "https://goo.gl/tSKkN0",
            "github_url": "https://github.com/biosophia/Work-Plan-9-divine-flight",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Hummingbirds & Airfoil",
                "fr": "Colibris et profil aérodynamique",
                "zh-Hant": "蜂鳥懸停與翼型機構",
            },
            "desc": {
                "en": "Symmetric supination/pronation airfoil pitching in sustained avian hovering.",
                "fr": "Tangage symétrique de supination/pronation en vol stationnaire aviaire.",
                "zh-Hant": "鳥類持續懸停中對稱回轉翼面俯仰運動模擬。",
            },
        },
        {
            "id": "9.6",
            "task": "Task 9.6",
            "wp": "WP9",
            "updated_at": "2023-05-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-canonical", "formula-octagonal", "formula-divine"],
            "node_count": 4,
            "constraint_count": 0,
            "video_url": "http://goo.gl/O3Tm0N",
            "github_url": "https://github.com/biosophia/Work-Plan-9-divine-flight",
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Natural Airfoil & Alternative Formula",
                "fr": "Profil naturel et formule alternative",
                "zh-Hant": "自然翼型與替代公式",
            },
            "desc": {
                "en": "Generalized vortex-linkage airfoil synthesis and alternative Formula parameterization.",
                "fr": "Synthèse généralisée de profils tourbillonnaires et paramétrisation alternative.",
                "zh-Hant": "自然渦流翼型合成與替代 Formula 參數化探索。",
            },
        },
        # --- WP10 Molecular Machines ---
        {
            "id": "10.2",
            "task": "Task 10.2",
            "wp": "WP10",
            "updated_at": "2020-03-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-canonical", "formula-divine"],
            "node_count": 6,
            "constraint_count": 2,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Myosin (Linear Molecular Motor)",
                "fr": "Myosine (Moteur moléculaire linéaire)",
                "zh-Hant": "肌球蛋白 (分子線性馬達)",
            },
            "desc": {
                "en": "Stepwise actin-walking power stroke modeled via Formula angular-crank transduction at molecular scale.",
                "fr": "Cycle de marche sur actine modélisé par transduction à manivelle Formula à l'échelle moléculaire.",
                "zh-Hant": "以 Formula 定角速度曲柄傳動機構模擬細胞內肌球蛋白沿肌動蛋白步進之動力衝程。",
            },
        },
        {
            "id": "10.1",
            "task": "Task 10.1",
            "wp": "WP10",
            "updated_at": "2019-06-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-octagonal", "formula-divine"],
            "node_count": 8,
            "constraint_count": 3,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "ATP Synthase (Rotary Biomotor)",
                "fr": "ATP synthase (Moteur rotatif moléculaire)",
                "zh-Hant": "ATP 合成酶 (分子旋轉馬達)",
            },
            "desc": {
                "en": "Rotary F0F1 proton-driven biomotor modeled with continuous crank symmetry, completing WP1–WP10 unification.",
                "fr": "Biomoteur rotatif F0F1 modélisé par symétrie continue, parachevant l'unification des plans WP1–WP10.",
                "zh-Hant": "運用連續曲柄對稱性建構 F0F1 質子驅動旋轉分子馬達，完成宏觀至微觀全十項工作計畫之大一統。",
            },
        },
        # --- WP8 Fishes Fins ---
        {
            "id": "8.7",
            "task": "Task 8.7",
            "wp": "WP8",
            "updated_at": "2017-04-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-canonical", "formula-diamond"],
            "node_count": 16,
            "constraint_count": 0,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Jellyfishes (Bell Pulsation)",
                "fr": "Méduses (Pulsation de l'ombrelle)",
                "zh-Hant": "水母 (傘體脈動推進)",
            },
            "desc": {
                "en": "Radial symmetric contraction-expansion vortex propulsion derived from WP7/WP8 wave kinematics.",
                "fr": "Propulsion tourbillonnaire à symétrie radiale issue de la cinématique ondulatoire WP7/WP8.",
                "zh-Hant": "源自 WP7／WP8 波動機構之徑向對稱傘體收縮舒張渦流推進模擬。",
            },
        },
        {
            "id": "6.5",
            "task": "Task 6.5",
            "wp": "WP6",
            "updated_at": "2016-11-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-diamond"],
            "node_count": 8,
            "constraint_count": 2,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "The Diamond Rhombus Configuration",
                "fr": "Configuration en losange (Diamond Rhombus)",
                "zh-Hant": "菱形幾何構型 (Diamond Rhombus)",
            },
            "desc": {
                "en": "Dual-axis diamond-rhombus structural reduction revealing hidden symmetry inside the linkage cascade.",
                "fr": "Réduction structurale en losange révélant la symétrie cachée au sein de la cascade de liaisons.",
                "zh-Hant": "揭示連桿級聯內蘊對稱性之菱形結構幾何約化配置。",
            },
        },
        {
            "id": "6.4",
            "task": "Task 6.4",
            "wp": "WP6",
            "updated_at": "2016-10-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-diamond"],
            "node_count": 6,
            "constraint_count": 0,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Flow of Trigonometric Functions",
                "fr": "Flux des fonctions trigonométriques",
                "zh-Hant": "三角函數流動幾何推導",
            },
            "desc": {
                "en": "Harmonic trigonometric flow emerging purely from uniform angular rotation without sinusoidal keyframes.",
                "fr": "Flux trigonométrique harmonique émergeant d'une rotation uniforme sans courbes sinusoïdales précalculées.",
                "zh-Hant": "不仰賴正弦關鍵影格、純粹由等角速度旋轉自然湧現之三角函數波動幾何推導。",
            },
        },
        {
            "id": "6.3",
            "task": "Task 6.3",
            "wp": "WP6",
            "updated_at": "2016-09-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-diamond"],
            "node_count": 8,
            "constraint_count": 4,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Method Using Inverse Kinematics",
                "fr": "Méthode par cinématique inverse",
                "zh-Hant": "逆向運動學求解法 (IK Method)",
            },
            "desc": {
                "en": "Closed-loop planar IK construction solving multi-stage four-bar chains natively inside Blender.",
                "fr": "Construction IK planaire en boucle fermée résolvant les chaînes à 4 barres dans Blender.",
                "zh-Hant": "於 Blender 內部原生以二節閉環逆向運動學求解多階四連桿之數值建構法。",
            },
        },
        {
            "id": "6.1a",
            "task": "Task 6.1a",
            "wp": "WP6",
            "updated_at": "2016-06-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-divine"],
            "node_count": 12,
            "constraint_count": 4,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "The Divine Formula (Nested ω1 & ω2)",
                "fr": "La Formule divine (Imbrication ω1 & ω2)",
                "zh-Hant": "神聖公式 (ω1 與 ω2 嵌套機制)",
            },
            "desc": {
                "en": "WP9 Divine Flight feedback into WP6: nesting limb/wing mechanism ω1 inside body mechanism ω2.",
                "fr": "Rétroaction du WP9 dans le WP6 : imbrication du mécanisme des ailes ω1 et du corps ω2.",
                "zh-Hant": "WP9 神聖飛翔研究回饋 WP6 之結晶：將四肢／羽翼機構 ω1 與軀幹機構 ω2 構成嵌套比例關係。",
            },
        },
        {
            "id": "8.6",
            "task": "Task 8.6",
            "wp": "WP8",
            "updated_at": "2015-08-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-canonical", "formula-diamond"],
            "node_count": 14,
            "constraint_count": 0,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Schinderhannes bartelsi (Devonian Radiodont)",
                "fr": "Schinderhannes bartelsi (Radiodonte)",
                "zh-Hant": "巴特爾斯申德漢斯蝦 (泥盆紀放射齒目)",
            },
            "desc": {
                "en": "Devonian swimming appendage flap kinematics reconstructed using WP8 traveling fin-wave links.",
                "fr": "Cinématique natatoire dévonienne reconstruite par ondes de nageoires WP8.",
                "zh-Hant": "運用 WP8 波狀鰭連桿重現泥盆紀古生物游泳附肢推進運動學。",
            },
        },
        {
            "id": "8.5",
            "task": "Task 8.5",
            "wp": "WP8",
            "updated_at": "2015-03-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-canonical", "formula-diamond"],
            "node_count": 12,
            "constraint_count": 0,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Angel Fishes (Dorsal & Anal Undulation)",
                "fr": "Poissons-anges (Ondulation dorsale)",
                "zh-Hant": "神仙魚 (背鰭與臀鰭波動)",
            },
            "desc": {
                "en": "High-maneuverability median-fin wave synchronization via WP6 linkage phase offsets.",
                "fr": "Synchronisation des nageoires impaires haute maniabilité par déphasage WP6.",
                "zh-Hant": "透過 WP6 連桿相位差達成極高機動性之神仙魚背臀鰭協同波動。",
            },
        },
        {
            "id": "8.4",
            "task": "Task 8.4",
            "wp": "WP8",
            "updated_at": "2014-08-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-canonical", "formula-diamond"],
            "node_count": 12,
            "constraint_count": 0,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Sea Turtles (Flipper Lift Stroke)",
                "fr": "Tortues marines (Nage par portance)",
                "zh-Hant": "海龜 (前肢翼型划水)",
            },
            "desc": {
                "en": "Sub-aqueous figure-8 flipper foil stroke bridging WP8 marine fins and WP9 avian/insect flight.",
                "fr": "Trajectoire sous-marine en huit reliant les nageoires WP8 au vol WP9.",
                "zh-Hant": "水下八字形前鰭划動軌跡，成為連接 WP8 魚鰭與 WP9 振翅飛行之關鍵橋樑。",
            },
        },
        {
            "id": "8.2",
            "task": "Task 8.2",
            "wp": "WP8",
            "updated_at": "2014-03-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-canonical", "formula-diamond"],
            "node_count": 26,
            "constraint_count": 0,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Anomalocaris (Cambrian Metachronal Lobes)",
                "fr": "Anomalocaris (Lobes métachronaux)",
                "zh-Hant": "奇蝦 (寒武紀異時側葉波浪)",
            },
            "desc": {
                "en": "Bilateral swimming flaps propagating metachronal waves directly adapted from WP7 serpent cascade.",
                "fr": "Volets natatoires bilatéraux propageant des ondes métachronales issues du WP7.",
                "zh-Hant": "將 WP7 蛇行級聯移植至寒武紀奇蝦兩側葉片之雙邊異時波推進模擬。",
            },
        },
        {
            "id": "8.3",
            "task": "Task 8.3",
            "wp": "WP8",
            "updated_at": "2013-11-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-canonical", "formula-diamond"],
            "node_count": 18,
            "constraint_count": 0,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Largehead Hairtails (Ribbon Fin Wave)",
                "fr": "Poissons-sabres (Nageoire en ruban)",
                "zh-Hant": "白帶魚 (帶狀背鰭行波)",
            },
            "desc": {
                "en": "High-aspect dorsal ribbon fin wave maintaining stationary body alignment during agile reversal.",
                "fr": "Onde de nageoire rubanée dorsale permettant l'inversion agile à corps stable.",
                "zh-Hant": "高展弦比帶狀背鰭行波推進，展現軀幹保持穩定下之靈敏進退機制。",
            },
        },
        {
            "id": "8.1",
            "task": "Task 8.1",
            "wp": "WP8",
            "updated_at": "2013-07-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-canonical", "formula-diamond"],
            "node_count": 18,
            "constraint_count": 0,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Rays (Rajiform Pectoral Wave)",
                "fr": "Raies (Onde pectorale rajiforme)",
                "zh-Hant": "鰩魚 (胸鰭波浪推進)",
            },
            "desc": {
                "en": "First WP8 application turning WP7 serpent undulation into sweeping lateral pectoral fin waves.",
                "fr": "Première application WP8 convertissant l'ondulation WP7 en nageoires pectorales ondulantes.",
                "zh-Hant": "WP8 首項代表作：成功將 WP7 蛇行機制轉化為鰩魚寬大胸鰭之左右行波推進。",
            },
        },
        {
            "id": "7.1",
            "task": "Task 7.1",
            "wp": "WP7",
            "updated_at": "2013-04-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["formula-canonical", "formula-diamond"],
            "node_count": 24,
            "constraint_count": 0,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Serpent Crawling (Post-Formula Undulation)",
                "fr": "Reptation du serpent (Ondulation post-Formule)",
                "zh-Hant": "蛇類蜿蜒推進 (Formula 衍生首作)",
            },
            "desc": {
                "en": "Landmark post-Formula invention generating lateral serpenoid wave motion from cascaded constant-velocity linkages.",
                "fr": "Invention charnière post-Formule générant l'onde serpenoïde à partir de liaisons en cascade à vitesse constante.",
                "zh-Hant": "發現 WP6 公式後首項里程碑發明：純粹透過串聯定速曲柄級聯生成流暢蛇行橫波。",
            },
        },
        {
            "id": "5.1",
            "task": "Task 5.1",
            "wp": "WP5",
            "updated_at": "2012-09-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["fundamental-theorem", "formula-gimbal-wing"],
            "node_count": 14,
            "constraint_count": 0,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Falcon Flapping (Pre-Formula Avian Flight)",
                "fr": "Vol du faucon (Vol aviaire pré-Formule)",
                "zh-Hant": "隼鳥振翅飛行 (Formula 前期)",
            },
            "desc": {
                "en": "Avian wingstroke simulation developed prior to WP6, immediately preceding the Anamnesis breakthrough.",
                "fr": "Simulation du battement d'aile développée avant le WP6, prélude immédiat à l'Anamnèse.",
                "zh-Hant": "於 WP6 公式發現前完成之猛禽振翅飛行模型，為「想起」頓悟前夕之關鍵作品。",
            },
        },
        {
            "id": "4.1",
            "task": "Task 4.1",
            "wp": "WP4",
            "updated_at": "2012-05-01",
            "is_new": False,
            "status": "catalog",
            "data_url": None,
            "formulas": ["fundamental-theorem"],
            "node_count": 12,
            "constraint_count": 0,
            "video_url": None,
            "github_url": None,
            "site_url": "https://varipon.com/index.php/art-work-plan/",
            "cross_links": [],
            "title": {
                "en": "Fish Swimming (Pre-Formula Axial Carangiform)",
                "fr": "Nage du poisson (Carangiforme pré-Formule)",
                "zh-Hant": "魚類游動模擬 (Formula 前期)",
            },
            "desc": {
                "en": "Pre-Formula axial tail-fin propulsion mechanism preceding the unified serpent & fin cascade of WP6–WP8.",
                "fr": "Mécanisme axial de nageoire caudale antérieur à la cascade unifiée des WP6–WP8.",
                "zh-Hant": "WP6 統一公式誕生前所發明之魚類尾鰭軸向擺動推進機構。",
            },
        },
    ]

    # Normalize all model dates to 4-digit year ("YYYY"), preferring exact .py Copyright years
    fallback_years = {
        "1.1": "2010", "1.2": "2011",
        "2.2": "2011", "2.3": "2011", "2.4": "2012", "2.5": "2015",
        "2.6.1": "2019", "2.7.1.33": "2020", "2.8.1": "2020",
        "2.9.1": "2018", "2.9.2": "2018", "2.9.3": "2019", "2.9.4.53": "2021",
        "2.1.2.9": "2020", "2.1.3": "2023", "2.10.2.2": "2022",
        "3.2": "2012", "4.1": "2012", "5.1": "2012",
        "6.1a": "2016", "6.2": "2018", "6.3": "2016", "6.4": "2016", "6.5": "2016",
        "7.1": "2013",
        "8.1": "2013", "8.2": "2014", "8.3": "2013", "8.4": "2014", "8.5": "2015", "8.6": "2015", "8.7": "2017",
        "9.3": "2017", "9.5": "2017", "9.6": "2018",
        "10.1": "2019", "10.2": "2020",
    }
    py_years = detect_py_copyright_years()
    post_formula_wp2_ids = {
        "2.1.2.9", "2.1.3",
        "2.6.1", "2.7.1.33", "2.8.1",
        "2.9.2", "2.9.3", "2.9.4.53",
        "2.10.1.3", "2.10.2.2",
    }
    for m in models:
        mid = m["id"]
        if mid in post_formula_wp2_ids:
            m["epoch"] = "post"
        if wp2_meta and mid in wp2_meta:
            m["node_count"] = wp2_meta[mid]["node_count"]
            m["constraint_count"] = wp2_meta[mid]["constraint_count"]
            m["status"] = "interactive"
        if mid in py_years:
            m["updated_at"] = py_years[mid]
        elif mid in fallback_years:
            m["updated_at"] = fallback_years[mid]
        else:
            m["updated_at"] = str(m["updated_at"])[:4]
        yt_id = YOUTUBE_IDS.get(mid)
        if yt_id:
            m["youtube_id"] = yt_id
            m["video_url"] = f"https://youtu.be/{yt_id}"

    for pf in pinned_formulas:
        yt_id = YOUTUBE_IDS.get(pf["id"])
        if yt_id:
            pf["youtube_id"] = yt_id
            pf["video_url"] = f"https://youtu.be/{yt_id}"

    wg_yt = YOUTUBE_IDS.get("webgl-lab")
    if wg_yt:
        webgl_lab["youtube_id"] = wg_yt
        webgl_lab["video_url"] = f"https://youtu.be/{wg_yt}"

    return {
        "schema": "bfea_catalog_v1",
        "project": "BIOSOPHIA / BFEA",
        "homepage": "https://biosophia.org/",
        "github_org": "https://github.com/biosophia",
        "license": {
            "software": "MIT License",
            "content": "CC BY 3.0",
            "copyright": "Copyright (c) 2026 Biosophia",
        },
        "pinned_formulas": pinned_formulas,
        "work_plans": work_plans,
        "lineage_links": lineage_links,
        "webgl_lab": webgl_lab,
        "models": models,
    }


def compact_driver_shot_for_bootstrap(ir: Dict[str, Any]) -> Dict[str, Any]:
    """Lossless compact representation of driver_shot.json for offline bootstrap embedding."""
    ds = ir["phases"]["downswing"]
    bs = ir["phases"]["backswing"]
    bs_nodes = {n["id"]: n for n in bs["nodes"]}

    bone_lists: Dict[tuple, str] = {}
    for n in ds["nodes"]:
        k = tuple(n["internal"]["bones"])
        if k not in bone_lists:
            bone_lists[k] = f"b{len(bone_lists)}"

    compact_nodes = []
    for n in ds["nodes"]:
        bn = bs_nodes[n["id"]]
        if n["node_kind"] == "ui_control":
            compact_nodes.append([
                n["id"], n["var_name"], n["node_kind"], n["class_name"], n["formula_category"],
                n["params"]["sliders"], n["params"]["fcurves"], bn["params"]["fcurves"],
            ])
        else:
            compact_nodes.append([
                n["id"], n["var_name"], n["builder_group"], n["anatomical_group"],
                n["class_name"], n["base_class"], n["formula_category"],
                1 if n["is_guide"] else 0, 1 if n["build_links"] else 0, n["joint_link_scale_factor"],
                n["move"], n["part"], n["helicity"],
                n["params"]["A"], n["params"]["P"],
                [n["params"]["start_deg"], n["params"]["end_deg"], [[m["frame"], m["angle_deg"]] for m in n["params"]["mid_keyframes"]]],
                [bn["params"]["start_deg"], bn["params"]["end_deg"], [[m["frame"], m["angle_deg"]] for m in bn["params"]["mid_keyframes"]]],
                bone_lists[tuple(n["internal"]["bones"])],
                n["internal"]["internal_iks"],
            ])

    compact_edges = []
    for e in ds["edges"]:
        if e["edge_kind"] == "parent_bone":
            compact_edges.append(["p", e["id"], e["source"], e["target"], e["source_bone"], e["local_offset"], e["local_rot_deg"]])
        elif e["edge_kind"] == "external_constraint":
            compact_edges.append(["e", e["id"], e["type"], e["name"], e["source"], e["target"], e["source_bone"], e["target_bone"], e["influence"], e.get("pole_target"), e.get("pole_subtarget"), e.get("pole_angle_deg")])
        else:
            compact_edges.append(["u", e["id"], e["source"], e["target"], e["source_bone"], e["target_bone"], e["target_constraint"], e["expression"], e["track_length"], e["keyframes"], bs["edges"][-1]["keyframes"]])

    return {
        "bone_sets": {v: list(k) for k, v in bone_lists.items()},
        "nodes": compact_nodes,
        "edges": compact_edges,
    }


def build_all() -> Dict[str, Any]:
    VIEWER_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Driver Shot graph IR
    phases: Dict[str, Any] = {cfg["key"]: parse_phase_file(cfg) for cfg in PHASES_CONFIG}
    phase_diff = compute_phase_diff(phases["downswing"], phases["backswing"])
    driver_shot_ir = {
        "schema": "bfea_graph_v1",
        "project": "BIOSOPHIA / BFEA Voluntary Movement Models",
        "model_family": "2.10.1.3 Integrated - Swinging : Driver shot",
        "phases": phases,
        "phase_diff": phase_diff,
    }
    ds_path = DATA_DIR / "driver_shot.json"
    ds_path.write_text(json.dumps(driver_shot_ir, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Wrote {ds_path}")

    # 2. Formula IRs (Canonical J=6 & Octagonal Full Karman Twin-Vortex J=20)
    proof_61 = {
        "id": "proof-61",
        "title": {
            "en": "Base Formula Construction (Task 6.1)",
            "fr": "Procédé de construction (Task 6.1)",
            "zh-Hant": "基本公式作圖法 (Task 6.1)",
        },
        "img": "assets/docs/procede_construction_61.png",
        "pdf": "assets/docs/Procede_de_construction.pdf",
        "geogebra_url": "https://www.geogebra.org/classic/efgrrkhh",
    }
    proof_62 = {
        "id": "proof-62",
        "title": {
            "en": "Octagonal Construction (Task 6.2)",
            "fr": "Procédé octogonal (Task 6.2)",
            "zh-Hant": "八角連桿作圖法 (Task 6.2)",
        },
        "img": "assets/docs/procede_construction_octagonal_62.png",
        "pdf": "assets/docs/Procede_de_construction_du_bras_octogonal.pdf",
        "geogebra_url": "https://www.geogebra.org/classic/kk78r4hz",
    }
    silver_note = {
        "en": "Silver Ratio δ_S = 1 + √2 · C = δ_S·B, D = √2·C, E = δ_S·C (Cardioid-like coupler trajectory)",
        "fr": "Nombre d'argent δ_S = 1 + √2 · C = δ_S·B, D = √2·C, E = δ_S·C (courbe de bielle proche d'une cardioïde)",
        "zh-Hant": "白銀比 δ_S = 1 + √2 · C = δ_S·B, D = √2·C, E = δ_S·C（連桿軌跡趨近心臟線 Cardioid）",
    }

    f_canon = generate_formula_ir(
        "formula-canonical",
        {"en": "Canonical Formula (J=6)", "fr": "Formule canonique (J=6)", "zh-Hant": "基本四連桿公式 (J=6)"},
        {"en": "Standard 6-stage recursive four-bar linkage (-45° spiral)", "fr": "Liaison récursive à 4 barres à 6 étages (spirale à -45°)", "zh-Hant": "標準六階平面四連桿遞迴幾何機構（-45° 對數螺線）"},
        J=6,
        twin_vortex=False,
    )
    f_canon["youtube_id"] = YOUTUBE_IDS.get("formula-canonical")
    f_canon["math_proof"] = {"primary": proof_61, "secondary": proof_62, "silver_ratio_note": silver_note}
    f_oct = generate_formula_ir(
        "formula-octagonal",
        {"en": "Octagonal Full Formula · Kármán Twin-Vortex (J=20)", "fr": "Formule octogonale complète · Double tourbillon (J=20)", "zh-Hant": "八角完全版公式 · 卡門渦街雙渦機構 (J=20)"},
        {"en": "Closed 360° star-octagon (J=20, 74 links) paired with counter-rotating mirror helicity", "fr": "Octogone étoilé fermé sur 360° (J=20, 74 chaînons) avec hélicité jumelle contrarotative", "zh-Hant": "完整閉合 360° 八角星形機構（J=20，74 組連桿）配對反向鏡像螺旋，呈雙渦推進動態"},
        J=20,
        twin_vortex=True,
    )
    f_oct["youtube_id"] = YOUTUBE_IDS.get("formula-octagonal")
    f_oct["math_proof"] = {"primary": proof_62, "secondary": proof_61, "silver_ratio_note": silver_note}
    inject_formula_hi(f_canon, f_oct)
    inject_formula_ar(f_canon, f_oct)
    (DATA_DIR / "formula_canonical.json").write_text(json.dumps(f_canon, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "formula_octagonal.json").write_text(json.dumps(f_oct, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Wrote formula_canonical.json (J=6, {len(f_canon['links'])} links) & formula_octagonal.json (J=20, {len(f_oct['links'])} links)")

    # 3. Extract all WP2 + WP3 + WP9 model families + master catalog & 5-language documents
    _, wp2_compact, wp2_meta = extract_wp2_models(DATA_DIR)
    _, wp3_compact, wp3_meta = extract_wp3_models(DATA_DIR)
    _, wp9_compact, wp9_meta = extract_wp9_models(DATA_DIR)
    catalog = inject_catalog_ar(inject_catalog_hi(build_catalog(wp2_meta={**wp2_meta, **wp3_meta, **wp9_meta})))
    cat_path = VIEWER_DIR / "catalog.json"
    cat_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Wrote {cat_path} ({len(catalog['pinned_formulas'])} formulas, {len(catalog['work_plans'])} WPs, {len(catalog['models'])} models)")

    docs = build_documents()
    docs_path = DATA_DIR / "documents.json"
    docs_path.write_text(json.dumps(docs, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Wrote {docs_path} ({len([k for k in docs if k != 'schema'])} documents)")

    # 4. Bundle index.html if viewer_template.html exists
    tpl_path = VIEWER_DIR / "viewer_template.html"
    out_html = VIEWER_DIR / "index.html"
    if tpl_path.exists():
        compact_models = {
            "2.10.1.3": compact_driver_shot_for_bootstrap(driver_shot_ir),
            **wp2_compact,
            **wp3_compact,
            **wp9_compact,
        }
        bootstrap = {
            "catalog": catalog,
            "documents": docs,
            "formulas": {
                "formula-canonical": f_canon,
                "formula-octagonal": f_oct,
            },
            "compact_models": compact_models,
        }
        safe_json = json.dumps(bootstrap, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        bundled = tpl_path.read_text(encoding="utf-8").replace("__BFEA_BOOTSTRAP_PLACEHOLDER__", safe_json)
        out_html.write_text(bundled, encoding="utf-8")
        print(f"[OK] Bundled standalone HTML: {out_html} ({len(bundled)} bytes)")
    else:
        print(f"[Notice] {tpl_path} not found yet; skipped HTML bundling.")

    return {"catalog": catalog, "driver_shot": driver_shot_ir, "formula_canonical": f_canon, "formula_octagonal": f_oct}


if __name__ == "__main__":
    build_all()

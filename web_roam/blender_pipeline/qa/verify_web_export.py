# -*- coding: utf-8 -*-
"""
M1 QA：验证 Web 导出产物（4 个 GLB + landmarks.json），并写出 export_report.json。

特点：
- 纯 Python 标准库实现，既可用系统 Python 直接运行：
      python blender_pipeline/qa/verify_web_export.py
  也可在 Blender 内运行：
      D:/Blender/blender.exe --background --factory-startup --python-exit-code 1 --python blender_pipeline/qa/verify_web_export.py
- 直接解析 GLB 二进制头与 JSON chunk，核对 Draco 扩展、真实索引三角形面数、网格节点对象数、
  PBR 材质、自发光、碰撞包来源集合白名单与禁用构件。
- 用节点层级矩阵 + POSITION accessor min/max 还原 Three.js 世界包围盒，交叉验证
  landmarks.json 中 world_bounds、地标、出生点、巡游机位的 (x, z, -y) 坐标转换。
"""

import os
import sys
import json
import math
import struct
import hashlib
import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TMP_DIR = ROOT / ".tmp"
APPDATA_DIR = TMP_DIR / "appdata"
for _d in (TMP_DIR, APPDATA_DIR):
    _d.mkdir(parents=True, exist_ok=True)
os.environ["TEMP"] = str(TMP_DIR)
os.environ["TMP"] = str(TMP_DIR)
os.environ["APPDATA"] = str(APPDATA_DIR)

BLEND_PATH = ROOT / "upstream_ref" / "中山纪念中学_漫游版.blend"
EXPECTED_BLEND_SHA256 = "c90964bedf597411f9f2c44c1bcc00835a18e4beabc868dff4c3964cd2087764"

ASSETS_DIR = ROOT / "web_app" / "public" / "assets"
ZONES_DIR = ASSETS_DIR / "zones"
COLLIDERS_DIR = ASSETS_DIR / "colliders"
REPORT_PATH = ASSETS_DIR / "export_report.json"
LANDMARKS_PATH = ASSETS_DIR / "landmarks.json"

MB = 1000 * 1000  # 十进制 MB（比 25 MiB 更严格）

EXPECTED_GLBS = {
    "zone_01_heritage_core.glb": {
        "path": ZONES_DIR / "zone_01_heritage_core.glb",
        "max_bytes": 25 * MB,
        "max_faces": None,
        "is_collider": False,
    },
    "zone_02_campus_modern.glb": {
        "path": ZONES_DIR / "zone_02_campus_modern.glb",
        "max_bytes": 25 * MB,
        "max_faces": None,
        "is_collider": False,
    },
    "zone_03_foliage.glb": {
        "path": ZONES_DIR / "zone_03_foliage.glb",
        "max_bytes": 15 * MB,
        "max_faces": 400_000,
        "is_collider": False,
    },
    "campus_collider.glb": {
        "path": COLLIDERS_DIR / "campus_collider.glb",
        "max_bytes": 8 * MB,
        "max_faces": 180_000,
        "is_collider": True,
    },
}

REQUIRED_LANDMARK_NAMES = [
    "校门牌坊", "中山广场", "皓东堂", "寿屏堂", "鹤龄堂", "哲生堂", "逸仙堂", "慕贞堂",
    "东办公楼", "天象馆", "萧友梅艺术馆与状元桥", "田径场", "湖畔教学区",
    "北区教学生活区", "山径亭台", "红绿篮球场",
]

ALLOWED_COLLIDER_SOURCE_COLLS = {
    "01  山门 · 牌坊与连廊",
    "02  皓东堂", "03  寿屏堂", "04  鹤龄堂", "05  哲生堂",
    "06  逸仙堂 · 主楼", "07  慕贞堂", "08  东办公楼",
    "09  中山广场 · 三层台地",
    "11  校道、水系与地形",
    "12  湖畔 · 教学区与场馆", "13  北区 · 教学与生活区", "14  体育区 · 运动场与天象馆",
    "17  山径 · 亭台与校门",
    "精细 · 栈桥与艺术馆",
}

# 独立编写的碰撞禁用特征正则（树/草丛/花境/灯具/字面/脊兽细丝等）
import re
COLLIDER_BAD_RE = re.compile(
    r"校名|题字|题校名|题名|碑题|馆名|匾额|落款|"
    r"宫灯|灯盏|路灯|照明|铜吊灯|庭灯|壁灯|灯骨|灯罩|"
    r"脊兽|吻兽|走兽|瑞兽|斗尖|飞椽|叠瓦|垂脊|瓦当|滴水|"
    r"檐铃|流苏|束帘|帘幕|挂穗|菱纹|合页|执手|铜件|"
    r"花境|花坛|花圃|花池|杜鹃|黄杨|灌丛|绿篱|矮篱|沿阶草|清荷|睡莲|菖蒲|蒲草|庭荫|石池|浮雕|"
    r"榕树|凤凰木|南洋杉|罗汉松|圆柏|香樟|木麻黄|黄槐|木棉|雪松|蒲葵|榕荫|小叶榕|"
    r"围网|球网|桁架"
)


# ---------------------------------------------------------------------------
# 矩阵工具（行优先 4x4，用于把 glTF 节点 TRS/matrix 还原成世界变换）
# ---------------------------------------------------------------------------
def mat_identity():
    return [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]


def mat_mul(a, b):
    out = [[0.0] * 4 for _ in range(4)]
    for i in range(4):
        for j in range(4):
            out[i][j] = sum(a[i][k] * b[k][j] for k in range(4))
    return out


def quat_to_mat3(q):
    x, y, z, w = q
    n = math.sqrt(x * x + y * y + z * z + w * w) or 1.0
    x, y, z, w = x / n, y / n, z / n, w / n
    return [
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ]


def node_local_matrix(node):
    if "matrix" in node:
        f = node["matrix"]  # glTF 为列优先
        return [[float(f[c * 4 + r]) for c in range(4)] for r in range(4)]
    t = node.get("translation", [0.0, 0.0, 0.0])
    q = node.get("rotation", [0.0, 0.0, 0.0, 1.0])
    s = node.get("scale", [1.0, 1.0, 1.0])
    r = quat_to_mat3(q)
    m = mat_identity()
    for i in range(3):
        for j in range(3):
            m[i][j] = r[i][j] * s[j]
        m[i][3] = float(t[i])
    return m


def transform_pt(m, p):
    return [m[i][0] * p[0] + m[i][1] * p[1] + m[i][2] * p[2] + m[i][3] for i in range(3)]


# ---------------------------------------------------------------------------
# GLB 解析与几何/材质汇总
# ---------------------------------------------------------------------------
def parse_glb(path):
    size = path.stat().st_size
    raw_head = path.read_bytes()[:20]
    magic, ver, total_len = struct.unpack("<4sII", raw_head[:12])
    chunk_len, chunk_type = struct.unpack("<I4s", raw_head[12:20])
    with open(path, "rb") as f:
        f.seek(20)
        gj = json.loads(f.read(chunk_len).decode("utf-8"))

    header_ok = (magic == b"glTF" and ver == 2 and total_len == size and chunk_type == b"JSON")

    accessors = gj.get("accessors", [])
    meshes = gj.get("meshes", [])
    nodes = gj.get("nodes", [])
    mats = gj.get("materials", [])
    scenes = gj.get("scenes", [])
    scene_idx = gj.get("scene", 0)

    mesh_nodes = []
    total_tris = 0
    scene_roots = scenes[scene_idx].get("nodes", []) if scenes else list(range(len(nodes)))
    visited_nodes = set()

    world_min = [1e18, 1e18, 1e18]
    world_max = [-1e18, -1e18, -1e18]
    world_bounds_excl_bg = ([1e18, 1e18, 1e18], [-1e18, -1e18, -1e18])

    def walk(idx, parent_m):
        nonlocal total_tris, world_bounds_excl_bg
        if idx in visited_nodes:
            return
        visited_nodes.add(idx)
        node = nodes[idx]
        wm = mat_mul(parent_m, node_local_matrix(node))
        is_bg = str(node.get("name", "")).startswith("背景")
        if "mesh" in node:
            mesh_nodes.append(node)
            m = meshes[node["mesh"]]
            for prim in m.get("primitives", []):
                if prim.get("mode", 4) == 4:
                    if "indices" in prim:
                        cnt = accessors[prim["indices"]]["count"]
                    else:
                        cnt = accessors[prim["attributes"]["POSITION"]]["count"]
                    total_tris += cnt // 3

                # 用 POSITION accessor min/max 计算世界包围盒
                pos_idx = prim.get("attributes", {}).get("POSITION")
                if pos_idx is not None:
                    acc = accessors[pos_idx]
                    if "min" in acc and "max" in acc:
                        mn, mx = acc["min"], acc["max"]
                        for cx in (mn[0], mx[0]):
                            for cy in (mn[1], mx[1]):
                                for cz in (mn[2], mx[2]):
                                    wp = transform_pt(wm, (cx, cy, cz))
                                    for i in range(3):
                                        world_min[i] = min(world_min[i], wp[i])
                                        world_max[i] = max(world_max[i], wp[i])
                                        if not is_bg:
                                            world_bounds_excl_bg[0][i] = min(world_bounds_excl_bg[0][i], wp[i])
                                            world_bounds_excl_bg[1][i] = max(world_bounds_excl_bg[1][i], wp[i])
        for ch in node.get("children", []):
            walk(ch, wm)

    ident = mat_identity()
    for r in scene_roots:
        walk(r, ident)

    return {
        "header_ok": header_ok,
        "size_bytes": size,
        "faces": total_tris,
        "objects": len(mesh_nodes),
        "meshes_unique": len(meshes),
        "materials_count": len(mats),
        "gj": gj,
        "mesh_nodes": mesh_nodes,
        "materials": mats,
        "world_bounds_all": (world_min, world_max),
        "world_bounds_excl_bg": world_bounds_excl_bg,
    }


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def is_vec3(v):
    return (
        isinstance(v, (list, tuple))
        and len(v) == 3
        and all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) for x in v)
    )


def main():
    checks = []

    def check(name, cond, detail):
        checks.append({"name": name, "passed": bool(cond), "detail": detail})
        status = "PASS" if cond else "FAIL"
        print(f"  [{status}] {name}: {detail}")

    print("=" * 78)
    print("M1 Web 导出产物自动化验证报告")
    print("=" * 78)

    # 0. 原始 blend 未修改
    blend_exists = BLEND_PATH.exists()
    blend_sha = sha256_file(BLEND_PATH) if blend_exists else None
    check(
        "原始 blend 文件未修改（SHA-256 与初始一致）",
        blend_exists and blend_sha == EXPECTED_BLEND_SHA256,
        f"exists={blend_exists}, sha256={blend_sha}",
    )

    glb_data = {}
    files_summary = {}

    # 1. 4 个 GLB 的存在性、容器、体积、面数、Draco 与材质
    for fname, spec in EXPECTED_GLBS.items():
        p = spec["path"]
        exists = p.exists() and p.stat().st_size > 0
        check(f"{fname} 存在且非空", exists, str(p))
        if not exists:
            continue

        try:
            gd = parse_glb(p)
        except Exception as e:
            check(f"{fname} GLB 解析", False, repr(e))
            continue
        glb_data[fname] = gd

        check(f"{fname} GLB 2.0 容器头与总长度正确", gd["header_ok"], f"bytes={gd['size_bytes']:,}")
        check(
            f"{fname} 体积不超过硬上限",
            gd["size_bytes"] <= spec["max_bytes"],
            f"{gd['size_bytes']:,} B ({gd['size_bytes'] / (1024*1024):.2f} MiB / {gd['size_bytes']/1e6:.2f} MB) <= {spec['max_bytes']:,} B",
        )
        if spec["max_faces"] is not None:
            check(
                f"{fname} 面数不超过硬上限 {spec['max_faces']:,}",
                gd["faces"] <= spec["max_faces"],
                f"三角面数={gd['faces']:,}, 对象节点数={gd['objects']}",
            )
        check(
            f"{fname} 网格非空且启用 Draco 压缩",
            gd["faces"] > 0 and gd["objects"] > 0 and "KHR_draco_mesh_compression" in gd["gj"].get("extensionsUsed", []),
            f"Draco in extensionsUsed={'KHR_draco_mesh_compression' in gd['gj'].get('extensionsUsed', [])}, faces={gd['faces']:,}",
        )

        # 逐 primitive 检查 Draco 扩展字段存在
        all_prims_draco = True
        prim_count = 0
        for m in gd["gj"].get("meshes", []):
            for prim in m.get("primitives", []):
                prim_count += 1
                if "KHR_draco_mesh_compression" not in prim.get("extensions", {}):
                    all_prims_draco = False
        check(f"{fname} 所有 {prim_count} 个 mesh primitive 均走 Draco 编码", all_prims_draco and prim_count > 0, f"primitives={prim_count}")

        if spec["is_collider"]:
            # 碰撞体：无材质、无禁用构件、来源集合严格白名单
            check(f"{fname} 不含任何材质导出", gd["materials_count"] == 0, f"materials={gd['materials_count']}")
            bad_name_hits = []
            bad_coll_hits = []
            missing_extras = []
            for n in gd["mesh_nodes"]:
                extras = n.get("extras", {}) or {}
                nm = str(n.get("name", ""))
                src_obj = str(extras.get("source_object", ""))
                src_col = extras.get("source_collection")
                if src_col is None:
                    missing_extras.append(nm)
                elif src_col not in ALLOWED_COLLIDER_SOURCE_COLLS:
                    bad_coll_hits.append((nm, src_col))
                if COLLIDER_BAD_RE.search(nm) or (src_obj and COLLIDER_BAD_RE.search(src_obj)):
                    bad_name_hits.append(nm)
            check(f"{fname} 每个网格节点均带 source_collection 溯源属性", not missing_extras, f"缺extras节点数={len(missing_extras)}")
            check(f"{fname} 所有来源集合均在白名单内（无花境/灯杆/围网/裙房装饰来源混入）", not bad_coll_hits, f"越界节点={bad_coll_hits[:5]}")
            check(f"{fname} 名称与源对象不含树木/草/花境/灯具/字面/脊兽特征", not bad_name_hits, f"命中禁用词节点={bad_name_hits[:8]} (共{len(bad_name_hits)})")
        else:
            # 渲染材质：全部为 pbrMetallicRoughness 友好结构，无意外全黑基色
            mats = gd["materials"]
            has_pbr = len(mats) > 0 and all("pbrMetallicRoughness" in m for m in mats)
            black_mats = []
            for m in mats:
                pbr = m.get("pbrMetallicRoughness", {})
                bcf = pbr.get("baseColorFactor")
                if bcf is not None and sum(bcf[:3]) < 1e-4:
                    black_mats.append(m.get("name", "?"))
            check(f"{fname} 材质全部为 PBR (pbrMetallicRoughness) 材质", has_pbr, f"materials={len(mats)}")
            check(f"{fname} 材质无全黑 baseColorFactor 异常", len(black_mats) == 0, f"全黑材质={black_mats[:5]}")

        files_summary[fname] = {
            "path": str(p.relative_to(ROOT)).replace("\\", "/"),
            "bytes": gd["size_bytes"],
            "size_mb_decimal": round(gd["size_bytes"] / 1e6, 3),
            "size_mib": round(gd["size_bytes"] / (1024 * 1024), 3),
            "faces_triangles": gd["faces"],
            "objects_mesh_nodes": gd["objects"],
            "unique_meshes": gd["meshes_unique"],
            "materials_count": gd["materials_count"],
            "limits": {"max_bytes": spec["max_bytes"], "max_faces": spec["max_faces"]},
        }

    # 渲染包自发光材质保留验证（灯罩/灯笼/窗户）
    render_emissive_names = set()
    for fname in ("zone_01_heritage_core.glb", "zone_02_campus_modern.glb"):
        gd = glb_data.get(fname)
        if not gd:
            continue
        for m in gd["materials"]:
            ef = m.get("emissiveFactor", [0, 0, 0])
            has_em_ext = "KHR_materials_emissive_strength" in m.get("extensions", {})
            if (isinstance(ef, list) and any(x > 0 for x in ef)) or has_em_ext:
                render_emissive_names.add(m.get("name", ""))
    check(
        "窗玻璃/灯笼/路灯等自发光材质已保留（非零 emissiveFactor 或 emissive_strength 扩展）",
        len(render_emissive_names) >= 3,
        f"导出的自发光材质数={len(render_emissive_names)}，示例={sorted(render_emissive_names)[:8]}",
    )

    # 2. landmarks.json 存在性、结构与坐标系验证
    check("landmarks.json 存在且非空", LANDMARKS_PATH.exists() and LANDMARKS_PATH.stat().st_size > 0, str(LANDMARKS_PATH))
    lm = None
    if LANDMARKS_PATH.exists():
        try:
            lm = json.loads(LANDMARKS_PATH.read_text(encoding="utf-8"))
        except Exception as e:
            check("landmarks.json JSON 可解析", False, repr(e))

    if lm is not None:
        coord_str = json.dumps(lm.get("coordinate_system", {}), ensure_ascii=False)
        check("landmarks.json 明确声明 Three.js Y-Up 与 (x, z, -y) 公式", "(x, z, -y)" in coord_str or "x, z, -y" in coord_str, lm.get("coordinate_system", {}).get("formula"))

        # world_bounds 与导出 GLB 真实世界包围盒交叉验证
        wb = lm.get("world_bounds", {})
        wb_fields_ok = all(is_vec3(wb.get(k)) for k in ("min", "max", "center"))
        check("world_bounds 含合法的 min/max/center 三维向量", wb_fields_ok, f"min={wb.get('min')}, max={wb.get('max')}, center={wb.get('center')}")
        if wb_fields_ok:
            check(
                "world_bounds center 等于 (min+max)/2 且 min<=max",
                all(abs(wb["center"][i] - 0.5 * (wb["min"][i] + wb["max"][i])) < 0.01 and wb["min"][i] <= wb["max"][i] for i in range(3)),
                f"center={wb['center']}",
            )
            # 合并 zone_01 + zone_02 + zone_03 的 GLB 实测世界包围盒（剔除背景平板）
            gmin = [1e18] * 3
            gmax = [-1e18] * 3
            for fn in ("zone_01_heritage_core.glb", "zone_02_campus_modern.glb", "zone_03_foliage.glb"):
                gd = glb_data.get(fn)
                if not gd:
                    continue
                mn, mx = gd["world_bounds_excl_bg"]
                for i in range(3):
                    gmin[i] = min(gmin[i], mn[i])
                    gmax[i] = max(gmax[i], mx[i])
            diff_min = max(abs(gmin[i] - wb["min"][i]) for i in range(3)) if gmin[0] < 1e17 else 1e18
            diff_max = max(abs(gmax[i] - wb["max"][i]) for i in range(3)) if gmax[0] > -1e17 else 1e18
            check(
                "world_bounds 与三个渲染 GLB 在 Three.js 空间实测包围盒一致",
                diff_min < 0.5 and diff_max < 0.5,
                f"GLB合并min={[round(v,3) for v in gmin]} max={[round(v,3) for v in gmax]}，最大偏差min={diff_min:.4f}, max={diff_max:.4f}",
            )

        # spawn_point 校验
        sp = lm.get("spawn_point", {})
        sp_pos = sp.get("position") if isinstance(sp, dict) else sp
        sp_ok = is_vec3(sp_pos)
        check("spawn_point 含合法 Three.js 三维坐标", sp_ok, f"position={sp_pos}")
        if sp_ok and isinstance(sp, dict):
            rg = sp.get("raycast_ground_z")
            gr = sp.get("ground_raycast", {}) or {}
            gz_ok = isinstance(rg, (int, float)) and abs(sp_pos[1] - (rg + 1.65)) < 0.01
            check("spawn_point 精确位于真实地面射线高程上方 1.65m", gz_ok, f"pos_y={sp_pos[1]}, raycast_ground_y={rg}")
            check(
                "spawn_point 地面射线与头顶净空验证通过且法线朝上（Three +Y）",
                bool(gr.get("verified")) and bool(gr.get("headroom_clear")) and is_vec3(gr.get("normal_three")) and gr["normal_three"][1] > 0.95,
                f"hit={gr.get('hit_object')}, normal_three={gr.get('normal_three')}, headroom_clear={gr.get('headroom_clear')}",
            )
            bpos = sp.get("blender_position")
            conv_ok = is_vec3(bpos) and all(abs(sp_pos[i] - [bpos[0], bpos[2], -bpos[1]][i]) < 0.01 for i in range(3))
            check("spawn_point position 与 blender_position 满足 three=(x,z,-y)", conv_ok, f"blender={bpos} -> three={sp_pos}")
            tgt = sp.get("target") or sp.get("look_at")
            check(
                "spawn_point 面向北（Three.js -Z）即牌坊与逸仙堂方向",
                is_vec3(tgt) and tgt[2] < sp_pos[2] and abs(tgt[0] - sp_pos[0]) < 2.0,
                f"spawn={sp_pos} -> target={tgt}",
            )

        # landmarks 列表校验
        landmarks = lm.get("landmarks", [])
        check("landmarks 数量不少于 16 个", isinstance(landmarks, list) and len(landmarks) >= 16, f"count={len(landmarks) if isinstance(landmarks, list) else 'N/A'}")
        names_present = {l.get("name") for l in landmarks} if isinstance(landmarks, list) else set()
        missing_lm = [n for n in REQUIRED_LANDMARK_NAMES if n not in names_present]
        check("16 个指定纪中核心地标名称全部包含", len(missing_lm) == 0, f"缺少={missing_lm}，实际总数={len(names_present)}")

        ids = [l.get("id") for l in landmarks]
        check("地标 id 唯一且非空", len(set(ids)) == len(ids) and all(isinstance(i, str) and i for i in ids), f"unique_ids={len(set(ids))}")

        req_keys = ("id", "name", "category", "zone", "position", "camera_pos", "camera_target", "description")
        missing_keys_lms = [l.get("id") for l in landmarks if any(k not in l for k in req_keys)]
        check("每个地标均含全部必需字段 (id/name/category/zone/position/camera_pos/camera_target/description)", not missing_keys_lms, f"缺字段地标={missing_keys_lms}")

        valid_zones = {"zone_01_heritage_core", "zone_02_campus_modern", "zone_03_foliage"}
        bad_vec_lms = [
            l.get("id") for l in landmarks
            if not (is_vec3(l.get("position")) and is_vec3(l.get("camera_pos")) and is_vec3(l.get("camera_target")))
        ]
        check("所有地标 position/camera_pos/camera_target 均为有限三维向量", not bad_vec_lms, f"异常向量地标={bad_vec_lms}")

        bad_conv = []
        for l in landmarks:
            bp = l.get("blender_position")
            p3 = l.get("position")
            if not (is_vec3(bp) and is_vec3(p3)):
                bad_conv.append(l.get("id"))
                continue
            expected = [round(bp[0], 4), round(bp[2], 4), round(-bp[1], 4)]
            if any(abs(p3[i] - expected[i]) > 0.01 for i in range(3)):
                bad_conv.append(l.get("id"))
        check("所有地标 position 与 blender_position 精确满足 three=(x,z,-y)", not bad_conv, f"转换不符地标={bad_conv}")

        bad_in_wb = []
        if wb_fields_ok:
            for l in landmarks:
                p = l.get("position")
                if is_vec3(p):
                    in_xz = wb["min"][0] - 5 <= p[0] <= wb["max"][0] + 5 and wb["min"][2] - 5 <= p[2] <= wb["max"][2] + 5
                    in_y = wb["min"][1] - 5 <= p[1] <= wb["max"][1] + 20
                    if not (in_xz and in_y):
                        bad_in_wb.append(l.get("id"))
        check("所有地标 position 均落在 Three.js world_bounds 范围内", not bad_in_wb, f"越界地标={bad_in_wb}")

        bad_desc = [l.get("id") for l in landmarks if not isinstance(l.get("description"), str) or len(l.get("description", "")) < 30 or l.get("zone") not in valid_zones]
        check("所有地标校史简介翔实且 zone 分区引用合法", not bad_desc, f"异常简介/分区地标={bad_desc}")

        bad_cam = [l.get("id") for l in landmarks if is_vec3(l.get("camera_pos")) and is_vec3(l.get("camera_target")) and math.dist(l["camera_pos"], l["camera_target"]) < 3.0]
        check("所有地标机位与观察目标间距合理（>3m，不重合）", not bad_cam, f"异常机位={bad_cam}")

        # tour_keyframes 校验
        tk = lm.get("tour_keyframes", [])
        check("tour_keyframes 数量为 6~8 个", isinstance(tk, list) and 6 <= len(tk) <= 8, f"count={len(tk) if isinstance(tk, list) else 'N/A'}")
        if isinstance(tk, list) and tk:
            tk_vecs_ok = all(is_vec3(k.get("position")) and is_vec3(k.get("target")) for k in tk)
            check("巡游机位均含合法 position 与 target", tk_vecs_ok, f"valid={tk_vecs_ok}")
            tk_conv_bad = []
            for k in tk:
                bp, p3 = k.get("blender_position"), k.get("position")
                if not (is_vec3(bp) and is_vec3(p3)):
                    tk_conv_bad.append(k.get("id"))
                elif any(abs(p3[i] - [bp[0], bp[2], -bp[1]][i]) > 0.01 for i in range(3)):
                    tk_conv_bad.append(k.get("id"))
            check("巡游机位 position 均满足 three=(x,z,-y) 转换", not tk_conv_bad, f"转换异常={tk_conv_bad}")

            # 序列叙事：起点在牌坊正南(Z>15) -> 穿过牌坊(中段 X≈0, Z≈0) -> 逸仙堂正面 -> 高空俯瞰湖畔运动场
            k0z = tk[0]["position"][2]
            has_pass_gate = any(abs(k["position"][0]) < 4.0 and abs(k["position"][2]) <= 6.0 for k in tk[:5])
            yx_target_bl_z = round(-75.5, 1)
            has_yx_front = any(abs(k["target"][2] - (-75.5)) < 12.0 and -65.0 < k["position"][2] < 5.0 and abs(k["position"][0]) < 20.0 for k in tk)
            last_two_high = len(tk) >= 2 and tk[-1]["position"][1] >= 80 and tk[-2]["position"][1] >= 40
            check(
                "巡游路线叙事完整（牌坊南广场→穿过牌坊→中轴台地→逸仙堂正面→高空俯瞰湖畔运动场）",
                k0z > 15 and has_pass_gate and has_yx_front and last_two_high,
                f"首帧Z={k0z}, 穿牌坊={has_pass_gate}, 逸仙堂正面={has_yx_front}, 尾两帧高空={last_two_high}",
            )
            times = [k.get("time", 0) for k in tk]
            check("巡游机位时间戳单调递增（首帧 0s）", times[0] == 0 and all(times[i] < times[i + 1] for i in range(len(times) - 1)), f"times={times}")

        # export_stats 与实际导出文件完全一致
        es = lm.get("export_stats", {})
        es_bad = []
        for fname, gd in glb_data.items():
            item = es.get(fname)
            if not item:
                es_bad.append((fname, "缺失"))
                continue
            if item.get("bytes") != gd["size_bytes"] or item.get("faces") != gd["faces"] or item.get("objects") != gd["objects"]:
                es_bad.append((fname, item.get("bytes"), gd["size_bytes"], item.get("faces"), gd["faces"], item.get("objects"), gd["objects"]))
        check("export_stats 的 bytes/faces/objects 与 4 个 GLB 实际值完全一致", len(glb_data) == 4 and not es_bad, f"不一致项={es_bad}")

        fr = lm.get("foliage_reduction", {})
        check(
            "10 园林 + 15 校园林带面数从 616 万级压降至 <= 40 万面",
            isinstance(fr.get("faces_before"), (int, float)) and fr.get("faces_before", 0) >= 6_000_000 and fr.get("faces_after", 999_999_999) <= 400_000,
            f"10+15 减面前={fr.get('faces_before'):,} -> 减面后={fr.get('faces_after'):,}，zone_03 总面数={fr.get('zone_03_total_faces'):,}",
        )

    # 汇总报告
    passed_count = sum(1 for c in checks if c["passed"])
    failed_count = sum(1 for c in checks if not c["passed"])
    all_passed = failed_count == 0

    landmarks_summary = {}
    if lm is not None:
        landmarks_summary = {
            "count": len(lm.get("landmarks", [])),
            "names": [l.get("name") for l in lm.get("landmarks", [])],
            "spawn_point": (lm.get("spawn_point") or {}).get("position"),
            "world_bounds": {
                "min": lm["world_bounds"]["min"],
                "max": lm["world_bounds"]["max"],
                "center": lm["world_bounds"]["center"],
            } if "world_bounds" in lm else None,
            "tour_keyframes_count": len(lm.get("tour_keyframes", [])),
        }

    report = {
        "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "all_passed": all_passed,
        "summary": {
            "total_checks": len(checks),
            "passed": passed_count,
            "failed": failed_count,
        },
        "source_blend": {
            "path": "upstream_ref/中山纪念中学_漫游版.blend",
            "sha256": blend_sha,
            "unchanged": blend_sha == EXPECTED_BLEND_SHA256,
        },
        "files": files_summary,
        "landmarks_summary": landmarks_summary,
        "export_stats": lm.get("export_stats", {}) if lm else {},
        "checks": checks,
    }

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n" + "-" * 78)
    print(f"产物汇总：")
    for fn, fs in files_summary.items():
        print(
            f"  {fn:32s} | {fs['size_mb_decimal']:6.2f} MB | 面数={fs['faces_triangles']:9,} | "
            f"对象={fs['objects_mesh_nodes']:4d} | 材质={fs['materials_count']:3d}"
        )
    if lm is not None:
        print(f"  landmarks.json: 地标 {landmarks_summary.get('count')} 个，巡游机位 {landmarks_summary.get('tour_keyframes_count')} 个")
        print(f"  spawn_point (Three.js XYZ): {landmarks_summary.get('spawn_point')}")
        print(f"  world_bounds min/max/center: {landmarks_summary['world_bounds']['min']} / {landmarks_summary['world_bounds']['max']} / {landmarks_summary['world_bounds']['center']}")
    print(f"检查项结果：共 {len(checks)} 项，通过 {passed_count} 项，失败 {failed_count} 项。")
    print(f"报告已保存：{REPORT_PATH}")
    print("=" * 78)
    return 0 if all_passed else 1


if __name__ == "__main__":
    code = main()
    sys.exit(code)

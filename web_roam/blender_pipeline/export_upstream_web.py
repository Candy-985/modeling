# -*- coding: utf-8 -*-
"""
M1: 双层解耦 Web 导出管线（渲染分区 GLB + 独立物理碰撞 GLB + landmarks.json）。

运行方式（只读打开源 blend，绝不回写保存）：
D:/Blender/blender.exe --background --factory-startup \
    "D:/3d-jizhong/upstream_ref/中山纪念中学_漫游版.blend" \
    --python-exit-code 1 --python blender_pipeline/export_upstream_web.py

坐标系约定：
- Blender 右手系 Z-Up：X 东、Y 北（沿中轴指向寿屏山/逸仙堂）、Z 高程。
- Three.js / glTF 右手系 Y-Up：three_pos = (x, z, -y)（Blender -> Three.js）。
  即 Blender +Y（北）映射为 Three.js -Z，Blender +Z（高程）映射为 Three.js +Y。
"""

import os
import sys
import re
import json
import math
import struct
import time
import hashlib
import traceback
from pathlib import Path

# ---------------------------------------------------------------------------
# 环境隔离：所有临时文件均限制在项目目录内 .tmp 下（脚本顶部尽早设置）
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
TMP_DIR = PROJECT_ROOT / ".tmp"
APPDATA_DIR = TMP_DIR / "appdata"
for _d in (TMP_DIR, APPDATA_DIR):
    _d.mkdir(parents=True, exist_ok=True)
os.environ["TEMP"] = str(TMP_DIR)
os.environ["TMP"] = str(TMP_DIR)
os.environ["TMPDIR"] = str(TMP_DIR)
os.environ["APPDATA"] = str(APPDATA_DIR)

import bpy
import bmesh
from mathutils import Vector, Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from patch_2026_map import PATCH_TAG, apply_2026_patches, render_minimap_bg, render_o6_previews, VIEWS

# ---------------------------------------------------------------------------
# 常量与硬指标（字节按十进制 MB 卡线，严于 MiB，确保任何口径均达标）
# ---------------------------------------------------------------------------
_REPO_ROOT_BLEND = PROJECT_ROOT.parent / "中山纪念中学_漫游版.blend"
BLEND_PATH = _REPO_ROOT_BLEND if _REPO_ROOT_BLEND.exists() else (PROJECT_ROOT / "upstream_ref" / "中山纪念中学_漫游版.blend")
EXPECTED_BLEND_SHA256 = "c90964bedf597411f9f2c44c1bcc00835a18e4beabc868dff4c3964cd2087764"

ASSETS_DIR = PROJECT_ROOT / "web_app" / "public" / "assets"
ZONES_DIR = ASSETS_DIR / "zones"
COLLIDERS_DIR = ASSETS_DIR / "colliders"
LANDMARKS_PATH = ASSETS_DIR / "landmarks.json"

MB = 1000 * 1000
ZONE_SPECS = {
    "zone_01_heritage_core": {
        "path": ZONES_DIR / "zone_01_heritage_core.glb",
        "rel_path": "web_app/public/assets/zones/zone_01_heritage_core.glb",
        "max_bytes": 25 * MB,
        "max_faces": None,
    },
    "zone_02_campus_modern": {
        "path": ZONES_DIR / "zone_02_campus_modern.glb",
        "rel_path": "web_app/public/assets/zones/zone_02_campus_modern.glb",
        "max_bytes": 25 * MB,
        "max_faces": None,
    },
    "zone_03_foliage": {
        "path": ZONES_DIR / "zone_03_foliage.glb",
        "rel_path": "web_app/public/assets/zones/zone_03_foliage.glb",
        "max_bytes": 15 * MB,
        "max_faces": 400_000,
    },
    "campus_collider": {
        "path": COLLIDERS_DIR / "campus_collider.glb",
        "rel_path": "web_app/public/assets/colliders/campus_collider.glb",
        "max_bytes": 8 * MB,
        "max_faces": 180_000,
    },
}

ZONE_01_STEM = "zone_01_heritage_core"
ZONE_02_STEM = "zone_02_campus_modern"
ZONE_03_STEM = "zone_03_foliage"

# 碰撞体允许来源集合的 key 白名单（严格对应任务列出的集合）
COLLIDER_ALLOWED_KEYS = {
    "terrain",       # 11 校道水系与地形
    "square",        # 09 中山广场三层台地
    "gate",          # 01 山门牌坊与连廊
    "haodong",       # 02
    "shouping",      # 03
    "heling",        # 04
    "zhesheng",      # 05
    "yixian",        # 06 逸仙堂主楼
    "muzhen",        # 07
    "dongban",       # 08
    "lakeside",      # 12 湖畔现代楼主体
    "north",         # 13 北区现代楼主体
    "sports",        # 14 体育区主体
    "mountain",      # 17 山径亭台
    "art_bridge",    # 精细 · 栈桥与艺术馆
}

# 碰撞体对象名禁用词（树木/草丛/花境/灯具/字面/脊兽细丝等）
COLLIDER_FORBIDDEN_NAME_PATTERNS = [
    r"校名", r"题字", r"题校名", r"题名", r"碑题", r"馆名", r"匾额", r"落款", r"曲名",
    r"宫灯", r"灯盏", r"路灯", r"照明", r"铜吊灯", r"庭灯", r"壁灯", r"灯骨", r"嵌灯", r"灯罩",
    r"脊兽", r"吻兽", r"走兽", r"瑞兽", r"斗尖", r"飞椽", r"叠瓦", r"垂脊", r"瓦当", r"滴水",
    r"檐铃", r"流苏", r"束帘", r"帘幕", r"挂穗", r"菱纹", r"合页", r"执手", r"铜件",
    r"花境", r"花坛", r"花圃", r"花池", r"杜鹃", r"黄杨", r"灌丛", r"绿篱", r"矮篱",
    r"沿阶草", r"清荷", r"睡莲", r"菖蒲", r"蒲草", r"庭荫", r"石池", r"浮雕",
    r"榕树", r"凤凰木", r"南洋杉", r"罗汉松", r"圆柏", r"圆柏", r"香樟", r"木麻黄",
    r"黄槐", r"木棉", r"雪松", r"蒲葵", r"榕荫", r"小叶榕", r"翠柏", r"乔木",
    r"围网", r"球网", r"桁架", r"标线", r"分隔", r"栏杆柱头",
]
COLLIDER_FORBIDDEN_RE = re.compile("|".join(COLLIDER_FORBIDDEN_NAME_PATTERNS))

# 碰撞体允许对象名前缀/精确筛选（在各白名单集合内再精选真结构构件）
COLLIDER_OBJECT_RULES = {
    "terrain": lambda n: not n.startswith("背景"),  # 排除 6.5km 远景背景平板
    "square": lambda n: n.startswith(("三重台地", "中山广场 · 分缝石铺", "三道石阶", "六角碑壁")),
    "gate": lambda n: "红砖方墩与石枋" in n,
    "haodong": lambda n: "砖墙与双层柱廊" in n,
    "shouping": lambda n: "砖墙与双层柱廊" in n,
    "heling": lambda n: "砖墙与双层柱廊" in n,
    "zhesheng": lambda n: "砖墙与双层柱廊" in n,
    "muzhen": lambda n: "砖墙与双层柱廊" in n,
    "dongban": lambda n: "砖墙与双层柱廊" in n,
    "yixian": lambda n: n.startswith(("逸仙堂 · 五开间红砖楼", "逸仙堂 · 八字石阶")),
    "lakeside": lambda n: True,   # 12 集合全部为可见建筑主体（内庭/翼廊/南楼/场馆等）
    "north": lambda n: True,      # 13 集合全部为可见公寓/宿舍/膳堂主体
    "sports": lambda n: n.startswith((
        "田径场 · 塑胶", "田径场 · 足球场与草坪", "西看台 · 红砖后厅", "天象馆 · 环廊与基座",
    )),
    "mountain": lambda n: n.startswith((
        "丹心亭", "西园 · 湖亭", "湖亭 · 湾岸", "北园 · 休憩亭", "山顶 · 亭",
        "登山路 · 石阶", "园路 · 林间游径", "寿屏山",
    )),
    "art_bridge": lambda n: n.startswith(("十字桥 · 木栈道", "艺术馆 · 金属屋面")),
}

# 碰撞体网格层面额外剔除的植物/灯具材质（防止混合网格夹带枝叶或灯罩面）
PLANT_OR_LAMP_MAT_RE = re.compile(r"^(绿植|绿篱)|枝叶|冬青|沿阶草|杜鹃叶|睡莲|蒲草|灯罩|宫灯")


# ---------------------------------------------------------------------------
# 通用工具
# ---------------------------------------------------------------------------
def log(msg):
    print(f"[M1-EXPORT] {msg}", flush=True)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def tri_count_mesh(me):
    me.calc_loop_triangles()
    return len(me.loop_triangles)


def bl_to_three(x, y, z):
    """Blender (x, y, z) -> Three.js (x, z, -y)"""
    return [round(float(x), 4), round(float(z), 4), round(float(-y), 4)]


def bl_vec_to_three(v):
    return bl_to_three(v.x, v.y, v.z)


def inspect_glb(path):
    """纯标准库解析 GLB JSON chunk，统计真实文件字节、三角形数、网格节点数等。"""
    path = Path(path)
    size_bytes = path.stat().st_size
    with open(path, "rb") as f:
        data = f.read(20)
        if len(data) < 20:
            raise ValueError(f"GLB 文件头过短: {path}")
        magic, version, total_len = struct.unpack_from("<4sII", data, 0)
        if magic != b"glTF" or version != 2 or total_len != size_bytes:
            raise ValueError(f"GLB 头不合法: {path} magic={magic} ver={version} len={total_len} != {size_bytes}")
        chunk_len, chunk_type = struct.unpack_from("<I4s", data, 12)
        f.seek(20)
        gj = json.loads(f.read(chunk_len).decode("utf-8"))

    accessors = gj.get("accessors", [])
    meshes = gj.get("meshes", [])
    nodes = gj.get("nodes", [])
    scenes = gj.get("scenes", [])
    scene_idx = gj.get("scene", 0)

    # 遍历场景图（处理层级父子变换，统计网格节点与实例三角形数）
    mesh_node_count = 0
    total_tris = 0
    visited = set()

    def walk_node(idx):
        nonlocal mesh_node_count, total_tris
        if idx in visited:
            return
        visited.add(idx)
        node = nodes[idx]
        if "mesh" in node:
            mesh_node_count += 1
            m = meshes[node["mesh"]]
            for prim in m.get("primitives", []):
                mode = prim.get("mode", 4)
                if mode != 4:
                    continue
                if "indices" in prim:
                    cnt = accessors[prim["indices"]]["count"]
                else:
                    cnt = accessors[prim["attributes"]["POSITION"]]["count"]
                total_tris += cnt // 3
        for ch in node.get("children", []):
            walk_node(ch)

    if scenes:
        root_nodes = scenes[scene_idx].get("nodes", [])
    else:
        root_nodes = [i for i in range(len(nodes))]
    for r in root_nodes:
        walk_node(r)

    return {
        "path": str(path),
        "bytes": size_bytes,
        "faces": total_tris,
        "objects": mesh_node_count,
        "unique_meshes": len(meshes),
        "materials_count": len(gj.get("materials", [])),
        "extensions_used": gj.get("extensionsUsed", []),
        "gj": gj,
    }


def clear_all_selection():
    """清除所有场景所有视图层的选择状态，保证 use_selection=True 绝不串入其他场景对象。"""
    for sc in bpy.data.scenes:
        for vl in sc.view_layers:
            for o in vl.objects:
                try:
                    o.select_set(False, view_layer=vl)
                except Exception:
                    pass
    for o in bpy.data.objects:
        try:
            o.select_set(False)
        except Exception:
            pass


# ---------------------------------------------------------------------------
# 材质清理：全部烘焙为干净 Principled BSDF -> Material Output（保留色/糙/金/自发光）
# ---------------------------------------------------------------------------
def _input_color(inp):
    if not inp.is_linked:
        return tuple(float(x) for x in inp.default_value[:3])
    node = inp.links[0].from_node
    if node.type == "VALTORGB":
        c = node.color_ramp.evaluate(0.5)
        return tuple(float(x) for x in c[:3])
    if node.type == "RGB":
        return tuple(float(x) for x in node.outputs[0].default_value[:3])
    if node.type == "MIX_RGB":
        fac = float(node.inputs[0].default_value) if not node.inputs[0].is_linked else 0.5
        c1 = _node_socket_color(node.inputs[1])
        c2 = _node_socket_color(node.inputs[2])
        return tuple(c1[i] * (1.0 - fac) + c2[i] * fac for i in range(3))
    if node.type == "TEX_BRICK":
        c1 = tuple(float(x) for x in node.inputs["Color1"].default_value[:3])
        c2 = tuple(float(x) for x in node.inputs["Color2"].default_value[:3])
        return tuple(0.5 * (c1[i] + c2[i]) for i in range(3))
    if hasattr(node, "outputs") and len(node.outputs) > 0:
        out = node.outputs[0]
        if hasattr(out, "default_value") and not out.is_linked:
            try:
                return tuple(float(x) for x in out.default_value[:3])
            except Exception:
                pass
    try:
        return tuple(float(x) for x in inp.default_value[:3])
    except Exception:
        return (0.5, 0.5, 0.5)


def _node_socket_color(inp):
    try:
        if not inp.is_linked:
            v = inp.default_value
            if isinstance(v, float):
                return (v, v, v)
            return tuple(float(x) for x in v[:3])
        node = inp.links[0].from_node
        if node.type == "VALTORGB":
            c = node.color_ramp.evaluate(0.5)
            return tuple(float(x) for x in c[:3])
    except Exception:
        pass
    return (0.5, 0.5, 0.5)


def _input_float(inp, fallback=0.5):
    try:
        val = float(inp.default_value)
    except Exception:
        val = fallback
    # 如果链接了 ColorRamp 控制粗糙度，取渐变中值
    if inp.is_linked:
        node = inp.links[0].from_node
        if node.type == "VALTORGB":
            try:
                cols = [e.color for e in node.color_ramp.elements]
                val = sum(c[0] for c in cols) / len(cols)
            except Exception:
                pass
    return val


# 场景 02 为白天版材质：部分灯罩/灯面材质自发光强度为 0（夜间场景使用同名夜·材质）。
# 为保证 Three.js MeshStandardMaterial 漫游中灯笼、路灯、球罩灯正常发光，给灯罩透光材质赋予暖色自发光。
LAMP_SHADE_EMISSIVE_STRENGTH = {
    "灯器 · 羊脂乳白": 1.6,      # 乳白玻璃灯罩/宫灯内胆/球罩灯
    "校园灯 · 暖光玻璃": 2.8,    # 校道路灯暖光灯芯玻璃
    "宫灯 · 朱砂": 1.8,          # 朱纱宫灯灯面
    "汽车 · 尾灯": 1.2,          # 车尾灯透镜
}


def clean_materials():
    stats = {"total": 0, "emissive_kept": 0, "lamp_shade_emissive_added": 0, "alpha_materials": 0, "linked_base_baked": 0}
    for m in bpy.data.materials:
        if not m.use_nodes or m.node_tree is None:
            m.use_nodes = True
        nt = m.node_tree
        bsdf_old = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf_old is None:
            bsdf_old = nt.nodes.new("ShaderNodeBsdfPrincipled")

        base_col = _input_color(bsdf_old.inputs["Base Color"])
        linked_base = bsdf_old.inputs["Base Color"].is_linked
        rough = max(0.04, min(1.0, _input_float(bsdf_old.inputs["Roughness"], 0.6)))
        metal = max(0.0, min(1.0, _input_float(bsdf_old.inputs["Metallic"], 0.0)))
        alpha = max(0.05, min(1.0, _input_float(bsdf_old.inputs["Alpha"], 1.0)))

        emis_in_col = bsdf_old.inputs.get("Emission Color")
        emis_in_str = bsdf_old.inputs.get("Emission Strength")
        emis_col = _input_color(emis_in_col) if emis_in_col else (0.0, 0.0, 0.0)
        emis_str = max(0.0, _input_float(emis_in_str, 0.0)) if emis_in_str else 0.0
        # 仅保留真正设置了非黑自发光颜色的材质（窗户/灯笼/路灯等），纯黑自发光一律关闭
        if sum(emis_col) < 1e-4:
            emis_str = 0.0
        emis_str = min(emis_str, 25.0)
        # 白天版中未点亮的灯罩/灯面材质，以自身基色作为暖色自发光色补亮
        lamp_added = False
        if emis_str <= 0.0 and m.name in LAMP_SHADE_EMISSIVE_STRENGTH:
            emis_col = base_col
            emis_str = LAMP_SHADE_EMISSIVE_STRENGTH[m.name]
            lamp_added = True

        # 处理唯一含 Transparent BSDF + Mix Shader 的材质，烘焙透明比例到 Alpha
        if alpha >= 0.99:
            mix_sh = next((n for n in nt.nodes if n.type == "MIX_SHADER"), None)
            transp = next((n for n in nt.nodes if n.type == "BSDF_TRANSPARENT"), None)
            if mix_sh and transp:
                fac = _input_float(mix_sh.inputs[0], 0.5)
                # 判断 Transparent 接在哪个输入上
                t_in_2 = any(l.from_node == transp and l.to_socket == mix_sh.inputs[2] for l in nt.links)
                alpha = max(0.2, min(1.0, 1.0 - fac if t_in_2 else fac))

        # 重建纯 Principled BSDF 节点树
        nt.nodes.clear()
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (0, 0)
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        out.location = (300, 0)
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

        bsdf.inputs["Base Color"].default_value = (base_col[0], base_col[1], base_col[2], 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        bsdf.inputs["Alpha"].default_value = alpha
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (emis_col[0], emis_col[1], emis_col[2], 1.0)
            bsdf.inputs["Emission Strength"].default_value = emis_str

        m.diffuse_color = (base_col[0], base_col[1], base_col[2], alpha)
        try:
            m.surface_render_method = "BLENDED" if alpha < 0.99 else "DITHERED"
        except Exception:
            pass

        stats["total"] += 1
        if linked_base:
            stats["linked_base_baked"] += 1
        if emis_str > 0.0 and sum(emis_col) > 1e-4:
            stats["emissive_kept"] += 1
            if lamp_added:
                stats["lamp_shade_emissive_added"] += 1
        if alpha < 0.99:
            stats["alpha_materials"] += 1
    return stats


# ---------------------------------------------------------------------------
# 集合归类：把场景 02 中全部 35 个网格集合映射到唯一 key
# ---------------------------------------------------------------------------
COLLECTION_KEY_RULES = [
    ("gate", r"^01\s+山门"),
    ("haodong", r"^02\s+皓东堂"),
    ("shouping", r"^03\s+寿屏堂"),
    ("heling", r"^04\s+鹤龄堂"),
    ("zhesheng", r"^05\s+哲生堂"),
    ("yixian", r"^06\s+逸仙堂"),
    ("muzhen", r"^07\s+慕贞堂"),
    ("dongban", r"^08\s+东办公楼"),
    ("square", r"^09\s+中山广场"),
    ("garden", r"^10\s+园林"),
    ("terrain", r"^11\s+校道、水系与地形"),
    ("lakeside", r"^12\s+湖畔"),
    ("north", r"^13\s+北区"),
    ("sports", r"^14\s+体育区"),
    ("forest", r"^15\s+校园林带"),
    ("mountain", r"^17\s+山径"),
    ("newfacade", r"^21\s+新校舍"),
    ("gate_tile", r"^21\s+门楼"),
    ("ridge", r"^22\s+旧址"),
    ("yx_carve", r"^23\s+逸仙堂"),
    ("sports_det", r"^24\s+体育区细部"),
    ("herit_win", r"^25\s+旧址"),
    ("square_furn", r"^26\s+中山广场"),
    ("hedge_axis", r"^29\s+中轴"),
    ("curtain", r"^31\s+旧址"),
    ("lake_reflect", r"^31\s+湖畔"),
    ("bronze_lamp", r"^32\s+中轴"),
    ("azalea", r"^32a\s+广场"),
    ("planet_detail", r"^41\s+天象馆细部"),
    ("court_detail", r"^42\s+球场细部"),
    ("south_gate", r"^43\s+校门细部"),
    ("road_lamp", r"^44\s+校道"),
    ("parking", r"^44a\s+西区"),
    ("bridge_lamp", r"^44b\s+湖上"),
    ("garden_pool", r"^46\s+学堂"),
    ("art_bridge", r"^精细"),
]


def classify_collection(cname):
    matched = [k for k, pat in COLLECTION_KEY_RULES if re.search(pat, cname)]
    if len(matched) != 1:
        raise RuntimeError(f"集合 {cname!r} 归类异常: {matched}")
    return matched[0]


def render_zone_and_ratio(rec):
    """返回 (render_zone_stem, base_ratio)。合并植被小景到 zone_03，文保与地形水系统一到 zone_01。"""
    k = rec["key"]
    n = rec["name"]
    faces = rec["faces"]
    if rec["obj"].get(PATCH_TAG):
        return ZONE_02_STEM, 1.0

    # 植被与软花境统一进入 zone_03（渲染可整体开关）
    if k in ("garden", "forest"):
        if k == "garden":
            r = min(0.4, max(0.035, 1150.0 / max(faces, 1)))
        else:
            r = min(0.3, max(0.03, 175.0 / max(faces, 1)))
        return ZONE_03_STEM, r
    if k == "hedge_axis":
        if "石砌花池" in n:
            return ZONE_01_STEM, 0.8
        return ZONE_03_STEM, min(1.0, 400.0 / max(faces, 1))
    if k == "azalea":
        if "石钵" in n:
            return ZONE_01_STEM, 0.6
        return ZONE_03_STEM, min(1.0, 500.0 / max(faces, 1))
    if k == "square" and ("花圃" in n or "花坛" in n):
        return ZONE_03_STEM, min(1.0, 4500.0 / max(faces, 1))
    if k == "square_furn" and ("沿阶草" in n or "树池" in n):
        return ZONE_03_STEM, min(1.0, 300.0 / max(faces, 1))
    if k == "lake_reflect":
        if n.startswith(("映波", "石岸")):
            return ZONE_01_STEM, 0.8
        if n.startswith("艺术馆"):
            return ZONE_02_STEM, 0.8
        target_f = 2800.0 if "清荷" in n else 1100.0
        return ZONE_03_STEM, min(1.0, target_f / max(faces, 1))
    if k == "garden_pool":
        if any(w in n for w in ("庭荫", "绿篱", "矮篱")):
            return ZONE_03_STEM, min(1.0, 420.0 / max(faces, 1))
        return ZONE_02_STEM, (0.3 if "休息椅" in n else 0.85)

    # Zone 01: 首屏核心中轴文保区 + 地形水系
    z1_keys = {
        "gate", "haodong", "shouping", "heling", "zhesheng", "yixian", "muzhen", "dongban",
        "square", "terrain", "gate_tile", "ridge", "yx_carve", "herit_win", "square_furn",
        "curtain", "bronze_lamp", "south_gate",
    }
    if k in z1_keys:
        if k == "gate":
            if "题校名" in n or "落款" in n:
                return ZONE_01_STEM, 1.0   # 牌坊校名与落款保持高精度
            if "红砖方墩" in n:
                return ZONE_01_STEM, 1.0
            if "翠瓦门楼" in n:
                return ZONE_01_STEM, 0.55
            return ZONE_01_STEM, 0.38
        if k == "yixian":
            if n.startswith("逸仙堂 · 五开间红砖楼"):
                return ZONE_01_STEM, 0.85   # 逸仙堂主体高精度
            if n.startswith("逸仙堂 · 八字石阶"):
                return ZONE_01_STEM, 0.8    # 八字石阶不变形
            if n.startswith("逸仙堂 · 匾额"):
                return ZONE_01_STEM, 0.35
            return ZONE_01_STEM, 0.35
        if k in ("haodong", "shouping", "heling", "zhesheng", "muzhen", "dongban"):
            return (ZONE_01_STEM, 0.42) if "砖墙与双层柱廊" in n else (ZONE_01_STEM, 0.28)
        if k == "square":
            if n.startswith(("三重台地", "六角碑壁")) or n.startswith("庭树 · 石池"):
                return ZONE_01_STEM, 1.0
            if n.startswith("三道石阶"):
                return ZONE_01_STEM, 0.85   # 三层台地石阶高精度
            if n.startswith("校记 · 碑题"):
                return ZONE_01_STEM, 0.22
            return ZONE_01_STEM, 0.35
        if k == "terrain":
            return ZONE_01_STEM, 1.0
        if k == "gate_tile":
            return ZONE_01_STEM, 0.25
        if k == "ridge":
            return ZONE_01_STEM, 0.18
        if k == "yx_carve":
            return ZONE_01_STEM, 0.35
        if k == "herit_win":
            return ZONE_01_STEM, 0.35
        if k == "curtain":
            return ZONE_01_STEM, 0.2
        if k == "bronze_lamp":
            return ZONE_01_STEM, 0.45
        if k == "south_gate":
            if "题字" in n:
                return ZONE_01_STEM, 0.28
            if "瓦脊" in n or "花池" in n:
                return ZONE_01_STEM, 0.2
            return ZONE_01_STEM, 0.6
        return ZONE_01_STEM, 0.3

    # Zone 02: 外围现代教学 / 湖畔 / 运动 / 天象馆 / 艺术馆
    z2_ratios = {
        "lakeside": 0.85, "north": 0.7, "sports": 0.85, "newfacade": 0.5,
        "sports_det": 0.5, "planet_detail": 0.65, "court_detail": 0.6,
        "road_lamp": 0.6, "parking": 0.7, "bridge_lamp": 0.7,
    }
    if k in z2_ratios:
        return ZONE_02_STEM, z2_ratios[k]
    if k == "mountain":
        return (ZONE_02_STEM, 0.35) if "校名" in n else (ZONE_02_STEM, 0.8)
    if k == "art_bridge":
        if n.startswith("浅滩"):
            return ZONE_02_STEM, 0.35
        return ZONE_02_STEM, 0.75
    # 兜底归入 zone_02
    return ZONE_02_STEM, 0.6


# ---------------------------------------------------------------------------
# 几何烘焙与批量 DECIMATE（纯数据 API + 干净临时场景，无上下文污染）
# ---------------------------------------------------------------------------
def apply_decimate_batch(objs, ratios, tmp_scene):
    to_eval = []
    for ob, r in zip(objs, ratios):
        if r is None or r >= 0.999:
            continue
        for m in list(ob.modifiers):
            ob.modifiers.remove(m)
        mod = ob.modifiers.new(name="Decimate", type="DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = max(0.002, min(1.0, float(r)))
        mod.use_collapse_triangulate = True
        to_eval.append(ob)
    if not to_eval:
        return

    bpy.context.window.scene = tmp_scene
    bpy.context.view_layer.update()
    dg_tmp = bpy.context.evaluated_depsgraph_get()
    for ob in to_eval:
        ev = ob.evaluated_get(dg_tmp)
        me_new = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg_tmp)
        old_me = ob.data
        ob.modifiers.clear()
        ob.data = me_new
        if old_me.users == 0:
            bpy.data.meshes.remove(old_me)
    bpy.context.view_layer.update()


def strip_collider_plant_faces_and_materials(me):
    """删除碰撞网格中夹带的枝叶/草/灯罩面，并清空材质槽（碰撞体无需材质）。"""
    slot_count = len(me.materials)
    if slot_count > 0:
        bad_slots = {i for i, m in enumerate(me.materials) if m and PLANT_OR_LAMP_MAT_RE.search(m.name)}
        if bad_slots:
            bm = bmesh.new()
            bm.from_mesh(me)
            del_faces = [f for f in bm.faces if f.material_index in bad_slots]
            if del_faces:
                bmesh.ops.delete(bm, geom=del_faces, context="FACES")
            bm.to_mesh(me)
            bm.free()
        # 清理可能因删除面残留的无材质索引并清空材质槽
        for p in me.polygons:
            p.material_index = 0
        me.materials.clear()


def delete_temp_objects(objs):
    for ob in objs:
        me = ob.data if ob.type == "MESH" else None
        bpy.data.objects.remove(ob, do_unlink=True)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)


def merge_foliage_tiles(objs, tmp_scene):
    """将减面后的植物按物种前缀/类型 + 空间网格合并为较少的大块，减少 Three.js draw calls。"""
    bpy.context.window.scene = tmp_scene
    bpy.context.view_layer.update()
    buckets = {}
    for ob in objs:
        xs = [c[0] for c in ob.bound_box]
        ys = [c[1] for c in ob.bound_box]
        cx, cy = sum(xs) / 8.0, sum(ys) / 8.0
        nm = ob.name
        species = nm.split(" · ")[0].split(".")[0]
        # 控制分块网格尺度：林带 140m、园林 70m、其余 60m
        cell = 140 if ob.get("col_key") in ("forest",) else (70 if ob.get("col_key") == "garden" else 60)
        key = (ob.get("col_key", "misc"), species, int(math.floor(cx / cell)), int(math.floor(cy / cell)))
        buckets.setdefault(key, []).append(ob)

    merged = []
    prev_selected = []
    for o in objs:
        o.select_set(False)
    for key, group in sorted(buckets.items()):
        # 每块最多 35 个源对象，避免单个网格过大
        for start in range(0, len(group), 35):
            chunk = group[start:start + 35]
            for o in prev_selected:
                try:
                    o.select_set(False)
                except ReferenceError:
                    pass
            prev_selected = list(chunk)
            for o in chunk:
                o.select_set(True)
            active = chunk[0]
            bpy.context.view_layer.objects.active = active
            if len(chunk) > 1:
                bpy.ops.object.join()
            active = bpy.context.view_layer.objects.active
            gx, gy = key[2], key[3]
            safe_species = re.sub(r"[^\w一-鿿]+", "_", key[1])[:18]
            new_name = f"Foliage_{safe_species}_{gx}_{gy}_{start}"
            active.name = new_name
            active.data.name = new_name
            active["source_collection"] = "10/15/other_foliage"
            active["merged_from"] = len(chunk)
            prev_selected = [active]
            merged.append(active)
    for o in prev_selected:
        try:
            o.select_set(False)
        except ReferenceError:
            pass
    return merged


# ---------------------------------------------------------------------------
# glTF 导出封装
# ---------------------------------------------------------------------------
def export_glb_objects(filepath, objs, tmp_scene, materials_mode="EXPORT", collider=False):
    if not objs:
        raise RuntimeError(f"导出对象为空: {filepath}")
    bpy.context.window.scene = tmp_scene
    clear_all_selection()
    for ob in objs:
        ob.hide_set(False)
        ob.hide_render = False
        ob.hide_viewport = False
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    tmp_scene.view_layers[0].update()

    kwargs = dict(
        filepath=str(filepath),
        export_format="GLB",
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_cameras=False,
        export_lights=False,
        export_materials=materials_mode,
        export_extras=True,
    )
    if collider:
        kwargs["export_normals"] = False
        kwargs["export_texcoords"] = False
        kwargs["export_tangents"] = False
    else:
        kwargs["export_normals"] = True
        kwargs["export_texcoords"] = True
        kwargs["export_tangents"] = False

    bpy.ops.export_scene.gltf(**kwargs)
    clear_all_selection()
    info = inspect_glb(filepath)
    log(
        f"已导出 {filepath.name}: {info['bytes'] / 1e6:.2f} MB | "
        f"面数(三角面)={info['faces']:,} | 网格对象节点={info['objects']}"
    )
    return info


# ---------------------------------------------------------------------------
# 场景可见性与包围盒
# ---------------------------------------------------------------------------
def collect_visible_records(sc):
    sc_colls = set(c.name for c in sc.collection.children_recursive)
    vl = sc.view_layers[0]

    lc_excluded = set()
    lc_hidden = set()

    def walk_lc(lc):
        if lc.exclude:
            lc_excluded.add(lc.collection.name)
        if lc.hide_viewport:
            lc_hidden.add(lc.collection.name)
        for ch in lc.children:
            walk_lc(ch)

    walk_lc(vl.layer_collection)

    parent_map = {}

    def build_pm(c):
        for ch in c.children:
            parent_map[ch.name] = c.name
            build_pm(ch)

    build_pm(sc.collection)

    def coll_hidden(cname):
        if cname in lc_excluded or cname in lc_hidden:
            return True
        cur = cname
        while cur and cur in bpy.data.collections:
            c = bpy.data.collections[cur]
            if c.hide_render or c.hide_viewport:
                return True
            cur = parent_map.get(cur)
        return False

    bpy.context.window.scene = sc
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()

    records = []
    skipped_hidden = []
    for o in sc.objects:
        if o.type != "MESH":
            continue
        cols_in = [c.name for c in o.users_collection if c.name in sc_colls]
        if not cols_in:
            skipped_hidden.append((o.name, "不在场景02主集合树内"))
            continue
        cname = cols_in[0]
        if o.hide_render or o.hide_viewport or coll_hidden(cname):
            skipped_hidden.append((o.name, "hide_render/hide_viewport/集合隐藏"))
            continue

        ev = o.evaluated_get(dg)
        mw = ev.matrix_world.copy()
        pts = [mw @ Vector(corner) for corner in ev.bound_box]
        mn = [min(v[i] for v in pts) for i in range(3)]
        mx = [max(v[i] for v in pts) for i in range(3)]
        key = classify_collection(cname)
        me_polys = ev.data.polygons
        tris_est = sum(len(p.vertices) - 2 for p in me_polys)
        rec = {
            "obj": o,
            "name": o.name,
            "col": cname,
            "key": key,
            "mw": mw,
            "bbox_mn": mn,
            "bbox_mx": mx,
            "faces": tris_est,
            "data_ptr": o.data.as_pointer(),
        }
        records.append(rec)

    return records, skipped_hidden, dg


# ---------------------------------------------------------------------------
# 地标、出生点与巡游机位计算（全部基于真实几何 + 射线高程验证，并转 Three.js）
# ---------------------------------------------------------------------------
def compute_landmarks_and_bounds(records, sc, dg, survey):
    rec_by_name = {r["name"]: r for r in records}

    def find_objs(col_prefix=None, name_pred=None):
        out = []
        for r in records:
            if col_prefix and not r["col"].startswith(col_prefix):
                continue
            if name_pred and not name_pred(r["name"]):
                continue
            out.append(r)
        return out

    def union_bbox(recs):
        mn = [min(r["bbox_mn"][i] for r in recs) for i in range(3)]
        mx = [max(r["bbox_mx"][i] for r in recs) for i in range(3)]
        return mn, mx

    def ray_down(x, y, z0=200.0, zmin=-20.0):
        hit, loc, norm, idx, obj, _ = sc.ray_cast(
            dg, Vector((x, y, z0)), Vector((0.0, 0.0, -1.0)), distance=z0 - zmin
        )
        if not hit:
            return None
        return {
            "z": float(loc.z),
            "object": obj.name,
            "normal_bl": [round(float(norm.x), 4), round(float(norm.y), 4), round(float(norm.z), 4)],
        }

    def ray_up(x, y, z0, dist):
        hit, loc, norm, idx, obj, _ = sc.ray_cast(
            dg, Vector((x, y, z0)), Vector((0.0, 0.0, 1.0)), distance=dist
        )
        return (obj.name if hit else None)

    def ray_segment_clear(a, b, clear_radius=10.0):
        va, vb = Vector(a), Vector(b)
        d = vb - va
        dist = d.length
        if dist < 1e-3:
            return True, None
        # 目标点位于建筑中心，视线到达建筑外轮廓半径范围即视为通畅（避免被目标自身立面判为遮挡）
        check_dist = max(1.0, dist - clear_radius)
        hit, loc, norm, idx, obj, _ = sc.ray_cast(dg, va, d.normalized(), distance=check_dist)
        return (not hit), (obj.name if hit else None)

    # world_bounds：取导出的 3 个渲染包世界范围（排除 6.5km 背景平面 背景·全景，防止中心被拉飞）
    bmin = [1e18] * 3
    bmax = [-1e18] * 3
    for r in records:
        if r["name"].startswith("背景 · 全景"):
            continue
        for i in range(3):
            bmin[i] = min(bmin[i], r["bbox_mn"][i])
            bmax[i] = max(bmax[i], r["bbox_mx"][i])
    # Blender min/max -> Three.js (x, z, -y) 时 Z 轴方向翻转，min_z_three = -max_y_bl
    three_min = [round(bmin[0], 3), round(bmin[2], 3), round(-bmax[1], 3)]
    three_max = [round(bmax[0], 3), round(bmax[2], 3), round(-bmin[1], 3)]
    three_center = [round(0.5 * (three_min[i] + three_max[i]), 3) for i in range(3)]
    world_bounds = {
        "min": three_min,
        "max": three_max,
        "center": three_center,
        "size": [round(three_max[i] - three_min[i], 3) for i in range(3)],
        "coordinate_space": "Three.js right-handed Y-Up (x, z, -y from Blender)",
        "note": "由三个渲染分区导出网格的世界包围盒合并计算（不含6.5km远景背景平板），已转为Three.js右手系Y-Up。",
        "blender_min": [round(v, 3) for v in bmin],
        "blender_max": [round(v, 3) for v in bmax],
    }

    # spawn_point：校门牌坊（Y=0）正南广场地面，高于真实地面 1.65m，面向牌坊与逸仙堂
    sp_x, sp_y = 0.0, -23.0   # 位于叠彩花坛(Y -19.4~-12.0)以南的平整广场甬道上
    sp_ground = ray_down(sp_x, sp_y, z0=3.2, zmin=-5.0)
    if sp_ground is None:
        raise RuntimeError("spawn_point 地面射线未命中地面！")
    gz = sp_ground["z"]
    headroom_hit_obj = ray_up(sp_x, sp_y, gz + 0.5, 3.2)
    spawn_bl = [sp_x, sp_y, gz + 1.65]
    yx_center_rec = rec_by_name["逸仙堂 · 五开间红砖楼"]
    yx_min, yx_max = yx_center_rec["bbox_mn"], yx_center_rec["bbox_mx"]
    yx_cx = 0.5 * (yx_min[0] + yx_max[0])
    yx_cy = 0.5 * (yx_min[1] + yx_max[1])
    yx_base_z = yx_min[2]
    # 面向牌坊校名（0, 0, ~6.5）与逸仙堂中上部之间的视线锚点
    sp_target_bl = [0.0, -6.0, 6.8]
    spawn_three = bl_to_three(*spawn_bl)
    target_three = bl_to_three(*sp_target_bl)
    fx, fy, fz = [target_three[i] - spawn_three[i] for i in range(3)]
    flen = math.sqrt(fx * fx + fy * fy + fz * fz)
    forward_three = [round(fx / flen, 5), round(fy / flen, 5), round(fz / flen, 5)]
    spawn_point = {
        "position": spawn_three,
        "target": target_three,
        "look_at": target_three,
        "forward": forward_three,
        "rotation_y_rad": round(math.atan2(-forward_three[0], -forward_three[2]), 5),
        "height_above_ground_m": 1.65,
        "blender_position": [round(v, 4) for v in spawn_bl],
        "blender_target": [round(v, 4) for v in sp_target_bl],
        "raycast_ground_z": round(gz, 4),
        "ground_raycast": {
            "verified": True,
            "hit_object": sp_ground["object"],
            "ground_z_blender": round(gz, 4),
            "ground_y_three": round(gz, 4),
            "normal_three": bl_to_three(*sp_ground["normal_bl"]),
            "ray_origin_blender": [sp_x, sp_y, 3.2],
            "ray_direction_blender": [0.0, 0.0, -1.0],
            "headroom_clear": headroom_hit_obj is None,
            "obstruction_above": headroom_hit_obj,
        },
        "facing_note": "面向北（Three.js -Z），沿中轴正对宋庆龄题字校门牌坊（Three.js Z≈0）与逸仙堂（Three.js Z≈-75.5）。",
    }

    def support_hit(x, y, z, lid):
        # 同高的墙底和基础顶面可重叠，单独选取向上承托面，避免误取楼板背面。
        from mathutils.bvhtree import BVHTree
        origin_z = z+.16
        hit = ray_down(x, y, z0=origin_z, zmin=z-1.5)
        if hit and hit["normal_bl"][2] >= .6:
            return hit
        candidates = []
        for r in records:
            if not all(r["bbox_mn"][j] <= t <= r["bbox_mx"][j] for j,t in enumerate((x,y))):
                continue
            if r["key"] not in ("terrain", "square", "lakeside", "north", "mountain"):
                continue
            ob = r["obj"].evaluated_get(dg)
            mesh = ob.data
            mesh.calc_loop_triangles()
            verts = [ob.matrix_world @ v.co for v in mesh.vertices]
            faces = [tuple(t.vertices) for t in mesh.loop_triangles if t.normal.z > .6]
            tree = BVHTree.FromPolygons(verts, faces, all_triangles=True)
            p, n, _, _ = tree.ray_cast(Vector((x, y, origin_z)), Vector((0,0,-1)), 1.7)
            if p is not None and n.z >= .6:
                candidates.append(dict(z=p.z, normal_bl=list(n), object=r["name"]))
        if not candidates:
            raise RuntimeError(f"{lid} 缺少向上承托面")
        return max(candidates, key=lambda h: h["z"])

    # 单个地标构造辅助：校验机位在地面之上且视线通畅（自动微调抬高机位）
    def make_landmark(lid, name, category, zone_stem, pos_bl, cam_bl_hint, tgt_bl, desc, clear_radius=10.0):
        # 地标 position 采用 (x, y_ground_or_base, -z_bl) -> Three [x, base_z, -y_bl]
        pos_three = bl_to_three(*pos_bl)
        tgt_three = bl_to_three(*tgt_bl)
        cx, cy, cz_hint = cam_bl_hint
        cam_ground = ray_down(cx, cy, z0=max(cz_hint + 40.0, 120.0), zmin=-15.0)
        cam_gz = cam_ground["z"] if cam_ground else 0.0
        chosen_cam_bl = None
        sight_clear = False
        blocker = None
        for lift in (0.0, 3.0, 7.0, 12.0, 20.0):
            cz = max(cz_hint + lift, cam_gz + 2.5)
            cand = (cx, cy, cz)
            ok, hit_name = ray_segment_clear(cand, tgt_bl, clear_radius=clear_radius)
            chosen_cam_bl = cand
            blocker = hit_name
            if ok:
                sight_clear = True
                break
        cam_three = bl_to_three(*chosen_cam_bl)
        cam_ground_three = bl_to_three(cx, cy, cam_gz)
        return {
            "id": lid,
            "name": name,
            "category": category,
            "zone": zone_stem,
            "zone_asset": f"assets/zones/{zone_stem}.glb",
            "position": pos_three,
            "camera_pos": cam_three,
            "camera_target": tgt_three,
            "description": desc,
            "blender_position": [round(v, 4) for v in pos_bl],
            "blender_camera_pos": [round(v, 4) for v in chosen_cam_bl],
            "blender_camera_target": [round(v, 4) for v in tgt_bl],
            "verification": {
                "coordinate_rule": "three = (x, z, -y) from Blender",
                "camera_ground_raycast_object": cam_ground["object"] if cam_ground else None,
                "camera_ground_elevation_three_y": cam_ground_three[1],
                "camera_above_ground_m": round(chosen_cam_bl[2] - cam_gz, 3),
                "sightline_clear_to_target": sight_clear,
                "sightline_last_blocker": blocker if not sight_clear else None,
            },
        }

    landmarks = []

    # 1. 校门牌坊（宋庆龄题字）
    gate_rec = rec_by_name["中门 · 红砖方墩与石枋"]
    g_mn, g_mx = gate_rec["bbox_mn"], gate_rec["bbox_mx"]
    g_ground = ray_down(0.0, 0.0, z0=3.5)["z"]
    landmarks.append(make_landmark(
        "gate_paifang", "校门牌坊", "gate", ZONE_01_STEM,
        [0.5 * (g_mn[0] + g_mx[0]), 0.5 * (g_mn[1] + g_mx[1]), round(g_ground, 3)],
        [0.0, -24.5, 4.8], [0.0, 0.0, 6.2],
        "中山纪念中学老校区三连牌坊式山门，红墙绿琉璃瓦、仿清官式高脊飞檐，中门门楼正中题有宋庆龄题写的“中山纪念中学”校名（据公开校史资料，1978年题写）。门洞南北贯通，向南为前导广场，向北接中山广场三层台地。",
        clear_radius=3.0,
    ))

    # 2. 中山广场
    # 42号点正投影到牌坊中线，保留第18版沿轴距离。
    sq_y = survey.xy[42][1]
    sq_g = ray_down(0.0, sq_y, z0=2.0)
    if not sq_g or "广场" not in sq_g["object"] or sq_y >= 0:
        raise RuntimeError("中山广场落点不在牌坊正南前广场")
    landmarks.append(make_landmark(
        "zhongshan_square", "中山广场", "plaza", ZONE_01_STEM,
        [0.0, sq_y, sq_g["z"]],
        [15.0, -47.0, 18.0], [0.0, sq_y+5, 1.2],
        "中山广场位于牌坊正南，是进入翠亨旧址的前广场。从这里向北穿过牌坊，循三层石阶而上，依次经过纪念浮雕、六角碑壁，抵达逸仙堂。",
    ))

    # 3-6. 四座对称堂舍（位置从真实网格世界包围盒计算）
    hall_specs = [
        ("haodongtang", "皓东堂", "皓东堂 · 砖墙与双层柱廊", (-18.0, 11.2), (-8.0, 11.2, 5.8),
         "老校区民国一期（1931—1934）堂舍之一，位于中轴西侧，纪念孙中山同乡挚友陆皓东（1868—1895）。陆皓东为广东香山翠亨村人，1895年乙未广州起义失败后牺牲，被孙中山誉为为中国共和革命而牺牲之第一人。建筑为红墙绿琉璃瓦歇山顶与双层柱廊形制。"),
        ("shoupingtang", "寿屏堂", "寿屏堂 · 砖墙与双层柱廊", (18.0, 11.2), (8.0, 11.2, 5.8),
         "位于中轴东侧的民国一期堂舍（1931—1934），与西侧皓东堂隔轴对称。堂名“寿屏”纪念孙中山长兄孙眉（字寿屏，1854—1915），孙眉早年赴檀香山垦殖经商，长期资助孙中山求学与革命事业。建筑采用红墙绿琉璃瓦歇山顶与朱红柱廊。"),
        ("helingtang", "鹤龄堂", "鹤龄堂 · 砖墙与双层柱廊", (-16.0, 42.0), (-7.0, 42.0, 9.2),
         "老校区中轴西侧堂舍（民国一期，1931—1934），位于皓东堂以北台地，与东侧哲生堂相对。纪中早期堂舍多以孙中山亲属故旧命名以寄追思；公开校史资料将其与孙中山少年挚友、“四大寇”之一的杨鹤龄相关联（具体匾额沿革以现场碑刻为准）。建筑红墙绿瓦、高脊飞檐并设雕花石栏柱廊。"),
        ("zheshengtang", "哲生堂", "哲生堂 · 砖墙与双层柱廊", (16.0, 42.0), (7.0, 42.0, 9.2),
         "位于中轴东侧、寿屏堂以北台地的民国一期堂舍，与西侧鹤龄堂对称相望，绿琉璃瓦歇山顶、红墙朱柱。公开资料对“哲生堂/庆龄堂”命名沿革记载不一：一载庆龄堂原名哲生堂纪念宋庆龄，亦有与孙科（号哲生）相关的表述，本模型沿用原场景堂名并保留现场碑刻复核说明。"),
    ]
    for lid, lname, obj_name, (ex, ey), cam_hint, desc in hall_specs:
        hr = rec_by_name[obj_name]
        hcx = 0.5 * (hr["bbox_mn"][0] + hr["bbox_mx"][0])
        hcy = 0.5 * (hr["bbox_mn"][1] + hr["bbox_mx"][1])
        fg = ray_down(ex, ey, z0=25.0)
        gz_h = fg["z"] if fg else hr["bbox_mn"][2]
        landmarks.append(make_landmark(
            lid, lname, "heritage_hall", ZONE_01_STEM,
            [round(hcx, 3), round(hcy, 3), round(gz_h, 3)],
            cam_hint, [round(hcx, 3), round(hcy, 3), round(gz_h + 5.2, 3)], desc,
        ))

    # 7. 逸仙堂
    yx_fg = ray_down(0.0, 62.0, z0=17.2)  # 低于门廊挑檐，打在台基/台阶前
    landmarks.append(make_landmark(
        "yixiantang", "逸仙堂", "heritage_hall", ZONE_01_STEM,
        [round(yx_cx, 3), round(yx_cy, 3), round(yx_base_z, 3)],
        [-5.0, 47.0, 13.5], [round(yx_cx, 3), round(yx_cy, 3), round(yx_base_z + 6.5, 3)],
        "老校区中轴最高核心台地上的主体建筑，民国二期工程（1934年动工、1936年建成），原为礼堂与图书馆。“逸仙”为孙中山字号。主体五开间红墙朱柱，覆蓝琉璃瓦（区别于配堂绿瓦），高脊飞檐、三色彩绘梁枋与八字石阶雕栏构成纪中标志性的建筑景观。",
        clear_radius=14.0,
    ))

    # 8-9. 慕贞堂、东办公楼
    for lid, lname, obj_name, desc in [
        ("muzhentang", "慕贞堂", "慕贞堂 · 砖墙与双层柱廊",
         "位于逸仙堂西侧第三级高台地上的民国一期堂舍（1931—1934），红墙绿琉璃瓦歇山顶、双层柱廊。公开校史明确“逸仙堂西侧为慕贞堂”，纪念孙中山元配夫人卢慕贞（1867—1952，广东香山外沙村人）。"),
        ("dongban_office", "东办公楼", "东办公楼 · 砖墙与双层柱廊",
         "位于逸仙堂东侧高台地上，与西侧慕贞堂隔中轴对称布置，模型命名为东办公楼。红墙绿琉璃瓦歇山顶与双层柱廊形制，是中轴文物保护建筑群东侧的重要堂舍。"),
    ]:
        hr = rec_by_name[obj_name]
        hcx = 0.5 * (hr["bbox_mn"][0] + hr["bbox_mx"][0])
        hcy = 0.5 * (hr["bbox_mn"][1] + hr["bbox_mx"][1])
        bz = hr["bbox_mn"][2]
        landmarks.append(make_landmark(
            lid, lname, "heritage_hall", ZONE_01_STEM,
            [round(hcx, 3), round(hcy, 3), round(bz, 3)],
            [round(hcx, 3), round(hcy - 21.0, 3), round(bz + 7.0, 3)],
            [round(hcx, 3), round(hcy, 3), round(bz + 5.5, 3)], desc,
        ))

    # 10. 天象馆
    txr = rec_by_name["天象馆 · 环廊与基座"]
    txcx = 0.5 * (txr["bbox_mn"][0] + txr["bbox_mx"][0])
    txcy = 0.5 * (txr["bbox_mn"][1] + txr["bbox_mx"][1])
    txbz = txr["bbox_mn"][2]
    landmarks.append(make_landmark(
        "tianxiangguan", "天象馆", "observatory", ZONE_02_STEM,
        [round(txcx, 3), round(txcy, 3), round(txbz, 3)],
        [txcx, txcy - 35.0, 13.5], [txcx, txcy, 10.5],
        "位于中轴西南侧、邻近运动球场的特色文化场馆（模型“天象馆”组），三重攒尖琉璃瓦圆檐层层收分，顶立鎏金宝顶，环以朱柱与弧形窗带；前方星穹广场铺有星轨石拼花与方位玫瑰，融合传统楼阁形制与天文科普主题。",
        clear_radius=16.0,
    ))

    # 11. 萧友梅艺术馆与状元桥
    ar = rec_by_name["湖畔 · 弧形场馆"]
    acx = 0.5 * (ar["bbox_mn"][0] + ar["bbox_mx"][0])
    acy = 0.5 * (ar["bbox_mn"][1] + ar["bbox_mx"][1])
    abz = max(ar["bbox_mn"][2], 0.0)
    landmarks.append(make_landmark(
        "xiaoyoumei_art_museum", "萧友梅艺术馆与状元桥", "art_museum", ZONE_02_STEM,
        [round(acx, 3), round(acy, 3), round(abz, 3)],
        [acx - 57, acy - 36, 43], [acx, acy - 7, abz + 10],
        "萧友梅（1884—1940）为广东中山人、中国近代著名音乐教育家与作曲家、国立音乐院创办人之一。艺术馆坐落在兰溪湖东岸的广场上。弧形主剧场西侧临水，南侧是带采光天窗的银白展馆与方形附楼。沿跨湾石桥可步行至初中学堂。",
        clear_radius=22.0,
    ))

    # 12. 田径场
    tr = rec_by_name["田径场 · 塑胶场地与径赛八道"]
    tcx = 0.5 * (tr["bbox_mn"][0] + tr["bbox_mx"][0])
    tcy = 0.5 * (tr["bbox_mn"][1] + tr["bbox_mx"][1])
    tg = ray_down(tcx, tcy, z0=15.0)
    landmarks.append(make_landmark(
        "track_field", "田径场", "sports", ZONE_02_STEM,
        [round(tcx, 3), round(tcy, 3), round(tg["z"] if tg else 0.13, 3)],
        [tcx, tcy - 78.0, 52.0], [tcx, tcy, 0.5],
        "位于校园西南侧的标准田径运动场，铺设八条塑胶环形跑道与足球场草皮，设有分道起点标线、球门及红色缓冲带。西侧红砖后厅看台配白色挑篷顶棚与阶梯座席，是纪中体育教学与运动赛事的主要场地。",
    ))

    # 13. 湖畔教学区（逸仙湖东翼 + 湖东教学楼）
    lt_recs = find_objs("12", lambda n: n.startswith(("逸仙湖 · 东翼", "湖东 · 教学楼")))
    if lt_recs:
        lmn, lmx = union_bbox(lt_recs)
        lcx, lcy = 0.5 * (lmn[0] + lmx[0]), 0.5 * (lmn[1] + lmx[1])
    else:
        lmn = [0, 0, 0]
        lcx, lcy = -179.0, 105.0
    lbz = lmn[2]
    landmarks.append(make_landmark(
        "lakeside_teaching", "湖畔教学区", "teaching", ZONE_02_STEM,
        [round(lcx, 3), round(lcy, 3), round(lbz, 3)],
        [lcx - 52.0, lcy, 30.0], [round(lcx, 3), round(lcy, 3), round(lbz + 8.5, 3)],
        "机位面向逸仙湖东翼与湖东教学楼。沿湖岸向南可到新华学堂和兰溪湖，状元桥西端的岸边步道直通高一学堂，隔校道便是高二学堂的新综合楼。",
    ))

    # 14. 北区教学生活区（西北区学生公寓群为观景主体）
    nr_recs = find_objs("13", lambda n: n.startswith("西北区 · 学生公寓"))
    if not nr_recs:
        nr_recs = find_objs("13")
    nmn, nmx = union_bbox(nr_recs)
    ncx, ncy = 0.5 * (nmn[0] + nmx[0]), 0.5 * (nmn[1] + nmx[1])
    nbz = nmn[2]
    landmarks.append(make_landmark(
        "north_living_teaching", "北区教学生活区", "residential", ZONE_02_STEM,
        [round(ncx, 3), round(ncy, 3), round(nbz, 3)],
        [ncx + 65.0, ncy, 48.0], [round(ncx, 3), round(ncy, 3), round(nbz + 12.0, 3)],
        "位于校园北部与西北片区的现代教学和生活组团，包含多栋学生公寓、宿舍侧翼、教工宿舍、膳堂与综合楼。楼群以行列式院落与连廊组合布置；本机位以西北区学生公寓群为主要观景对象，可概览北区生活区尺度与布局。",
    ))

    # 15. 山径亭台（寿屏山山顶亭）
    pvr = rec_by_name["山顶 · 亭"]
    pcx = 0.5 * (pvr["bbox_mn"][0] + pvr["bbox_mx"][0])
    pcy = 0.5 * (pvr["bbox_mn"][1] + pvr["bbox_mx"][1])
    pbz = pvr["bbox_mn"][2]
    landmarks.append(make_landmark(
        "shanxing_pavilions", "山径亭台", "pavilion", ZONE_02_STEM,
        [round(pcx, 3), round(pcy, 3), round(pbz, 3)],
        [pcx + 27.0, pcy - 29.0, pbz + 22.0], [round(pcx, 3), round(pcy, 3), round(pbz + 5.0, 3)],
        "寿屏山林地上的登山游径与观景亭台群（本机位对准寿屏山山顶亭），沿山脊铺设登山石阶与林间游径，串联山顶亭、丹心亭、湖亭等传统攒尖凉亭，登高可俯瞰逸仙堂蓝瓦屋顶与全校三层台地格局。",
    ))

    # 16. 红绿篮球场（42 球场细部中的 3 片篮球场）
    bb_recs = find_objs("42", lambda n: n.startswith("篮球场 · 弧线"))
    bmn, bmx = union_bbox(bb_recs)
    bcx, bcy = 0.5 * (bmn[0] + bmx[0]), 0.5 * (bmn[1] + bmx[1])
    bg = ray_down(bcx, bcy, z0=10.0)
    landmarks.append(make_landmark(
        "basketball_courts", "红绿篮球场", "sports", ZONE_02_STEM,
        [round(bcx, 3), round(bcy, 3), round(bg["z"] if bg else bmn[2], 3)],
        [bcx, bcy - 34.0, 24.0], [round(bcx, 3), round(bcy, 3), round((bg["z"] if bg else 0.15) + 0.8, 3)],
        "位于天象馆南侧球场组团的室外篮球场（多片场地并列），采用赤陶红与海松绿双色运动硅胶面层配白色划线，配钢化玻璃篮板篮球架、球网与外围护网，红绿相映，是校园日常球类活动的集中场地。",
    ))

    # 17-20. 补充地标：南门楼、纪念浮雕、六角碑墙、逸仙湖
    sgr = rec_by_name["南门 · 中楼 · 歇山青瓦"]
    sgcx = 0.5 * (sgr["bbox_mn"][0] + sgr["bbox_mx"][0])
    sgcy = 0.5 * (sgr["bbox_mn"][1] + sgr["bbox_mx"][1])
    sg_walk = rec_by_name["南门 · 入口 · 花岗岩步道与路桩"]
    sgbz = sg_walk["bbox_mn"][2]
    landmarks.append(make_landmark(
        "south_gate_tower", "外南门楼（碧瓦门楼）", "gate", ZONE_01_STEM,
        [round(sgcx, 3), round(sgcy, 3), round(sgbz, 3)],
        [0.0, sgcy - 22.0, 7.0], [round(sgcx, 3), round(sgcy, 3), round(sgbz + 5.6, 3)],
        "位于主牌坊以南的外南门楼建筑群（模型“南门”细部组），含歇山顶中楼、东西两侧门房与花岗岩入口步道，门侧设校名题字，形成进入翠亨老校区前的南向门户序列。",
        clear_radius=8.0,
    ))

    rfr = rec_by_name["孙中山先生纪念浮雕 · 1866—1925"]
    rfcy = 0.5 * (rfr["bbox_mn"][1] + rfr["bbox_mx"][1])
    rfbz = rfr["bbox_mn"][2]
    landmarks.append(make_landmark(
        "sun_memorial_relief", "孙中山纪念浮雕", "memorial", ZONE_01_STEM,
        [0.0, round(rfcy, 3), round(rfbz, 3)],
        [-6.5, rfcy - 11.0, rfbz + 3.2], [0.0, round(rfcy, 3), round(rfbz + 1.9, 3)],
        "位于中山广场中轴台地段上的孙中山纪念浮雕（铭文“1866—1925”标示孙中山生卒年份），处在校门牌坊通往台地大台阶与逸仙堂的轴线序列中段，与六角碑壁共同构成校园近代纪念叙事节点。",
    ))

    str_ = rec_by_name["六角碑壁 · 总理故乡纪念学校记"]
    stcy = 0.5 * (str_["bbox_mn"][1] + str_["bbox_mx"][1])
    stbz = str_["bbox_mn"][2]
    landmarks.append(make_landmark(
        "hexagonal_stele", "六角碑墙《总理故乡纪念学校记》", "memorial", ZONE_01_STEM,
        [0.0, round(stcy, 3), round(stbz, 3)],
        [11.0, stcy - 14.0, stbz + 5.0], [0.0, round(stcy, 3), round(stbz + 3.6, 3)],
        "中山广场上层台地的碑壁纪念构筑（模型“六角碑壁 · 总理故乡纪念学校记”），碑面镌刻《总理故乡纪念学校记》碑题与碑文，记述纪念中学建校缘起；据公开校史资料碑文撰于1934年前后。碑壁坐落于大台阶与逸仙堂之间。",
    ))

    lkr = rec_by_name["映波 · 逸仙湖"]
    lkcx = 0.5 * (lkr["bbox_mn"][0] + lkr["bbox_mx"][0])
    lkcy = 0.5 * (lkr["bbox_mn"][1] + lkr["bbox_mx"][1])
    lk_z = lkr["bbox_mx"][2]
    landmarks.append(make_landmark(
        "yixian_lake", "逸仙湖", "lake", ZONE_01_STEM,
        [round(lkcx, 3), round(lkcy, 3), round(lk_z, 3)],
        [lkcx, lkcy - 72.0, 42.0], [round(lkcx, 3), round(lkcy, 3), round(lk_z, 3)],
        "位于文保中轴西侧的开阔湖泊（模型“逸仙湖”水域），湖面与石砌驳岸、曲岸及环湖校道相接，西望西区小湖与湖畔教学组团，东望纪中三层台地建筑群，是校园山水格局与慢行漫游的重要景观核。",
    ))

    # 地标坐标以实际几何为准，保留第18版投影供对齐复核。
    ids = dict(zip((lm["id"] for lm in landmarks),
                   [1, 42, 38, 3, 40, 39, 2, 41, None, 28, 26, 25, None, None, None, 64, None, None, None, 46]))
    # 上游名称沿用旧底图。以标注图中广场以南、篮球场以西的两栋实体屋脊定位。
    anchors = {5: "西侧教学楼", 58: "初静堂", 43: "科学馆", 48: "映波 · 北区 · 心镜湖",
               "shouping_deck": "寿屏山 · 2026 山顶观景平台", "waterside_pavilion": "O6 · 红柱水亭"}
    # 桥心与湖面使用生成几何时登记的坐标。
    fixed = {32: (-250, 6)}
    for i, lid, name, category, offset, height, desc in VIEWS:
        ids[lid] = i
        if i in fixed:
            x, y = fixed[i]
        elif (i or lid) in survey.sites:
            x, y = survey.sites[i or lid]
        else:
            rec = rec_by_name[anchors[i or lid]]
            x, y = [(a+b)/2 for a, b in zip(rec["bbox_mn"][:2], rec["bbox_mx"][:2])]
        top = 24 if lid == "shouping_deck" else (5 if i in (13,14,59,60,61,62) else 2.5)
        if i == 45:
            top = 40  # 小球馆标记落在金色屋脊顶面
        elif i == 21:
            top = .63  # 书房勒脚高于室内地面，从台基上方探测
        hit = ray_down(x, y, z0=top, zmin=-1)
        if not hit:
            raise RuntimeError(f"{name} 基底射线未命中")
        if i in (33, 45, 58, 43, 22, 19) or lid == "junior_academy":
            roof = ray_down(x, y, z0=50, zmin=5)
            expected = anchors.get(i, "O6 · "+name)
            if not roof or not roof["object"].startswith(expected):
                raise RuntimeError(f"{name} 地标偏离目标屋面 {roof}")
        z = hit["z"]
        dx, dy, dz = offset
        zone = ZONE_01_STEM if i == 48 else ZONE_02_STEM
        lm = make_landmark(lid, name, category, zone, [x, y, z], [x+dx, y+dy, z+dz],
                           [x, y, z+height], desc, clear_radius=4 if category in ("lake","stairs","bridge") else 9)
        # 大楼中心在墙后，取射线首次命中的目标外立面作为实际注视点。
        targets = ("O6 · "+name, anchors.get(i or lid, "O6 · "+name))
        if not lm["verification"]["sightline_clear_to_target"]:
            cam = Vector(lm["blender_camera_pos"])
            to = Vector(lm["blender_camera_target"])-cam
            ok, point, _, _, obj, _ = sc.ray_cast(dg, cam, to.normalized(), distance=to.length)
            if not ok or not obj.name.startswith(targets):
                raise RuntimeError(f"{name} 观景视线受阻 {obj.name if ok else None}")
            lm = make_landmark(lid, name, category, zone, [x, y, z], cam, point, desc, clear_radius=.05)
        landmarks.append(lm)

    for lm in landmarks:
        lid = lm["id"]
        i = ids[lid]
        x, y, z = lm["blender_position"]
        hit = support_hit(x, y, z, lid)
        if hit is None or hit["normal_bl"][2] < .6:
            raise RuntimeError(f"{lid} 地面射线未命中可用表面 {hit}")
        lm["blender_position"][2] = round(hit["z"], 4)
        lm["position"] = bl_to_three(*lm["blender_position"])
        lm["verification"]["ground_raycast"] = dict(verified=True, hit_object=hit["object"],
            ground_z_blender=round(hit["z"], 4), normal_blender=hit["normal_bl"],
            ray_origin_blender=[x, y, round(z+.16, 4)])
        if not lm["verification"]["sightline_clear_to_target"] or not lm["verification"]["camera_ground_raycast_object"]:
            raise RuntimeError(f"{lid} 机位或视线验证未通过")
        if i:
            lm["survey"] = {"id": i, "match": survey.rows[i]["匹配"],
                            "projected_xy": [round(v, 3) for v in survey.xy[i]],
                            "offset_m": round(math.dist((x,y), survey.xy[i]), 3)}

    # 巡游关键帧：牌坊广场 -> 穿过牌坊 -> 中山广场三级台地 -> 逸仙堂正面 -> 俯瞰全校湖畔与运动场
    raw_tour = [
        ("tour_01_gate_forecourt", "牌坊广场远眺", [0.0, -34.0, 3.6], [0.0, 5.0, 7.0], 1.8,
         "镜头自牌坊正南广场缓缓推近，红墙绿瓦的三连牌坊与远处高台上的逸仙堂构成纵深画幅。"),
        ("tour_02_before_paifang", "牌坊正前仰观校名", [0.0, -22.0, 2.6], [0.0, 0.0, 6.4], 1.8,
         "来到宋庆龄题字牌坊正前方，低角度仰观琉璃门楼与校名题字，花坛位于视线下方。"),
        ("tour_03_through_gate", "穿过牌坊门洞", [0.0, 0.0, 1.76], [0.0, 38.0, 6.5], 1.7,
         "以步行视角穿入门洞中心（地面射线验证，视线高1.7m），前方中山广场台地与台阶豁然展开。"),
        ("tour_04_terrace_stairs", "中山广场三级台地大台阶", [4.0, 26.0, 4.8], [0.0, 54.0, 8.5], 2.0,
         "沿中山广场台地甬道拾级而上，镜头掠过三道石阶石栏，朝向上层碑壁与台地。"),
        ("tour_05_stele_and_axis", "六角碑壁回望与仰视", [-9.0, 43.0, 6.4], [0.0, 54.5, 8.2], 2.2,
         "行至六角碑壁侧前方，近观《总理故乡纪念学校记》碑刻与层叠台地。"),
        ("tour_06_yixiantang_front", "逸仙堂正面与八字石阶", [0.0, 48.0, 13.0], [0.0, yx_cy, yx_base_z + 6.0], 3.0,
         "机位抬升至碑壁之上，正对逸仙堂南立面，完整呈现八字石阶、彩绘梁枋与蓝琉璃瓦大屋顶。"),
        ("tour_07_turn_to_lake", "拉升转向逸仙湖与湖畔", [-80.0, -15.0, 74.0], [-235.0, 82.0, 4.0], 20.0,
         "镜头自中轴向西南高空拉升转向，俯瞰逸仙湖湖面与湖畔现代教学楼群。"),
        ("tour_08_campus_panorama", "俯瞰全校湖畔与运动场", [165.0, -370.0, 178.0], [-150.0, -40.0, 5.0], 40.0,
         "升至全校东南高空大全景，西望田径场、红绿球场、天象馆、萧友梅艺术馆湖区与文保中轴全景。"),
    ]
    tour_keyframes = []
    t_acc = 0.0
    durs = [0.0, 5.5, 6.0, 6.5, 6.0, 7.0, 7.0, 8.0]
    for i, (tid, tname, pbl_hint, tbl, min_h, tdesc) in enumerate(raw_tour):
        px, py, pz_hint = pbl_hint
        # 低空机位从较低起点向下打射线，避免被屋檐/屋顶挡住导致落在屋顶上
        z0_ray = min(pz_hint + 2.0, 16.0) if pz_hint < 20 else pz_hint + 40.0
        gr = ray_down(px, py, z0=z0_ray)
        g_z = gr["z"] if gr else 0.0
        pz = max(pz_hint, g_z + min_h) if pz_hint < 20 else pz_hint
        if pz_hint >= 20:
            # 高空机位仍需高于地面至少 12m
            pz = max(pz_hint, g_z + 12.0)
        pos_bl = [round(px, 4), round(py, 4), round(pz, 4)]
        pos_three = bl_to_three(*pos_bl)
        tgt_three = bl_to_three(*tbl)
        t_acc += durs[i]
        tour_keyframes.append({
            "id": tid,
            "name": tname,
            "time": round(t_acc, 3),
            "duration_hint_s": durs[i],
            "position": pos_three,
            "target": tgt_three,
            "camera_pos": pos_three,
            "camera_target": tgt_three,
            "blender_position": pos_bl,
            "blender_target": [round(v, 4) for v in tbl],
            "ground_elevation_blender_z": round(g_z, 4),
            "height_above_ground_m": round(pz - g_z, 3),
            "description": tdesc,
        })
    # time 从 0 开始更自然：重排为起始时刻
    cum = 0.0
    for i, kf in enumerate(tour_keyframes):
        if i == 0:
            kf["time"] = 0.0
        else:
            cum += durs[i]
            kf["time"] = round(cum, 3)

    return {
        "world_bounds": world_bounds,
        "spawn_point": spawn_point,
        "landmarks": landmarks,
        "tour_keyframes": tour_keyframes,
        "landmarks_bl_bounds_excluded_note": "背景 · 全景",
    }


# ---------------------------------------------------------------------------
# 主流程
# ---------------------------------------------------------------------------
def main():
    t_start = time.time()
    for d in (ZONES_DIR, COLLIDERS_DIR, ASSETS_DIR):
        d.mkdir(parents=True, exist_ok=True)

    blend_sha_before = sha256_file(BLEND_PATH)
    log(f"源 blend SHA-256 (导出前): {blend_sha_before}")
    if blend_sha_before != EXPECTED_BLEND_SHA256:
        raise RuntimeError("源 blend 哈希与初始记录不同，请先核对场景及替换范围。")

    # 1. 定位并激活目标场景 02
    target_scene = None
    for sc in bpy.data.scenes:
        if sc.name.startswith("02") and "全校沙盘" in sc.name:
            target_scene = sc
            break
    if target_scene is None:
        raise RuntimeError("未找到场景 '02  |  翠亨 · 全校沙盘'")
    bpy.context.window.scene = target_scene
    bpy.context.view_layer.update()
    log(f"已激活并读取场景: {target_scene.name}，总对象数={len(target_scene.objects)}")
    survey = apply_2026_patches(target_scene)

    # 2. 清理材质为 Principled BSDF 友好格式
    mat_stats = clean_materials()
    log(f"材质清理完成: {mat_stats}")

    # 3. 收集可见网格（自动剔除隐藏对象）
    records, skipped_hidden, dg_sc = collect_visible_records(target_scene)
    log(
        f"可见网格对象数={len(records)}，隐藏剔除={len(skipped_hidden)}，"
        f"可见三角面合计={sum(r['faces'] for r in records):,}"
    )

    # 4. 在切换场景前完成所有真实场景射线高程/机位/地标计算
    lm_data = compute_landmarks_and_bounds(records, target_scene, dg_sc, survey)
    if len(lm_data["landmarks"]) != 53 or any(
            r["name"].startswith("西区学堂 · ") for r in records):
        raise RuntimeError("O11 地标数量变化或西区学堂仍有可见对象")
    log(f"地标计算完成: {len(lm_data['landmarks'])} 个，巡游机位 {len(lm_data['tour_keyframes'])} 个")

    # 5. 创建干净临时导出场景
    tmp_scene = bpy.data.scenes.new("TMP_M1_Export_Scene")
    bpy.context.window.scene = tmp_scene

    # 记录需烘焙对象到 (src_obj, col_name) 的映射（用于 source_collection 溯源属性）
    zone_groups = {ZONE_01_STEM: [], ZONE_02_STEM: [], ZONE_03_STEM: []}
    for r in records:
        stem, ratio = render_zone_and_ratio(r)
        zone_groups[stem].append((r, ratio))

    export_results = {}

    # ---- 渲染包 01 与 02：烘焙（应用 BEVEL 等修改器） + DECIMATE + 导出 ----
    for stem in (ZONE_01_STEM, ZONE_02_STEM):
        items = zone_groups[stem]
        tmp_objs = []
        ratios = []
        for r, ratio in items:
            ev = r["obj"].evaluated_get(dg_sc)
            me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg_sc)
            me.transform(r["mw"])
            if r["mw"].determinant() < 0:
                me.flip_normals()
            ob = bpy.data.objects.new(r["name"], me)
            ob.matrix_world = Matrix.Identity(4)
            ob["source_collection"] = r["col"]
            ob["source_object"] = r["name"]
            tmp_scene.collection.objects.link(ob)
            tmp_objs.append(ob)
            ratios.append(ratio)

        apply_decimate_batch(tmp_objs, ratios, tmp_scene)

        # 检查面数合理性并导出（含体积自适应保护）
        spec = ZONE_SPECS[stem]
        info = export_glb_objects(spec["path"], tmp_objs, tmp_scene, materials_mode="EXPORT", collider=False)
        attempt = 0
        while info["bytes"] > spec["max_bytes"] and attempt < 3:
            attempt += 1
            log(f"{stem} 体积超限，执行追加减面（第 {attempt} 轮）后重导...")
            apply_decimate_batch(tmp_objs, [1.0 if r["obj"].get(PATCH_TAG) else 0.8
                                           for r, _ in items], tmp_scene)
            info = export_glb_objects(spec["path"], tmp_objs, tmp_scene, materials_mode="EXPORT", collider=False)
        export_results[stem] = info
        delete_temp_objects(tmp_objs)
        bpy.context.view_layer.update()

    # ---- 渲染包 03：10 园林 + 15 校园林带及其他软植物，压降至 <= 40 万面 ----
    z3_items = zone_groups[ZONE_03_STEM]
    z3_10_15_tris_before = sum(r["faces"] for r, _ in z3_items if r["key"] in ("garden", "forest"))
    z3_objs = []
    z3_ratios = []
    for r, ratio in z3_items:
        ev = r["obj"].evaluated_get(dg_sc)
        me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg_sc)
        me.transform(r["mw"])
        if r["mw"].determinant() < 0:
            me.flip_normals()
        ob = bpy.data.objects.new(r["name"], me)
        ob.matrix_world = Matrix.Identity(4)
        ob["col_key"] = r["key"]
        ob["source_collection"] = r["col"]
        tmp_scene.collection.objects.link(ob)
        z3_objs.append(ob)
        z3_ratios.append(ratio)

    apply_decimate_batch(z3_objs, z3_ratios, tmp_scene)
    z3_10_15_tris_after = sum(tri_count_mesh(ob.data) for ob, (r, _) in zip(z3_objs, z3_items) if r["key"] in ("garden", "forest"))
    z3_total_tris = sum(tri_count_mesh(ob.data) for ob in z3_objs)
    log(
        f"zone_03 减面后合并前：10+15 面数 {z3_10_15_tris_before:,} -> {z3_10_15_tris_after:,}，"
        f"zone_03 总面数={z3_total_tris:,}"
    )

    # 自适应确保总面数 <= 385,000（留出 1.5 万硬红线余量）
    target_cap = 385_000
    for _pass in range(4):
        cur_total = sum(tri_count_mesh(ob.data) for ob in z3_objs)
        if cur_total <= target_cap:
            break
        ratio_fix = min(0.95, (target_cap - 5000) / max(cur_total, 1))
        log(f"zone_03 追加减面第 {_pass + 1} 轮：当前 {cur_total:,}，ratio={ratio_fix:.4f}")
        apply_decimate_batch(z3_objs, [ratio_fix] * len(z3_objs), tmp_scene)

    z3_after_cap_tris = sum(tri_count_mesh(ob.data) for ob in z3_objs)
    z3_10_15_final_pre_merge = sum(tri_count_mesh(ob.data) for ob, (r, _) in zip(z3_objs, z3_items) if r["key"] in ("garden", "forest"))
    log(f"zone_03 自适应后面数: 总={z3_after_cap_tris:,}, 10+15={z3_10_15_final_pre_merge:,}")

    z3_merged_objs = merge_foliage_tiles(z3_objs, tmp_scene)
    # 清理合并后未被使用的孤儿网格
    for me in list(bpy.data.meshes):
        if me.users == 0 and me.name not in ("Cube",):
            try:
                bpy.data.meshes.remove(me)
            except Exception:
                pass

    spec3 = ZONE_SPECS[ZONE_03_STEM]
    info3 = export_glb_objects(spec3["path"], z3_merged_objs, tmp_scene, materials_mode="EXPORT", collider=False)
    attempt = 0
    while (info3["bytes"] > spec3["max_bytes"] or info3["faces"] > 400_000) and attempt < 3:
        attempt += 1
        log(f"zone_03 导出后超限，追加减面重导（第 {attempt} 轮）...")
        apply_decimate_batch(z3_merged_objs, [0.85] * len(z3_merged_objs), tmp_scene)
        info3 = export_glb_objects(spec3["path"], z3_merged_objs, tmp_scene, materials_mode="EXPORT", collider=False)
    info3["foliage_10_15_faces_before"] = z3_10_15_tris_before
    info3["foliage_10_15_faces_after"] = z3_10_15_final_pre_merge
    export_results[ZONE_03_STEM] = info3
    delete_temp_objects(z3_merged_objs)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            try:
                bpy.data.meshes.remove(me)
            except Exception:
                pass
    bpy.context.view_layer.update()

    # ---- 碰撞包：去掉 BEVEL 保台阶锐利棱线，精选真结构，温和减面 <= 18 万 ----
    bpy.context.window.scene = target_scene
    bev_states = []
    for o in target_scene.objects:
        for m in o.modifiers:
            if m.type == "BEVEL":
                bev_states.append((m, m.show_viewport))
                m.show_viewport = False
    bpy.context.view_layer.update()
    dg_col = bpy.context.evaluated_depsgraph_get()

    bpy.context.window.scene = tmp_scene
    col_objs = []
    patch_colliders = set()
    skipped_by_name = []
    for r in records:
        k = r["key"]
        n = r["name"]
        if k not in COLLIDER_ALLOWED_KEYS or r["obj"].get("o6_detail"):
            continue
        rule = COLLIDER_OBJECT_RULES.get(k, lambda _n: False)
        if not rule(n) or COLLIDER_FORBIDDEN_RE.search(n):
            skipped_by_name.append(n)
            continue
        ev = r["obj"].evaluated_get(dg_col)
        me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=False, depsgraph=dg_col)
        me.transform(r["mw"])
        if r["mw"].determinant() < 0:
            me.flip_normals()
        strip_collider_plant_faces_and_materials(me)
        me.name = n
        ob = bpy.data.objects.new(n, me)
        ob.matrix_world = Matrix.Identity(4)
        ob["source_collection"] = r["col"]
        ob["source_object"] = r["name"]
        ob["collider_kind"] = "real_structure"
        tmp_scene.collection.objects.link(ob)
        col_objs.append(ob)
        if r["obj"].get(PATCH_TAG):
            patch_colliders.add(ob)

    # 恢复 BEVEL 设置（内存整洁；绝不写盘）
    for m, st in bev_states:
        m.show_viewport = st

    col_tris_before = sum(tri_count_mesh(ob.data) for ob in col_objs)
    col_ratios = []
    for ob in col_objs:
        if ob in patch_colliders:
            col_ratios.append(1.0)
            continue
        tc = tri_count_mesh(ob.data)
        # 温和精简目标：全场景压向 ~164,000 面；单个小构件不低于 0.35 保形
        ratio_target = min(1.0, (165_000.0 / max(col_tris_before, 1)) * 1.06)
        # 石阶、铺装与地面类构件高保形，大体量建筑立面适度减面
        if any(w in ob.name for w in ("石阶", "台阶", "甬道", "塑胶", "基面", "台地", "游径", "木栈道", "山门", "红砖方墩")):
            r_ob = min(1.0, ratio_target * 1.15)
        else:
            r_ob = max(0.4, min(1.0, ratio_target * 0.95))
        col_ratios.append(r_ob)

    apply_decimate_batch(col_objs, col_ratios, tmp_scene)
    for _pass in range(4):
        cur_col_tris = sum(tri_count_mesh(ob.data) for ob in col_objs)
        if cur_col_tris <= 173_000:
            break
        rf = min(0.95, 168_000.0 / max(cur_col_tris, 1))
        apply_decimate_batch(col_objs, [1.0 if ob in patch_colliders else rf for ob in col_objs], tmp_scene)

    col_tris_after = sum(tri_count_mesh(ob.data) for ob in col_objs)
    log(f"碰撞体面数：减面精简前={col_tris_before:,} -> 精简后={col_tris_after:,}（对象数={len(col_objs)}）")

    spec_c = ZONE_SPECS["campus_collider"]
    info_c = export_glb_objects(spec_c["path"], col_objs, tmp_scene, materials_mode="NONE", collider=True)
    attempt = 0
    while (info_c["faces"] > 180_000 or info_c["bytes"] > spec_c["max_bytes"]) and attempt < 3:
        attempt += 1
        rf = min(0.9, 168_000.0 / max(info_c["faces"], 1))
        apply_decimate_batch(col_objs, [1.0 if ob in patch_colliders else rf for ob in col_objs], tmp_scene)
        info_c = export_glb_objects(spec_c["path"], col_objs, tmp_scene, materials_mode="NONE", collider=True)
    info_c["faces_before_decimate"] = col_tris_before
    info_c["objects_exported_count"] = len(col_objs)
    export_results["campus_collider"] = info_c

    delete_temp_objects(col_objs)
    if tmp_scene.name in bpy.data.scenes:
        bpy.data.scenes.remove(tmp_scene)
    bpy.context.window.scene = target_scene
    bpy.context.view_layer.update()

    # 直接检查压缩产物，防止分区、名称过滤或碰撞白名单漏掉新楼。
    required = set(survey.info["geometry"]["o11_structures"])
    required.update(("O6 · 兰溪湖","O6 · 状元桥","O6 · 跨湾人行石桥","O6 · 高一学堂",
                     "O6 · 初中学堂","O6 · 高二学堂（新综合楼）","O6 · 小球馆"))
    for stem, result in export_results.items():
        gltf = result["gj"]
        if gltf.get("images"):
            raise RuntimeError(f"{stem} 含图片资源，须保持纯材质导出")
        sources = {n.get("extras",{}).get("source_object","") for n in gltf["nodes"] if "mesh" in n}
        if any(name.startswith(("西区学堂 · ","十字桥 · ","映波 · 湖区 · ","石岸 · 湖区 · ")) for name in sources):
            raise RuntimeError(f"{stem} 仍有旧学堂、旧桥或旧湖残留")
        if stem in (ZONE_02_STEM, "campus_collider"):
            if required - sources:
                raise RuntimeError(f"{stem} 缺少 O11 结构 {required - sources}")
            log(f"{stem} 已核对 O11 结构 {len(required)} 个")

    render_minimap_bg(target_scene, lm_data["world_bounds"], ASSETS_DIR / "minimap_bg.png")

    render_o6_previews(target_scene, lm_data["world_bounds"])

    # ---- 汇总 export_stats 并写 landmarks.json ----
    export_stats = {}
    for key, spec in ZONE_SPECS.items():
        info = export_results[key]
        export_stats[Path(spec["rel_path"]).name] = {
            "path": spec["rel_path"],
            "bytes": info["bytes"],
            "size_mb": round(info["bytes"] / (1024 * 1024), 3),
            "size_mb_decimal": round(info["bytes"] / 1e6, 3),
            "faces": info["faces"],
            "objects": info["objects"],
            "materials_count": info["materials_count"],
            "draco_enabled": "KHR_draco_mesh_compression" in info["extensions_used"],
            "max_bytes_limit": spec["max_bytes"],
            "max_faces_limit": spec["max_faces"],
        }

    # 附带面数硬指标补充说明（植物 10+15 减面专项）
    landmarks_json = {
        "schema_version": "1.0.0",
        "coordinate_system": {
            "space": "Three.js / glTF right-handed Y-Up",
            "formula": "three_pos = (x, z, -y) for Blender (x, y, z)",
            "x_axis": "+X East（东）",
            "y_axis": "+Y Up（高程向上，对应 Blender +Z）",
            "z_axis": "-Z North（北，对应 Blender +Y，指向牌坊北侧中轴与逸仙堂）",
            "origin_note": "Blender (0,0,0) 为内山门主牌坊中心地面，转换后在 Three.js 原点 (0,0,0)。",
        },
        "source_scene": target_scene.name,
        "map18_registration": survey.info,
        "source_blend": "upstream_ref/中山纪念中学_漫游版.blend",
        "source_blend_sha256": blend_sha_before,
        "world_bounds": lm_data["world_bounds"],
        "spawn_point": lm_data["spawn_point"],
        "landmarks": lm_data["landmarks"],
        "tour_keyframes": lm_data["tour_keyframes"],
        "export_stats": export_stats,
        "foliage_reduction": {
            "collections": ["10  园林 · 南洋杉与凤凰木", "15  校园林带"],
            "faces_before": export_results[ZONE_03_STEM]["foliage_10_15_faces_before"],
            "faces_after": export_results[ZONE_03_STEM]["foliage_10_15_faces_after"],
            "zone_03_total_faces": export_results[ZONE_03_STEM]["faces"],
            "note": "faces 为三角形数口径；faces_before 为 10 园林 + 15 校园林带原始多边形约 616.7 万三角化后的面数。",
        },
    }

    with open(LANDMARKS_PATH, "w", encoding="utf-8") as f:
        json.dump(landmarks_json, f, ensure_ascii=False, indent=2)
    log(f"已写出 landmarks.json: {LANDMARKS_PATH}")

    # ---- 硬指标自检 + 原文件只读校验 ----
    blend_sha_after = sha256_file(BLEND_PATH)
    log(f"源 blend SHA-256 (导出后): {blend_sha_after}")
    assert blend_sha_after == blend_sha_before, "原始 .blend 文件发生变化（SHA-256 不一致）！"
    assert blend_sha_before == EXPECTED_BLEND_SHA256, "原始 .blend 与任务初始哈希不符！"

    errors = []
    for key, spec in ZONE_SPECS.items():
        info = export_results[key]
        if not spec["path"].exists() or info["bytes"] == 0:
            errors.append(f"{key} 文件缺失或为空")
        if info["bytes"] > spec["max_bytes"]:
            errors.append(f"{key} 体积 {info['bytes']} 超过上限 {spec['max_bytes']}")
        if spec["max_faces"] is not None and info["faces"] > spec["max_faces"]:
            errors.append(f"{key} 面数 {info['faces']} 超过上限 {spec['max_faces']}")
        if "KHR_draco_mesh_compression" not in info["extensions_used"]:
            errors.append(f"{key} 未启用 Draco 压缩")

    f_foliage = export_results[ZONE_03_STEM]["foliage_10_15_faces_after"]
    if f_foliage > 400_000:
        errors.append(f"10+15 园林面数 {f_foliage} 超过 40 万")
    if len(lm_data["landmarks"]) < 53:
        errors.append("地标数量少于 53 个")
    if not (6 <= len(lm_data["tour_keyframes"]) <= 8):
        errors.append("巡游机位数量不在 6~8 范围内")
    if errors:
        raise RuntimeError("导出硬指标自检未通过:\n  " + "\n  ".join(errors))

    elapsed = time.time() - t_start
    log(f"全部导出与自检通过！用时 {elapsed:.1f}s。")
    for fname, st in export_stats.items():
        log(f"  - {fname}: {st['size_mb']:.2f} MiB ({st['bytes']:,} B), 面数={st['faces']:,}, 对象数={st['objects']}")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        sys.stdout.flush()
        sys.stderr.flush()
        sys.exit(1)

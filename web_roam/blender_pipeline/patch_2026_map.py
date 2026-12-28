# -*- coding: utf-8 -*-
"""2026 定向越野测绘图的运行期补景与正射小地图。"""

import cmath
import csv
import math
import re
import os
from itertools import pairwise
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


PATCH_TAG = "campus_map_2026"
FOUNDATION = 1.25
CONTOUR_INTERVAL = 2.5
PATH_WIDTH = 2.8


def _find(items, prefix):
    return next(item for item in items if item.name.startswith(prefix))


def _bounds(objects, depsgraph):
    points = []
    for obj in objects:
        evaluated = obj.evaluated_get(depsgraph)
        points.extend(evaluated.matrix_world @ Vector(c) for c in evaluated.bound_box)
    return tuple(Vector(tuple(op(p[i] for p in points) for i in range(3))) for op in (min, max))


def _surface(objects, depsgraph):
    vertices, faces = [], []
    for obj in objects:
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.data
        mesh.calc_loop_triangles()
        offset = len(vertices)
        vertices.extend(evaluated.matrix_world @ v.co for v in mesh.vertices)
        faces.extend(tuple(offset + i for i in face.vertices) for face in mesh.loop_triangles)
    return BVHTree.FromPolygons(vertices, faces, all_triangles=True)


def _height(surface, point, fallback=None):
    hit, _, _, _ = surface.ray_cast(Vector((*point, 100)), Vector((0, 0, -1)), 120)
    if hit is None:
        return fallback
    return hit.z


def _material(label, rgb, version="O5"):
    name = f"{version} · {label}"
    material = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    material.use_nodes = True
    material.diffuse_color = (*rgb, 1)
    bsdf = next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = material.diffuse_color
    bsdf.inputs["Roughness"].default_value = 0.86
    return material


def _closed_mesh(collection, name, materials, vertices, faces, bottom, bands=None):
    """将带边界的顶面封底，并统一面的朝向。"""
    count = len(vertices)
    boundary = {}
    for face in faces:
        for a, b in pairwise((*face, face[0])):
            edge = (min(a, b), max(a, b))
            if edge in boundary:
                boundary.pop(edge)
            else:
                boundary[edge] = (a, b)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(
        vertices + [(p[0], p[1], z) for p, z in zip(vertices, bottom)],
        [],
        faces + [tuple(i + count for i in reversed(face)) for face in faces]
        + [(b, a, a + count, b + count) for a, b in boundary.values()],
    )
    for material in materials:
        mesh.materials.append(material)
    for face, band in zip(mesh.polygons, bands or []):
        face.material_index = band
    bm = bmesh.new()
    bm.from_mesh(mesh)
    if any(not edge.is_manifold for edge in bm.edges):
        bm.free()
        bpy.data.meshes.remove(mesh)
        raise RuntimeError(f"{name} 网格未闭合")
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj[PATCH_TAG] = True
    collection.objects.link(obj)
    return obj


def _slab(collection, name, material, points, top, bottom):
    return _closed_mesh(collection, name, [material], [(*p, top) for p in points],
                        [tuple(range(len(points)))], [bottom] * len(points))


def _rect(x, y, width, depth):
    a, b = width / 2, depth / 2
    return [(x - a, y - b), (x + a, y - b), (x + a, y + b), (x - a, y + b)]


def _smoothstep(a, b, value):
    t = min(1.0, max(0.0, (value - a) / (b - a)))
    return t * t * (3 - 2 * t)


def _round_path(points):
    for _ in range(2):
        points = [points[0]] + [
            a.lerp(b, fraction) for a, b in pairwise(points) for fraction in (0.25, 0.75)
        ] + [points[-1]]
    sampled = [points[0]]
    for a, b in pairwise(points):
        count = math.ceil((b - a).length / 1.4)
        sampled.extend(a.lerp(b, i / count) for i in range(1, count + 1))
    return sampled


def _path_sections(path):
    sections = []
    for i, p in enumerate(path):
        tangent = (path[min(i + 1, len(path) - 1)] - path[max(0, i - 1)]).normalized()
        side = Vector((-tangent.y, tangent.x)) * (PATH_WIDTH / 2)
        sections.append((p + side, p, p - side))
    return sections


def _trail(collection, sections, support, deck_z, stone):
    heights = [[support(p) for p in section] for section in sections]
    stations = [0.0]
    for a, b in pairwise(sections):
        stations.append(stations[-1] + (b[1] - a[1]).length)
    # 平台前先留出平缓落脚区，让胶囊体在碰到平台边线前已达到平台高程。
    landing_z = deck_z + 0.018
    minimum = [max(max(row) + 0.07, landing_z - 0.35 * max(0, stations[-1] - s - 2.0))
               for row, s in zip(heights, stations)]
    # 沿全线限坡，横向找平；高于原山体的部分由实心石基接地。
    top = [max(z - 0.46 * abs(s - t) for z, t in zip(minimum, stations)) for s in stations]
    if abs(top[-1] - landing_z) > 0.001 or top[0] - max(heights[0]) > 0.22:
        raise RuntimeError("盘山步径接头高差超过坡道设计范围")
    vertices = [(*p, z) for section, z in zip(sections, top) for p in section]
    faces = [(i, i + 1, i + 4, i + 3) for i in range(len(vertices) - 3) if i % 3 != 2]
    _closed_mesh(collection, "寿屏山 · 2026 花岗岩盘山游径", [stone], vertices, faces,
                 [min(row) - FOUNDATION for row in heights for _ in row])
    return stations[-1]


def _railings(collection, bounds, entry_x, deck_z, ground_z, material):
    x0, y0, x1, y1 = bounds
    inset = 0.18
    x0, y0, x1, y1 = x0 + inset, y0 + inset, x1 - inset, y1 - inset
    # 北边预留盘山步径入口；其余三边设置石栏。
    points = [(entry_x - 1.65, y1), (x0, y1), (x0, y0),
              (x1, y0), (x1, y1), (entry_x + 1.65, y1)]
    vertices, faces, bottom = [], [], []

    def add(points, top, base):
        start = len(vertices)
        vertices.extend((*p, top) for p in points)
        faces.append(tuple(range(start, start + len(points))))
        bottom.extend([base] * len(points))

    for a, b in pairwise(points):
        is_horizontal = a[1] == b[1]
        length = math.dist(a, b)
        add(_rect((a[0] + b[0]) / 2, (a[1] + b[1]) / 2,
                  length if is_horizontal else 0.16, 0.16 if is_horizontal else length),
            deck_z + 1.04, deck_z + 0.87)
        count = math.ceil(length / 2.0)
        for i in range(count):
            p = Vector(a).lerp(Vector(b), i / count)
            add(_rect(*p, 0.24, 0.24), deck_z + 1.06, ground_z - FOUNDATION)
    add(_rect(*points[-1], 0.24, 0.24), deck_z + 1.06, ground_z - FOUNDATION)
    _closed_mesh(collection, "寿屏山 · 2026 观景平台石栏", [material], vertices, faces, bottom)


def _terraces(collection, hill, center, radii, pavilion_bounds, old_trails, path, deck_bounds, base_z):
    materials = [_material("山坡 · 草绿", (0.19, 0.31, 0.10)),
                 _material("山坡 · 等高阶地", (0.23, 0.36, 0.12))]
    corners = 64
    peak = _height(hill, center)
    levels = [0.12]
    for level in range(1, int(peak / CONTOUR_INTERVAL) + 1):
        z = level * CONTOUR_INTERVAL
        levels.extend(v for v in (z, z + 0.48, z + 1.22) if v < peak - 0.06)
    vertices = []
    pavilion_min, pavilion_max = pavilion_bounds
    deck_x0, deck_y0, deck_x1, deck_y1 = deck_bounds
    for level in levels:
        for i in range(corners):
            angle = 2 * math.pi * i / corners
            ray = Vector((math.cos(angle) * radii.x, math.sin(angle) * radii.y))
            lo, hi = 0.0, 1.02
            for _ in range(12):
                mid = (lo + hi) / 2
                if _height(hill, center + ray * mid, base_z) >= level:
                    lo = mid
                else:
                    hi = mid
            point = center + ray * lo
            z = _height(hill, point, base_z)
            x, y = point
            pavilion_gap = math.hypot(max(pavilion_min.x - x, x - pavilion_max.x, 0),
                                       max(pavilion_min.y - y, y - pavilion_max.y, 0))
            deck_gap = math.hypot(max(deck_x0 - x, x - deck_x1, 0),
                                  max(deck_y0 - y, y - deck_y1, 0))
            path_gap = min((p - point).length for p in path)
            lift = 0.82 * _smoothstep(0.0, 0.48, level % CONTOUR_INTERVAL)
            lift *= 1.0 - _smoothstep(0.48, CONTOUR_INTERVAL, level % CONTOUR_INTERVAL)
            lift *= _smoothstep(0.0, 2.5, level) * _smoothstep(5.0, 8.0, pavilion_gap)
            lift *= _smoothstep(1.0, 4.0, deck_gap) * _smoothstep(2.5, 6.0, path_gap)
            if _height(old_trails, point, base_z) >= z - 0.22:
                lift = 0.0
            vertices.append((x, y, z + lift - 0.045))

    faces, bands = [], []
    for ring, level in enumerate(levels[:-1]):
        for i in range(corners):
            a = ring * corners + i
            b = ring * corners + (i + 1) % corners
            # 三角化山坡，避免不同渲染器对非共面四边形选择不同的对角线。
            faces.extend(((a, b, b + corners), (a, b + corners, a + corners)))
            bands.extend([int(0.1 < level % CONTOUR_INTERVAL < 1.0)] * 2)
    vertices.append((*center, peak - 0.045))
    tip = len(vertices) - 1
    innermost = tip - corners
    for i in range(corners):
        faces.append((innermost + i, innermost + (i + 1) % corners, tip))
    _closed_mesh(collection, "寿屏山 · 2026 2.5m 等高阶地", materials, vertices, faces,
                 [base_z - FOUNDATION] * len(vertices), bands)


def _patch_hill(hall, mountain, ground, road, depsgraph):
    hall_min, hall_max = _bounds([o for o in hall.objects if o.type == "MESH"], depsgraph)
    hill = _find(mountain.objects, "寿屏山 · 示意起伏")
    pavilion = _find(mountain.objects, "山顶 · 亭")
    hill_min, hill_max = _bounds([hill], depsgraph)
    pavilion_min, pavilion_max = _bounds([pavilion], depsgraph)
    peak = pavilion.evaluated_get(depsgraph).matrix_world.translation.xy
    center = (hill_min.xy + hill_max.xy) / 2
    radii = (hill_max.xy - hill_min.xy) / 2
    if hill_min.y <= hall_max.y or not hall_min.x - radii.x < peak.x < hall_max.x + radii.x:
        raise RuntimeError("寿屏山不在逸仙堂北侧，需复核测绘图锚点")
    trails = [o for o in mountain.objects if o.name.startswith(("园路 · 林间游径", "登山路 · 石阶"))]
    link = max(trails, key=lambda o: _bounds([o], depsgraph)[1].y)
    link_min, link_max = _bounds([link], depsgraph)
    base = _surface([ground], depsgraph)
    hill_surface = _surface([hill], depsgraph)
    walking_surface = _surface([ground, hill, road, *trails], depsgraph)
    old_trails = _surface(trails, depsgraph)

    def support(point):
        z = _height(walking_surface, point)
        if z is None:
            raise RuntimeError(f"寿屏山补景落在原场景的地面范围外：{tuple(point)}")
        return z

    # 转折参照测绘图的北坡游径走向，平移基准取原山顶亭，山脚接原北侧园路。
    deck_center = Vector((pavilion_max.x + 7.8, peak.y + 2.5))
    deck = _rect(*deck_center, 9.0, 7.5)
    x0, y0 = deck[0]
    x1, y1 = deck[2]
    entry_x = deck_center.x - 2.3
    link_start = Vector((link_min.x + 0.65 * (link_max.x - link_min.x), link_max.y - 2.8))
    if _height(_surface([link], depsgraph), link_start) is None:
        raise RuntimeError("盘山步径入口未接上北侧原园路")
    bends = [(34, 57), (26, 52), (14, 47), (6, 42), (7, 37), (17, 35),
             (20, 31), (19, 25), (16, 21), (10, 16), (10, 11)]
    path = _round_path([link_start] + [peak + Vector(p) for p in bends]
                       + [Vector((entry_x, y1 + 2.0)), Vector((entry_x, y1 - 0.4))])
    sections = _path_sections(path)
    base_z = _height(base, center)
    deck_samples = [support(Vector((x0 + (x1 - x0) * i / 6, y0 + (y1 - y0) * j / 6)))
                    for i in range(7) for j in range(7)]
    deck_z = max(deck_samples) + 0.12
    stone = _material("花岗岩 · 浅灰", (0.48, 0.44, 0.38))
    _terraces(mountain, hill_surface, center, radii, (pavilion_min, pavilion_max),
              old_trails, path, (x0, y0, x1, y1), base_z)
    length = _trail(mountain, sections, support, deck_z, stone)
    ground_z = min(deck_samples)
    _slab(mountain, "寿屏山 · 2026 山顶观景平台", stone, deck, deck_z, ground_z - FOUNDATION)
    _railings(mountain, (x0, y0, x1, y1), entry_x, deck_z, ground_z,
              _material("花岗岩 · 石栏", (0.48, 0.47, 0.42)))
    print(f"[O5] 逸仙堂北缘 Y={hall_max.y:.2f}，山顶亭 XY={tuple(peak)}，步径 {length:.1f} m，平台 Z={deck_z:.2f}")


def _patch_plaza(north, shore, ground, road, depsgraph):
    shore_min, shore_max = _bounds([shore], depsgraph)
    x, y = shore_min.x - 22.0, shore_max.y + 10.3
    width, depth = 34.0, 16.0
    points = _rect(x, y, width, depth)
    x0, y0 = points[0]
    x1, y1 = points[2]
    for obj in north.objects:
        if obj.type != "MESH" or obj.hide_render:
            continue
        minimum, maximum = _bounds([obj], depsgraph)
        if minimum.x < x1 + 1 and maximum.x > x0 - 1 and minimum.y < y1 + 1 and maximum.y > y0 - 1:
            raise RuntimeError(f"心境湖广场与北区建筑间距不足：{obj.name}")
    terrain = _surface([ground], depsgraph)
    obstacles = _surface([road, shore], depsgraph)
    heights = []
    for i in range(18):
        for j in range(9):
            p = (x0 + width * i / 17, y0 + depth * j / 8)
            z = _height(terrain, p)
            if z is None or _height(obstacles, p) is not None:
                raise RuntimeError(f"心境湖广场需避开道路和岸线：{p}")
            heights.append(z)
    top, bottom = max(heights) + 0.11, min(heights) - FOUNDATION
    _slab(north, "心境湖 · 2026 集散运动广场", _material("广场 · 暖黄铺装", (0.67, 0.43, 0.16)),
          points, top, bottom)
    curb = _material("广场 · 浅色路缘", (0.54, 0.48, 0.34))
    vertices, faces = [], []
    curb_rects = [_rect(x, edge, width, 0.36) for edge in (y0 + 0.18, y1 - 0.18)]
    for edge in (x0 + 0.18, x1 - 0.18):
        for offset in (-1, 1):
            curb_rects.append(_rect(edge, y + offset * 4.9, 0.36, 5.8))
    for rect in curb_rects:
        faces.append(tuple(range(len(vertices), len(vertices) + 4)))
        vertices.extend((*p, top + 0.13) for p in rect)
    _closed_mesh(north, "心境湖 · 2026 广场路缘", [curb], vertices, faces, [bottom] * len(vertices))
    print(f"[O5] 心境湖岸线 NW=({shore_min.x:.2f}, {shore_max.y:.2f})，广场中心=({x:.2f}, {y:.2f})，{width:g}×{depth:g} m")


def apply_2026_patches(scene):
    """源场景仅在内存中叠加。重复调用时按标记清理并重建本次补景。"""
    for obj in list(scene.objects):
        if obj.get(PATCH_TAG):
            mesh = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            if mesh.users == 0:
                bpy.data.meshes.remove(mesh)
    collections = scene.collection.children_recursive
    hall = _find(collections, "06  逸仙堂")
    mountain = _find(collections, "17  山径")
    north = _find(collections, "13  北区")
    terrain = _find(collections, "11  校道")
    ground = _find(terrain.objects, "校园轮廓")
    road = _find(terrain.objects, "校道 · 车道与浅色路肩")
    shore = _find(scene.objects, "石岸 · 北区 · 心镜湖")
    with bpy.context.temp_override(scene=scene, view_layer=scene.view_layers[0]):
        depsgraph = bpy.context.evaluated_depsgraph_get()
        _patch_hill(hall, mountain, ground, road, depsgraph)
        _patch_plaza(north, shore, ground, road, depsgraph)
        depsgraph.update()
        return _campus(scene, depsgraph, ground, north, _find(collections, "12  湖畔"))


def render_minimap_bg(scene, world_bounds, out_path, *, view=None):
    """Three (x, y, z) → Blender (x, -z, y)。图像的上边朝 Blender +Y。"""
    x0, z_floor, min_three_z = world_bounds["min"]
    x1, z_ceiling, max_three_z = world_bounds["max"]
    y0, y1 = -max_three_z, -min_three_z
    size_x, size_y = x1 - x0, y1 - y0
    if min(size_x, size_y) <= 0:
        raise ValueError("小地图 world_bounds 的水平尺寸必须大于零")
    width = 2048
    height = max(1, round(width * size_y / size_x))
    if view:
        width, height = (2048,2048) if view[1] == (0,0,1) else (2400,1500)
    path = Path(out_path)
    pending = path.with_name(f".{path.stem}.render.png")
    path.parent.mkdir(parents=True, exist_ok=True)
    # 独立的场景配置隔离原相机、时间轴标记、合成器和渲染设置。
    preview = scene.copy()
    camera = bpy.data.cameras.new("O5 · 小地图正射")
    camera_object = bpy.data.objects.new(camera.name, camera)
    try:
        preview.timeline_markers.clear()
        preview.collection.objects.link(camera_object)
        preview.camera = camera_object
        camera.type = "ORTHO"
        camera.ortho_scale = max(size_x, size_y)
        location = ((x0 + x1) / 2, (y0 + y1) / 2, z_ceiling + 100)
        camera_object.matrix_world = Matrix.Translation(location)
        camera.clip_end = location[2] - z_floor + 100

        if view:
            focus, direction, span = view
            camera.ortho_scale = span
            direction = Vector(direction).normalized()
            camera_object.matrix_world = Matrix.Translation(Vector(focus)+direction*550) @ (
                -direction).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
            if direction.z == 1:
                # 俯视时跟踪轴退化，绕 Z 旋转半圈。
                camera_object.matrix_world = Matrix.Translation(Vector(focus)+direction*550) @ Matrix.Rotation(math.pi,4,'Z')
            camera.clip_end = 1500
        render = preview.render
        render.engine = "BLENDER_WORKBENCH"
        render.resolution_x, render.resolution_y = width, height
        # 校正整数像素舍入，使有效画幅宽高比严格等于世界边界宽高比。
        correction = 1 if view else size_x * height / (size_y * width)
        render.pixel_aspect_x = max(1.0, correction)
        render.pixel_aspect_y = max(1.0, 1.0 / correction)
        render.resolution_percentage = 100
        render.use_border = False
        render.use_multiview = False
        render.use_compositing = False
        render.use_sequencer = False
        render.film_transparent = False
        render.dither_intensity = 0
        render.image_settings.file_format = "PNG"
        render.image_settings.color_mode = "RGB"
        render.image_settings.color_depth = "8"
        render.image_settings.compression = 85
        render.filepath = str(pending.resolve())
        shading = preview.display.shading
        shading.light = "FLAT"
        shading.color_type = "MATERIAL"
        shading.show_shadows = False
        shading.show_specular_highlight = False
        shading.show_cavity = False
        shading.show_object_outline = False
        if view:
            shading.light = "STUDIO"
            shading.show_shadows = True
            shading.show_cavity = True
            shading.cavity_type = "BOTH"
            shading.cavity_ridge_factor = 1.25
            shading.cavity_valley_factor = 1.4
            shading.curvature_ridge_factor = 1.1
            shading.curvature_valley_factor = 1.25
            preview.display.render_aa = '16'
        preview.view_settings.view_transform = "Standard"
        preview.view_settings.look = "None"
        preview.view_settings.exposure = .8 if view else 0
        preview.view_settings.gamma = 1
        bpy.ops.render.render(scene=preview.name, write_still=True)
        os.replace(pending, path)
        print(f"[O6] {width}×{height} {path}")
    finally:
        pending.unlink(missing_ok=True)
        bpy.data.scenes.remove(preview)
        bpy.data.objects.remove(camera_object, do_unlink=True)
        bpy.data.cameras.remove(camera)

# 第18版坐标以东、北米为单位。只读取数值几何，不加载资料包内的图片。
DOCS = Path(__file__).resolve().parents[1] / "data/raw_photos/jizhong_docs_full/纪中建模资料"


class Survey:
    def __init__(self, scene, dg):
        folder = DOCS / "18_球场修订与湖区体块"

        def table(path):
            with path.open(encoding="utf-8-sig", newline="") as f:
                return list(csv.DictReader(f))

        rows = table(folder / "地标对照.csv")
        self.rows = {int(r["编号"]): r for r in rows}
        self.en = {i: complex(float(r["向东米"]), float(r["向北米"])) for i, r in self.rows.items()}
        checks = table(DOCS / "19_翠亨漫游对照/中轴配准检查.csv")
        refs = {r["地标"]: complex(float(r["原图东米"]), float(r["原图北米"])) for r in checks}
        if len(rows) != 65 or set(self.rows) != set(range(1, 66)) or any(
                self.en[i] != refs[k] for i, k in [(1, "校门牌坊"), (2, "逸仙堂"), (42, "中山广场")]):
            raise ValueError("地标表与中轴复核表不一致")
        a, b = _bounds([scene.objects["逸仙堂 · 五开间红砖楼"]], dg)
        hall = complex(*((a + b) / 2).xy)
        self.factor = hall / (self.en[2] - self.en[1])
        self.xy = {i: self.map18_to_blender(p.real, p.imag) for i, p in self.en.items()}
        residuals = [abs(complex(*self.xy[i]) - p) for i, p in [(1, 0j), (2, hall)]]
        if max(residuals) >= 0.1:
            raise ValueError(f"中轴残差超限 {residuals}")
        self.info = dict(scale=abs(self.factor), rotation_deg=math.degrees(cmath.phase(self.factor)),
                         residuals_m=residuals, anchors=[1, 2], point_count=len(rows),
                         source="纪中建模资料 第18版，19版中轴复核。© OpenStreetMap contributors, ODbL https://www.openstreetmap.org/copyright",
                         note="测绘点包含推定位置。为保留漫游原有建筑及岸线，逐地块配准，标高与楼高为建模估计。")
        print("[O6]", self.info)

        # 采用 OBJ 底面边的长宽比例，舍弃占位标高。DXF 的 COURTS 已含顺时针 90° 修订。
        self.blocks = {}
        for line in (folder / "lake_blocks.obj").read_text(encoding="utf8").splitlines():
            if line.startswith("o "):
                block = self.blocks[line[2:]] = []
            elif line.startswith("v "):
                block.append(Vector(self.map18_to_blender(*map(float, line.split()[1:3]))))
        self.blocks = {k: v[:len(v)//2] for k, v in self.blocks.items()}
        self.layers = {}
        dxf = (folder / "campus.dxf").read_text(encoding="utf8")
        for poly in dxf.split("0\nPOLYLINE\n8\n")[1:]:
            layer = poly.splitlines()[0]
            pairs = re.findall(r"\n10\n([^\n]+)\n20\n([^\n]+)\n", poly.split("SEQEND")[0])[1:]
            pts = [Vector(self.map18_to_blender(float(x), float(y))) for x, y in pairs]
            self.layers.setdefault(layer, []).append(pts)
        if len(self.blocks) != 33 or len(self.layers["COURTS"]) != 9:
            raise ValueError("需使用第18版 OBJ 与 DXF")
        self.sites = {}

    def map18_to_blender(self, E, N):
        z = (complex(E, N) - self.en[1]) * self.factor
        return z.real, z.imag

    def site(self, i, bounds):
        """投影到场景实测可用地块的最近点，保留原投影和局部位移用于复核。"""
        x, y = self.xy[i]
        left, bottom, right, top = bounds
        p = min(max(x, left), right), min(max(y, bottom), top)
        self.sites[i] = p
        print(f"[O6] {i} {self.rows[i]['地标']} {x:.2f},{y:.2f} -> {p[0]:.2f},{p[1]:.2f} Δ={math.dist(p,(x,y)):.2f}m")
        return p


PALETTE = {
    "砖红": (.47, .105, .062), "砖影": (.29, .055, .043), "米白": (.86, .755, .55),
    "青绿琉璃": (.048, .176, .134), "筒瓦": (.079, .238, .177), "脊线": (.026, .098, .085),
    "窗": (.045, .133, .165), "铁青": (.035, .065, .072), "翠瓦": (.025, .245, .155),
    "瓦脊": (.058, .35, .215), "檐底": (.37, .174, .064), "朱漆": (.62, .039, .014),
    "鎏金": (.85, .48, .09), "基石": (.36, .365, .32), "花岗岩": (.60, .575, .496),
    "青石": (.205, .255, .242), "草坪": (.195, .37, .102), "碧水": (.032, .335, .36),
    "彩绘蓝": (.024, .18, .285), "树影": (.048, .17, .068), "新叶": (.245, .452, .096),
    "球场绿": (.04, .345, .24), "球场红": (.63, .14, .084), "白线": (.95, .92, .83),
    "浅青绿": tuple(((v/255+.055)/1.055)**2.4 for v in (121,217,191)),
    "浅金黄": tuple(((v/255+.055)/1.055)**2.4 for v in (217,194,130)),
    "采光带": (.975,.987,1), "天窗": (.40,.68,.71), "浅灰": (.66,.69,.68),
    "兰溪湖水": (.036,.244,.277), "木桥": (.355,.125,.048), "深木": (.147,.048,.021),
    "银白": (.78,.815,.84), "灰褐": (.31,.241,.204), "灰蓝玻璃": (.29,.49,.635),
    "路面": (.126,.151,.152),
    "金肋": (.94,.79,.48), "金影": (.41,.293,.145), "象牙白": (.92,.85,.69),
}


def _circle(x, y, r, n):
    return [(x+r*math.cos(i*math.tau/n), y+r*math.sin(i*math.tau/n)) for i in range(n)]


class Solids:
    """每个构件独立封口。按场地、结构/装饰批合并，保留步行碰撞体的锐边。"""
    def __init__(self, center, angle=0):
        self.x, self.y = center
        self.c, self.s = math.cos(angle), math.sin(angle)
        self.v, self.f, self.colors = [], [], []

    def point(self, x, y):
        return self.x+self.c*x-self.s*y, self.y+self.s*x+self.c*y

    def loft(self, color, rings):
        n = len(rings[0])
        start = len(self.v)
        self.f.append(tuple(range(start+n-1, start-1, -1)))
        for j, ring in enumerate(rings):
            k = len(self.v)
            self.v.extend((*self.point(x, y), z) for x, y, z in ring)
            if j:
                for i in range(n):
                    a, b = k+i, k+(i+1)%n
                    self.f.append((a-n, b-n, b, a))
        self.f.append(tuple(range(k, k+n)))
        self.colors.extend([color]*(2+n*(len(rings)-1)))

    def prism(self, color, pts, low, high):
        if low >= high:
            raise ValueError((color, low, high))
        self.loft(color, [[(*p, z) for p in pts] for z in (low, high)])

    def box(self, color, x, y, w, d, low, high):
        self.prism(color, _rect(x, y, w, d), low, high)

    def post(self, color, x, y, r, low, high, n=12):
        self.prism(color, _circle(x, y, r, n), low, high)

    def line(self, color, a, b, w, low, high):
        dx, dy = (Vector(b)-Vector(a)).normalized() * (w/2)
        self.prism(color, [(p[0]-s*dy, p[1]+s*dx) for p, s in ((a,-1),(b,-1),(b,1),(a,1))], low, high)

    def emit(self, coll, name, detail=False):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.v, [], self.f)
        if mesh.validate():
            raise ValueError(f"非法网格 {name}")
        colors = list(dict.fromkeys(self.colors))
        for col in colors:
            mat = _material(col, PALETTE[col], "O6")
            if col in ("窗", "翠瓦", "瓦脊", "碧水", "鎏金", "青绿琉璃", "筒瓦"):
                bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                bsdf.inputs["Roughness"].default_value = .24
                bsdf.inputs["Metallic"].default_value = .56 if col == "鎏金" else .08
            mesh.materials.append(mat)
        mesh.polygons.foreach_set("material_index", [colors.index(c) for c in self.colors])
        bm = bmesh.new()
        bm.from_mesh(mesh)
        try:
            if any(not e.is_manifold or not e.is_contiguous for e in bm.edges) or any(
                    f.calc_area() < 1e-8 for f in bm.faces):
                raise ValueError(f"非闭合或退化构件 {name}")
            bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
            bm.to_mesh(mesh)
        finally:
            bm.free()
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        obj[PATCH_TAG] = True
        obj["o6_detail"] = detail
        coll.objects.link(obj)
        return obj


def _wing(body, trim, x, y, w, d, z, floors, *, cross=False, open_base=False, gallery=False, academy=False, xieshan=False):
    """实心教室楼，首层退让成外廊。立面按柱跨分隔凹窗，连廊采用开放柱列。"""
    story = 3.65
    eave = z+story*floors
    bays = max(2, round(w/4.3))
    if academy and bays % 2 == 0:  # 柱网避开入口正中
        bays += 1

    def box(group, color, u, v, width, depth, low, high):
        if cross:
            group.box(color, x-v, y+u, depth, width, low, high)
        else:
            group.box(color, x+u, y+v, width, depth, low, high)

    for f in range(floors):
        h = z+f*story
        empty = gallery or (f == 0 and open_base)
        inset = min(2.1, d*.24) if f == 0 else .52
        if not empty:
            box(body, "砖红", 0, 0, w-.15, d-2*inset, h, h+story-.27)
            if academy and f == 0:
                box(trim, "花岗岩", 0, 0, w-.04, d-2*inset+.09, h, h+.81)
        box(body, "米白", 0, 0, w, d, h+story-.27, h+story)
        for side in (-1, 1):
            front = side*(d/2-.21)
            for i in range(bays+1):
                u = (w-.48)*(i/bays-.5)
                box(body if f == 0 else trim, "砖红", u, front, .46, .42, h, h+story-.26)
                if academy and not f:
                    box(trim, "花岗岩", u, front, .57, .53, h, h+.72)
                if i == bays:
                    continue
                span = (w-.48)/bays
                mid = u+span/2
                if empty:
                    if f:
                        for dh in (.17, .61, 1.02):
                            box(trim, "铁青", mid, front, span, .08, h+dh, h+dh+.075)
                        for j in range(1, 8):
                            box(trim, "铁青", u+j*span/8, front, .045, .06, h+.17, h+1.04)
                    continue
                v = side*(d/2-inset+.035)
                sill = .05 if f == 0 and i == bays//2 else .94
                box(trim, "窗", mid, v, span-.73, .09, h+sill, h+2.94)
                if academy:
                    box(trim, "铁青", mid, v+side*.048, span-.69, .06, h+2.50, h+2.59)
                    box(trim, "铁青", mid, v+side*.048, span-.69, .06, h+sill, h+sill+.095)
                for du in (-.18, .18):
                    box(trim, "铁青", mid+span*du, v+side*.055, .065, .068, h+sill, h+2.94)
                box(trim, "米白", mid, v, span-.59, .28, h+2.94, h+3.07)
                if f:
                    box(trim, "米白", mid, front, span, .33, h+.75, h+.91)
            box(trim, "砖影", 0, front, w, .44, h+story-.5, h+story-.27)
        if not empty:
            for s in (-1, 1):
                for j in (-1, 1):
                    v = j*(d/2-inset)*.55
                    box(trim, "窗", s*(w/2-.04), v, .09, min(1.5, d*.17), h+.86, h+2.99)
                    box(trim, "米白", s*w/2, v, .23, min(1.8, d*.2), h+.74, h+.89)
                    box(trim, "铁青", s*(w/2+.01), v, .075, .085, h+.86, h+2.99)
    if xieshan:
        _xieshan_roof(trim, w, d, eave, cross)
        return
    # 厚檐板、起翘檐角与分段收坡的四坡瓦顶。
    box(trim, "檐底", 0, 0, w+.58, d+.66, eave, eave+.22)
    rise = min(2.65, .245*d)
    ridge = max(.75, w-d*.69)
    def roof_point(u, v, height):
        return (x-v, y+u, height) if cross else (x+u, y+v, height)

    def ring(width, depth, height):
        return [roof_point(u, v, height) for u, v in _rect(0, 0, width, depth)]
    trim.loft("翠瓦", [ring(w+1.4, d+1.55, eave+.2), ring(w+1.4, d+1.55, eave+.45),
                       ring(w-.65, d-1.1, eave+.71), ring(ridge, .38, eave+.42+rise)])
    box(trim, "瓦脊", 0, 0, ridge+.88, .43, eave+.42+rise, eave+.72+rise)
    for s in (-1, 1):
        # 瓦垄随檐口及屋面折坡，避免正射图上屋面成为单色矩形。
        for j in range(-int(ridge/1.5), int(ridge/1.5)+1):
            u = j*.72
            trim.loft("瓦脊", [[roof_point(u+du, s*v, h+dh) for du, dh in _rect(0, 0, .062, .062)]
                            for v, h in ((d/2+.76, eave+.45), (d/2-.55, eave+.71), (.19, eave+.42+rise))])
        box(trim, "瓦脊", s*(ridge/2+.28), 0, .28, .44, eave+.71+rise, eave+1.04+rise)
        for side in (-1, 1):
            box(trim, "瓦脊", s*(w/2+.43), side*(d/2+.5), .53, .49, eave+.43, eave+.77)


def _compound(body, trim, w, d, z, floors):
    # 高三文理楼保留原有的开口式合院。
    depth = min(10, d*.205)
    span = min(5.4, w*.15)
    _wing(body, trim, 0, (d-depth)/2, w, depth, z, floors)
    for side in (-1, 1):
        _wing(body, trim, side*(w-span)/2, -depth/2, d-depth, span, z, floors-1,
              cross=True, open_base=True)
    for side in (-1, 1):
        trim.box("草坪", side*w*.21, 0, w*.19, d*.075, z, z+.045)


def _shade_tree(trim, x, y, z, size=1):
    """花池内的小乔木，冠幅不侵入通行净空。"""
    trim.post("檐底", x, y, .16*size, z, z+3.5*size, 8)
    for a, b, h, c in [(0, 0, 3.2, "树影"), (.64, .36, 3.6, "草坪"),
                       (-.74, -.24, 3.4, "草坪"), (-.22, .12, 4.3, "新叶")]:
        trim.loft(c, [[(*p, z+(h+dh)*size) for p in _circle(x+a*size, y+b*size, r*size, 9)]
                      for dh, r in [(-.8, .56), (-.17, 1.39), (.54, 1.14), (1.1, .42)]])


def _pavilion(body, trim, z, n, r):
    floor = z+.45
    for j in range(3):
        body.post("花岗岩" if j%2 == 0 else "基石", 0, 0, r+.87-.26*j, -1.45 if not j else z+j*.15,
                  z+(j+1)*.15, n)
    posts = _circle(0, 0, r-.34, n)
    eave = floor+3.87
    for i, (a, b) in enumerate(pairwise(posts+[posts[0]])):
        body.post("基石", *a, .39, floor, floor+.32)
        body.post("朱漆", *a, .255, floor+.32, eave, 16)
        for h in (.34, 3.39):
            trim.post("鎏金", *a, .28, floor+h, floor+h+.11)
        trim.line("朱漆", a, b, .36, eave-.38, eave)
        trim.line("米白", a, b, .39, eave-.11, eave+.06)
        if i not in (n//4, n//4+n//2):
            body.line("花岗岩", a, b, .17, floor+.82, floor+.98)
            for j in range(1, 5):
                body.post("花岗岩", *Vector(a).lerp(Vector(b), j/5), .092, floor, floor+.87, 8)
    for level in range(2 if n == 6 else 1):
        size = (r+1.06)*(.62 if level else 1)
        h = eave+level*1.65
        rings = [(size, 0), (size, .21), (.73*size, .42), (.35*size, 1.38), (.18, 2.62)]
        trim.loft("翠瓦", [[(*p, h+dh) for p in _circle(0, 0, rad, n)] for rad, dh in rings])
        for a in _circle(0, 0, size, n):
            trim.loft("瓦脊", [[(*p, h+dh+.08) for p in _circle(a[0]*rad/size, a[1]*rad/size, .11, 6)]
                             for rad, dh in rings[1:]])
            trim.post("瓦脊", *a, .135, h+.18, h+.54)
    trim.post("鎏金", 0, 0, .23, h+2.61, h+3.12)
    trim.post("鎏金", 0, 0, .09, h+3.12, h+3.53)


def _court(body, trim, x, y, length, width, z, transverse=False):
    """长轴局部 X，副场在组内横置。场线、油漆区、篮圈单独渲染。"""
    def p(u, v):
        return (x-v, y+u) if transverse else (x+u, y+v)

    def slab(mat, u, v, w, d, lo, hi, target=trim):
        target.box(mat, *p(u, v), d if transverse else w, w if transverse else d, z+lo, z+hi)

    def arc(u, v, r, start, end, color="白线", h=.055):
        pts = [p(u+r*math.cos(start+(end-start)*i/24), v+r*math.sin(start+(end-start)*i/24))
               for i in range(25)]
        for a, b in pairwise(pts):
            trim.line(color, a, b, .064, z+h, z+h+.026)

    a, b = length/2, width/2
    slab("球场绿", 0, 0, length, width, 0, .033)
    slab("白线", 0, 0, .085, width, .033, .059)
    arc(0, 0, min(1.8, b*.23), 0, math.tau)
    for s in (-1, 1):
        slab("白线", s*a, 0, .088, width, .033, .06)
        slab("白线", 0, s*b, length, .088, .033, .06)
        slab("球场红", s*a*.79, 0, a*.42, b*.63, .033, .05)
        slab("白线", s*a*.58, 0, .077, b*.63, .05, .067)
        t = 0 if s == -1 else math.pi
        arc(s*a, 0, b*.87, t-math.pi/2, t+math.pi/2)
        arc(s*a*.58, 0, b*.216, 0, math.tau)
        slab("铁青", s*(a+.37), 0, .24, .25, 0, 3.4, body)
        slab("白线", s*(a-.26), 0, 1.42, .15, 3.18, 3.36)
        slab("米白", s*(a-1), 0, .10, 1.8, 2.94, 4.04)
        slab("窗", s*(a-1.06), 0, .04, 1.54, 3.08, 3.91)
        arc(s*(a-1.30), 0, .23, 0, math.tau, "朱漆", 3.05)


def _stairs(body, trim, run, width, low, high):
    # 由高端向 +X 下行，整个踏步剖面封成一个实心体，消除内部共面三角形。
    count = math.ceil((high-low)/.165)
    rise = (high-low)/count
    tread = run/(count-1)
    profile = [(0, -1.45), (run, -1.45)]
    for j in reversed(range(1, count)):
        h = high-rise*j
        profile.extend([(j*tread, h), ((j-1)*tread, h)])
        trim.box("青石", j*tread-.05, 0, .08, width-.1, h, h+.006)
    body.loft("花岗岩", [[(x, y, h) for x, h in profile] for y in (width/2, -width/2)])
    for s in (-1, 1):
        y = s*(width/2-.16)
        for j in range(count-1):
            x = (j+.5)*tread
            h = high-(j+1)*rise
            body.box("基石", x, y, tread, .32, h, h+.21)
            if j%3 == 0:
                body.post("铁青", x, y, .07, h+.2, h+1.08, 8)
        trim.loft("铁青", [[(x, y+v, h+dh) for v, dh in _rect(0, 1, .12, .12)]
                           for x, h in ((0, high), (run, low))])
    print(f"[O6] 楼梯 {count} 级，步高 {rise:.5f}，踏面 {tread:.3f}，净宽 {width-.64:.2f}")


def _retire(scene):
    # 只在当前内存场景禁用精确匹配的旧占位组，包括它们的独立立面与庭园。
    south = [o for o in scene.objects if o.name.startswith(("南区学堂 · 东院 · ", "南区学堂 · 西院 · "))]
    north = [scene.objects[f"西北区 · {kind} 0{i}{suffix}"] for i in (3, 4, 5)
             for kind in ("学生公寓", "宿舍侧翼") for suffix in ("", " · 建筑细部")]
    if len(south) != 86 or sum("建筑细部" in o.name for o in south) != 8:
        raise RuntimeError("旧南区学堂名称或数量变化，请重新核对")
    for o in south+north+[scene.objects["丹心亭 · 操场南"]]:
        o.hide_render = o.hide_viewport = True


def _west_site(scene, dg):
    """仅撤下西区学堂的完整组团。集合号、数量和实测地块须同时匹配。"""
    west = [o for o in scene.objects if o.name.startswith("西区学堂 · ")]
    counts = {k:sum(o.users_collection[0].name.startswith(k+"  ") for o in west)
              for k in ("12","21","46")}
    if len(west) != 45 or counts != {"12":5,"21":4,"46":36}:
        raise RuntimeError(f"西区学堂对象清单变化 {counts}")
    if not all(o.get("o10_west") for o in west):
        lo,hi = _bounds(west,dg)
        if math.dist((*lo,*hi),(-376.19,-190.54,0,-313.81,-131.46,19.15)) > .1:
            raise RuntimeError(f"西区学堂位置不符 {lo} {hi}")
        for o in west:
            o["o10_west"] = o.hide_render = o.hide_viewport = True
    print(f"[O10] 西区学堂剔除 {counts}")

    # 南横路仅保留田径场至艺术馆东侧的接入口，腾出湖湾、桥头和学堂用地。
    # 西南环路在原有折点向校园边缘退让，校道两层路面同步移动。
    for prefix in ("校舍基面与广场","校道 · 车道与浅色路肩","校园路网 · 路缘石"):
        obj = _find(scene.objects,prefix)
        if obj.data.get("o10_routed"):
            continue
        mesh = obj.data.copy()
        bm = bmesh.new()
        try:
            bm.from_mesh(mesh)
            bm.transform(obj.matrix_world)
            if prefix == "校舍基面与广场":
                # 清退废弃的南区和西区学堂底板。
                pad = [v for v in bm.verts if (-394<v.co.x<-298 and -205<v.co.y<-129)
                       or (-288<v.co.x<-170 and -286<v.co.y<-202)]
                if len(pad) != 96 or any(e.other_vert(v) not in pad for v in pad for e in v.link_edges):
                    raise RuntimeError("西区学堂基面变化")
                bmesh.ops.delete(bm,geom=pad,context="VERTS")
            elif prefix.startswith("校道"):
                todo = [v for v in bm.verts if abs(v.co.x+390)<.01 and -204<v.co.y<-196]
                verts = set()
                while todo:
                    v = todo.pop()
                    if v not in verts:
                        verts.add(v)
                        todo.extend(e.other_vert(v) for e in v.link_edges)
                edges = {e for v in verts for e in v.link_edges}
                faces = list({f for v in verts for f in v.link_faces})
                if len(verts) != 48:
                    raise RuntimeError(f"兰溪湖南横路网格变化 {len(verts)}")
                bmesh.ops.bisect_plane(bm, geom=list(verts)+list(edges)+faces,
                    plane_co=(-136,0,0), plane_no=(1,0,0), dist=1e-5, clear_inner=True)
                cuts = [e for e in bm.edges if e.is_boundary]
                caps = bmesh.ops.holes_fill(bm,edges=cuts,sides=0)["faces"]
                if len(caps) != 2:
                    raise RuntimeError("南横路切面异常")
                for f in caps:
                    f.material_index = next(g.material_index for e in f.edges for g in e.link_faces if g != f)
                # 球场西侧支路北段改接跨湾石桥。
                spur = [v for v in bm.verts if -165 < v.co.x < -159 and -219 < v.co.y < -217]
                if len(spur) != 8:
                    raise RuntimeError("球场支路端点变化")
                for v in spur:
                    v.co.y = -242
                    v.co.x += 1.7
                corner = [v for v in bm.verts if -355 < v.co.x < -349 and -253 < v.co.y < -247]
                if len(corner) != 8:
                    raise RuntimeError("环路转角位置变化")
                for v in corner:
                    v.co.x -= 19.5
                # 环路路肩与截短的横路基层整体封底，面层保留原有路面标高。
                for face in bm.faces:
                    if face.normal.z < -.99 and any(v.co.z<0 and
                            (abs(v.co.x+136)<.01 or v in corner or v in spur) for v in face.verts):
                        for v in face.verts:
                            v.co.z = -1.45
            else:
                # 路缘石和短划线是独立封闭小块，按连通分量清理，保留其他道路。
                removed = set()
                for v in bm.verts:
                    if v in removed or not (-391 < v.co.x < -136 and -223 < v.co.y < -196):
                        continue
                    todo = [v]
                    while todo:
                        u = todo.pop()
                        if u not in removed:
                            removed.add(u)
                            todo.extend(e.other_vert(u) for e in u.link_edges)
                bmesh.ops.delete(bm,geom=list(removed),context="VERTS")
            if any(not e.is_manifold for e in bm.edges):
                raise RuntimeError(f"{prefix} 调整后未闭合")
            bm.transform(obj.matrix_world.inverted())
            bm.to_mesh(mesh)
        finally:
            bm.free()
        mesh.update()
        mesh["o10_routed"] = True
        obj.data = mesh
    for i in range(85,91):
        lamp = scene.objects[f"校道 · 弧臂路灯.{i:03}"]
        lamp.hide_render = lamp.hide_viewport = True
    dg.update()


def _campus(scene, dg, ground, north, lake):
    survey = Survey(scene, dg)
    _west_site(scene,dg)
    _retire_gym_zone(scene, dg)
    _retire(scene)
    _retire_lanxi(scene, dg)
    dg.update()
    terrain = _surface([ground], dg)
    water = _surface([o for o in scene.objects if not o.hide_render and o.name.startswith("映波 · ")], dg)
    areas = []
    def group(name, center, width, depth, angle=0, *, dry=True):
        body, trim = Solids(center, angle), Solids(center, angle)
        samples = [body.point(u,v) for u in (width*(i/8-.5) for i in range(9))
                   for v in (depth*(j/8-.5) for j in range(9))]
        heights = [_height(terrain, p) for p in samples]
        if None in heights or (dry and any(_height(water, p) is not None for p in samples)):
            raise ValueError(f"{name} 地块越界或侵占原湖面 {center} {width} {depth}")
        areas.append((name, body, trim, width, depth, min(heights)-FOUNDATION))
        return body, trim

    # 新科学馆继续沿用已验收的北岸地块。
    _, west_wing = _bounds([scene.objects["新华学堂 · 翼廊.001"]], dg)
    center = survey.site(29, (west_wing.x+20.1, -97, -146, -94))
    _teaching_cluster(group, survey, 29, center, 36, 41, .235)
    first = len(areas)
    _south_bank(group, survey)
    _sports_halls(group, survey)
    checked_sites = {name for name,*_ in areas[first:]}

    # 浣霞亭取逸仙湖西岸高纬段的第一处水面，向陆侧退足台基半径。
    shore = _surface([scene.objects["映波 · 逸仙湖"]], dg)
    bank_y = min(survey.xy[34][1], 107)
    bank_x = next(x/4 for x in range(-1200, -850) if _height(shore, (x/4, bank_y)) is not None)
    pavilions = [
        ("丹心亭", survey.site(24, (-95, -325, -88, -320)), 6, 4.9, .16),
        ("浣霞亭", survey.site(34, (bank_x-9, bank_y, bank_x-7, bank_y)), 8, 3.75, .16),
        ("文昌阁", survey.site(8, (-79, 93, -69, 107)), 6, 4.3, .16),
    ]
    for name, p, n, r, z in pavilions:
        body, trim = group(name, p, 2*r+1.74, 2*r+1.74)
        _pavilion(body, trim, z, n, r)

    # 只选靠近31号的五片，排除64号原球场。先从修订图恢复场距、长轴与副场转角，
    # 再将整组一起配准到既有科学馆的横向长边。
    origin = Vector(survey.xy[31])
    courts = [pts[:4] for pts in survey.layers["COURTS"] if (pts[0]-origin).length < 55]
    assert len(courts) == 5
    axis = (courts[0][0]-courts[0][1]).normalized()
    perp = Vector((-axis.y, axis.x))
    center = survey.site(31, (-84, -8, -82, -4))
    body, trim = group("科学馆旁篮球场", (center[0]-6.5, center[1]), 45, 54)
    body.box("球场红", 0, 0, 45, 54, -1.45, .24)
    for pts in courts:
        rel = sum(pts, Vector((0, 0)))/4-origin
        length, width = (pts[0]-pts[1]).length, (pts[2]-pts[1]).length
        _court(body, trim, 6.5+axis.dot(rel), perp.dot(rel), length, width, .24, length<22)
    print(f"[O6] 31 CAD 长轴 {math.degrees(math.atan2(axis.y, axis.x)):.2f}° → 场景科学馆 0°")

    # 文理楼分列同一开敞院落，北侧接女生宿舍和楼梯下平台。
    low, high = .22, 3.72
    plaza = survey.site(61, (-369, 325, -363, 329))
    stair = survey.site(62, (-333, 322, -330, 329))
    edge = stair[0]-6
    body, trim = group("男生三区上层广场", (edge-25, plaza[1]), 50, 48)
    body.box("花岗岩", 0, 0, 50, 48, -1.45, high)
    for s in (-1, 1):
        for y in (s*15, s*19):
            trim.box("青石", 0, y, 49, .34, high, high+.018)
        trim.box("青石", s*18, 0, .33, 39, high, high+.017)
        for y in (-12, 12):
            body.box("基石", s*21, y, 4.2, 7.2, high, high+.41)
            trim.box("草坪", s*21, y, 3.9, 6.9, high+.41, high+.45)
            _shade_tree(trim, s*21, y, high+.45)
            for j in range(3):
                trim.box("檐底", s*(18.5+j*.16), y, .13, 3.9, high+.4, high+.49)
            for j in (-1, 1):
                trim.box("青石", s*18.66, y+j*1.6, .51, .2, high, high+.41)
    for k in range(-6, 7):
        trim.box("基石", 0, k*3.6, 49.9, .042, high, high+.009)
        trim.box("基石", k*3.6, 0, .045, 47.9, high, high+.008)
    for r, col in [(6, "基石"), (5.6, "米白"), (4.85, "基石"), (4.55, "花岗岩")]:
        h = high+.04-.004*r
        trim.post(col, 0, 0, r, high, h, 40)
    body, trim = group("广场下行楼梯", (edge, stair[1]), 25, 8)
    _stairs(body, trim, 12, 8, low, high)
    body, trim = group("高三下层平台", (edge+36, stair[1]), 48, 14)
    body.box("花岗岩", 0, 0, 48, 14, -1.45, low)
    body, trim = group("文理楼间庭院", (-283, 262), 38, 44)
    body.box("基石", 0, 0, 38, 44, -1.45, low)
    for s in (-1, 1):
        trim.box("草坪", s*13.5, 0, 7, 34, low, low+.04)
        for y in (-13, 0, 13):
            _shade_tree(trim, s*13.5, y, low+.04, 1.1)
    body, trim = group("下层步道", (-301, 336), 5, 102)
    body.box("花岗岩", 0, 0, 5, 102, -1.45, low-.008)
    for y in (344, 374):
        body.box("花岗岩", 3.6, y-336, 2.4, 4, -1.45, low-.014)
    # 临近阶梯的空地保留东西向步行带，树池与石栏让出梯口。
    body, trim = group("坡脚林荫步道", (-320, 353), 35, 33)
    body.box("基石", 0, 0, 35, 4, -1.45, low)
    body.box("基石", 5, -9, 4, 14, -1.45, low-.007)
    body.box("基石", 5, -18.2, 4, 4.5, -1.45, low-.007)
    for x in (-14, -7, 0, 10):
        for y in (-6, 6):
            body.post("基石", x, y, 1.33, -1.45, .46, 12)
            trim.post("草坪", x, y, 1.18, .46, .49, 12)
            _shade_tree(trim, x, y, .49, 1.35)
    for i, bounds, w, d, floors, z in [
        (59, (-368, 382, -365, 387), 35, 16, 6, high),
        (60, (-363, 355, -361, 360), 39, 16, 6, high),
        (14, (-372, 292, -366, 296), 33, 19, 3, high),
        (53, (-289, 338, -287, 344), 20, 14, 5, low),
        (54, (-289, 366, -287, 374), 20, 14, 5, low),
        (12, (-285, 294, -279, 298), 31, 30, 4, low),
        (16, (-288, 219, -285, 227), 30, 27, 4, low),
        (6, (-151, 124, -141, 134), 26, 15, 4, .22),
    ]:
        p = survey.site(i, bounds)
        body, trim = group(survey.rows[i]["地标"], p, w+3, d+3)
        body.box("花岗岩", 0, 0, w+3, d+3, -1.45, z)
        if i in (12, 16):
            _compound(body, trim, w, d, z, floors)
        else:
            _wing(body, trim, 0, 0, w, d, z, floors)
    gap = survey.sites[12][1]-survey.sites[16][1]-30.5
    assert 30 <= gap <= 50
    print(f"[O6] 文理楼净距 {gap:.2f}m")
    body, trim = group("山地球场步道", (-360, 373), 8, 12)
    body.box("基石", 0, 0, 8, 12, -1.45, high-.015)
    p = survey.site(13, (-325, 375, -324, 388))
    body, trim = group("男生三区旁篮球场", p, 34, 35)
    body.box("球场红", 0, 0, 34, 35, -1.45, high)
    for y in (-8.5, 8.5):
        _court(body, trim, 0, y, 28, 15, high)

    body, trim = group("球场连接廊", (-345, 385), 10, 5)
    body.box("基石", 0, 0, 10, 5, -1.45, high-.02)
    survey.info["geometry"] = _finish_sites(areas, scene, dg, north, lake, checked_sites)
    _verify_lanxi(scene, dg, survey, terrain)
    return survey


def _finish_sites(areas, scene, dg, north, lake, checked_sites):
    built = []
    parcels = []
    additions = []
    for name, body, trim, w, d, bottom in areas:
        coll = north if body.y > 150 else lake
        if min(p[2] for p in body.v) > bottom+.001:
            raise ValueError(f"{name} 地基未达埋深")
        parts = [body.emit(coll, "O6 · "+name)]
        if trim.f:
            parts.append(trim.emit(coll, "O6 · "+name+" · 细部", True))
        built.extend(parts)
        if name in checked_sites:
            additions.extend(parts)
        else:
            parcels.append((body.x, body.y, w/2, d/2))
    # 通过实心结构的水平包围盒约束装饰，单独检查各翼的瓦垄坐标。
    for name, body, trim, w, d, _ in areas:
        if name != "广场下行楼梯" and any(abs(x-body.x) > w/2+1 or abs(y-body.y) > d/2+1
                                      for x, y, z in trim.v if z > 9):
            raise RuntimeError(f"{name} 的高处构件超出建筑用地")
    # 仅处理实际碰到新楼的独立树、灯，保留校道及转盘外围的林带。
    dg.update()
    new_bounds = [(o, *_bounds([o],dg)) for o in additions]
    surfaces = {}
    def intersects(obj, lo, hi):
        for new,a,b in new_bounds:
            if any(lo[i] > b[i] or hi[i] < a[i] for i in range(3)):
                continue
            if new not in surfaces:
                surfaces[new] = _surface([new],dg)
            if obj not in surfaces:
                surfaces[obj] = _surface([obj],dg)
            if surfaces[new].overlap(surfaces[obj]):
                return new.name
        return None

    for o in scene.objects:
        if o.type != "MESH" or not (o.name.startswith("校道 · 弧臂路灯") or
                                    any(c.name.startswith("15  校园林带") for c in o.users_collection)):
            continue
        lo, hi = _bounds([o], dg)
        p = (lo+hi)/2
        if max(hi.x-lo.x, hi.y-lo.y) < 25 and (any(
                abs(p.x-x)<a+3.5 and abs(p.y-y)<b+3.5 for x, y, a, b in parcels)
                or (not o.hide_render and intersects(o,lo,hi))):
            o.hide_viewport = o.hide_render = True
    dg.update()
    # 按原模型真实三角面检测，桥的包围盒覆盖湖面大半，不能用包围盒代替。
    protected = [o for o in scene.objects if o.type == "MESH" and not o.hide_render and
                 not o.get(PATCH_TAG) and (o.name.startswith(("十字桥 · 木", "艺术馆 · ", "天象馆 · ",
                 "田径场 · ", "西看台 · ", "中门 · ", "三重台地", "映波 · ", "山顶 · 亭",
                 "球场 · 红色", "西园 · 湖亭", "湖亭 · 湾岸", "网球场组")) or
                 any(c.name[:2] in ("02","03","04","05","06","07","08","12","13") for c in o.users_collection))]
    bboxes = [(o, *_bounds([o], dg)) for o in protected]
    conflicts = []
    # 地形与场地基面承托基础。其余可见网格逐一复核，包含校道、泳池、车位和 O8 建筑。
    for old in scene.objects:
        if (old.type != "MESH" or old.hide_render or old in additions or
                old.name.startswith(("校园轮廓 · ", "校舍基面与广场", "背景 · "))):
            continue
        hit = intersects(old, *_bounds([old],dg))
        if hit:
            conflicts.append((hit,old.name))
    print(f"[O11] {len(additions)} meshes, {len(checked_sites)} sites, conflicts={conflicts}")
    for obj in built:
        a, b = _bounds([obj], dg)
        tree = None
        for old, c, d in bboxes:
            if any(a[i] > d[i] or b[i] < c[i] for i in range(3)):
                continue
            tree = tree or _surface([obj], dg)
            if tree.overlap(_surface([old], dg)):
                conflicts.append((obj.name, old.name))
    if conflicts:
        raise RuntimeError(f"建筑/岸线冲突 {conflicts}")
    tris = sum(len(o.data.loop_triangles) for o in built)
    print(f"[O6] {len(built)} meshes, {tris} triangles, {len(protected)} protected, 0 conflicts")
    return dict(new_meshes=len(built), triangles=tris, protected_checked=len(protected),
                conflicts=len(conflicts), minimum_foundation_m=FOUNDATION,
                o9_structures=[o.name for o in additions if not o.get("o6_detail") and o.name.startswith(
                    ("O6 · 小球馆","O6 · 宋庆龄体育馆","O6 · 网球场","O6 · 体育馆"))],
                o11_structures=[o.name for o in additions if not o.get("o6_detail")])


def render_o6_previews(scene, bounds):
    folder = Path(__file__).resolve().parent / "renders/diff"
    render_minimap_bg(scene, bounds, folder/"o11_south_lake_verify.png",
                      view=((-249,-168,0), (0,0,1), 308))
    for stem, focus, direction, span in [
        ("south_lake", (-249, -168, 4), (0, .40, 1.78), 446),
        ("northwest_terrace", (-332, 333, 6), (1, -.34, .94), 208),
    ]:
        render_minimap_bg(scene, bounds, folder/f"o6_{stem}_preview.png", view=(focus, direction, span))
    render_minimap_bg(scene, bounds, folder/"o9_gym_zone_preview.png",
                      view=((-232, 11, 3), (.01, -.59, 1.74), 294))


# 新地标采用现场资料里的名称和相对位置。没有校史档案支持的建成年代不作推断。
# 编号、稳定 ID、名称、类别、观景机位偏移、注视高度、说明。
VIEWS = [
    (19, "grade_one", "高一学堂", "teaching", (37,29,48), 13,
     "高一学堂紧邻兰溪湖西岸。状元桥西端接楼前步道，临湖长楼沿南北方向展开，三排红砖楼向西围合出两座采光庭院。"),
    (22, "grade_two", "高二学堂（新综合楼）", "teaching", (-27,39,49), 15,
     "2026 年启用的新综合楼紧邻高一学堂西南侧，北门转盘面向西岸林荫校道。三排翠绿歇山顶教学楼由架空连廊串联，西侧接错层的米白平顶翼楼。"),
    (None, "junior_academy", "初中学堂", "teaching", (-28,35,54), 10,
     "位于兰溪湖南岸东南侧，紧邻萧友梅艺术馆和蓝球场。2026 年新综合楼启用后，原高二学堂改作初中学堂。三排教学楼分列在中央连廊两侧，北端两座短翼朝向圆形树坛广场。"),
    (20, "shuxiang_garden", "书香园", "garden", (-3,18,24), .4,
     "从圆形树坛广场向西南，初中学堂与高一学堂之间的绿荫深处便是书香园。水池、亭子与低矮的书房围合出课间休憩空间，向北可以望见横过兰溪湖的状元桥。"),
    (21, "xiangshan_reading", "香山书房", "library", (12,10,12), 3,
     "香山是中山的旧称。书房临书香园水池而建，低矮瓦顶下留出遮阳外廊，面向红柱水亭，是南岸学堂之间的阅读与休憩节点。"),
    (None, "waterside_pavilion", "红柱水亭", "pavilion", (-8,9,8), 3,
     "香山书房旁的水亭以灰石方墩架在水面上，朱柱和彩梁托起四角翠瓦亭顶。沿深色木栏旁的曲廊可以回到南园。校友特意区分了这座书香园小亭和田径场南面的丹心亭。"),
    (29, "new_science_hall", "新科学馆", "teaching", (-13,-25,30), 8,
     "兰溪湖北岸的新科学馆分为两排平行主楼，临湖一排面向状元桥和艺术馆。两端的短楼与主楼之间留出开口，可由廊下步入中央庭园。"),
    (31, "science_courts", "科学馆旁篮球场", "sports", (27,-36,47), .5,
     "科学馆附近的三片主场和两片小场，主场长边与科学馆平行。沿球场往南可到天象馆，圆顶另一侧还能望见东门旁原有的红绿球场。"),
    (24, "danxin_pavilion", "丹心亭", "pavilion", (13,-15,10), 4,
     "田径场南门一侧的六角纪念亭。2014 年操场局部定向图与校友回忆共同帮助辨认了位置，拾级登亭可回望运动场南弯道。"),
    (34, "huanxia_pavilion", "浣霞亭", "pavilion", (-14,-11,11), 3,
     "逸仙湖西岸的小亭。由亭前向东可越过石岸望见湖畔教学楼，向西则接泳池一带的校道。亭址依据校友辨认与原有岸线复原。"),
    (8, "wenchang_pavilion", "文昌阁", "pavilion", (-13,-15,12), 4,
     "文昌阁位于旧址建筑群西北一带。这里靠近寿屏山林缘，从阁旁望向中轴，可看到逸仙堂蓝瓦与两旁堂舍绿瓦之间的色彩变化。"),
    (32, "qingling_square", "庆龄广场", "plaza", (15,-15,24), 1,
     "知难堂前的庆龄广场是湖畔教学区与体育场馆之间的集散处。沿旗杆旁的环形步道走一圈，可辨认出通向逸仙湖和兰溪湖的不同方向。"),
    (58, "zhinan_hall", "知难堂", "teaching", (-31,-32,37), 11,
     "沿庆龄广场往南，临校道的红砖教学楼是知难堂。从楼前向西可望见宋庆龄体育馆，向东沿路可到旧科学馆和红绿篮球场。"),
    (43, "old_science_hall", "科学馆（旧）", "teaching", (25,-42,42), 12,
     "旧科学馆在知难堂东侧、庆龄广场东南方向，长立面朝向南侧校道。向东是红绿篮球场，往南经过林荫路可到兰溪湖北岸的新科学馆。"),
    (33, "qingling_gym", "宋庆龄体育馆（庆龄堂）", "sports", (38,-39,47), 19,
     "从主泳池穿过校道，迎面就是宋庆龄体育馆。红砖外墙外环绕米白柱廊，浅青绿色四坡屋顶上有两条交叉的白色采光带，东侧正对庆龄广场。"),
    (17, "tennis_court", "网球场", "sports", (17,-12,26), .8,
     "宋庆龄体育馆与小球馆之间的室外网球场。砖红色缓冲区包围翠绿色场地，白色端线、单打和双打边线分列在球网两侧。"),
    (45, "small_ball_gym", "小球馆", "sports", (28,-44,31), 0,
     "从网球场往南，浅金色条纹四坡顶下是小球馆。场馆沿东西向展开，外墙以红砖和浅灰色柱列相间，南侧校道通往兰溪湖西岸入口。"),
    (6, "campus_library", "图书馆", "library", (24,-30,23), 8,
     "早期的逸仙堂兼具礼堂和图书馆功能。今天的校园地图上，图书馆在旧址西侧独立成楼，连接湖边教学区与山脚林荫校道。"),
    (5, "alumni_hall", "校友楼", "teaching", (32,-24,24), 8,
     "校友楼位于文保中轴以西，向东通往旧址堂舍，向西可往图书馆。沿这段校道回望，可以同时看到老校舍与后来扩展的教学楼。"),
    (None, "shouping_deck", "寿屏山观景台", "pavilion", (14,19,14), 1,
     "逸仙堂背后的寿屏山上，观景台与山顶亭相邻。漫游中的花岗岩游径从北坡绕行约 86.4 米抵达台边，可俯瞰旧址中轴的层层台地。"),
    (12, "senior_science", "高三理科楼", "teaching", (-15,-34,25), 7,
     "高三理科楼与女生宿舍二区、三区同处下层平台。向南望去，开阔庭院另一头是高三文科楼，向西北可循台阶前往男生三区。"),
    (16, "senior_arts", "高三文科楼", "teaching", (-25,33,27), 6,
     "高三文科楼位于游泳馆附属间西北。校友确认了这两处建筑的区别，也指出文理楼间留有宽阔空地，课间行走可横穿庭院。"),
    (61, "upper_plaza", "男生三区上层广场", "plaza", (41,-10,24), .3,
     "第三饭堂与男生宿舍三区之间的上层广场。广场东北方向有下行楼梯，连接高三教学区。漫游按现场反馈把上下两层的高差设为 3.5 米。"),
    (62, "terrace_stairs", "广场下行楼梯", "stairs", (16,-14,10), .1,
     "从男生三区广场循花岗岩石阶下行，台脚接通女生宿舍和高三理科楼一带。漫游将这段坡地分作二十二级，沿两侧扶手可辨认高差。"),
    (13, "hillside_courts", "男生三区旁篮球场", "sports", (30,-29,39), .4,
     "男生三区旁的篮球场设在较高的山地平台。球场与第三饭堂一带由宿舍外的步道相连，从场边可俯看下层宿舍区与通往心境湖的校道。"),
    (14, "third_canteen", "第三饭堂", "dining", (20,29,19), 5,
     "第三饭堂靠近男生三区上层广场。校友回忆中的就餐路线把宿舍、广场和下行石阶串联起来，往教学区走时要经过这段高差。"),
    (59, "boys_three_b", "男生宿舍三区B座", "residential", (-25,24,26), 11,
     "男生宿舍三区的西北一座，校友辨认为 B 座。楼旁可通往山地篮球场，与东南侧的 A 座共同构成山坡上的生活区。"),
    (60, "boys_three_a", "男生宿舍三区A座", "residential", (15,-29,23), 10,
     "男生宿舍三区的 A 座靠近上层广场。从宿舍前的开敞处向南能看到第三饭堂，沿广场边缘走可以找到通往下层的楼梯。"),
    (53, "girls_two", "女生宿舍二区", "residential", (-26,-21,25), 8,
     "女生宿舍二区所在的下层平台向南连接高三理科楼，向北通往女生宿舍三区。由此向西看，男生三区广场位于更高一层。"),
    (54, "girls_three", "女生宿舍三区", "residential", (-23,-23,23), 8,
     "女生宿舍三区与二区在同一层校道旁。附近有心境湖畔的集散场地，从楼旁可辨认山地球场的高台和湖区的低岸。"),
    (47, "lanxi_lake", "兰溪湖", "lake", (14,38,65), .1,
     "兰溪湖把南岸学堂和北岸教学楼分隔开来，状元桥在湖中交叉，东侧是弧形的萧友梅艺术馆。湖岸是辨认纪中新旧教学区的好位置。"),
    (48, "xinjing_lake", "心境湖", "lake", (39,-43,44), .1,
     "心境湖位于北区生活组团一带，旧模型也写作“心镜湖”。湖西北有暖黄色集散广场，从环湖校道向西可以走向山地宿舍和球场。"),
    (30, "zhuangyuan_bridge", "状元桥", "bridge", (17,27,46), .5,
     "状元桥是兰溪湖上的十字形木栈道。南端石阶接圆形树坛广场，北端通往新科学馆与小球馆之间的广场，东臂接滨水大道，西臂通往高一学堂。"),
]


# 蓝图右向 -X、下向 +Y，桥轴不再依赖旧桥灯。
def _retire_lanxi(scene, dg):
    # 仅为原剧场的金属屋面替换局部材质槽，不改动共用材质。
    for name in ("湖畔 · 弧形场馆","艺术馆 · 金属屋面、采光天窗和门厅"):
        obj = scene.objects[name]
        obj.data = obj.data.copy()
        for i,mat in enumerate(obj.data.materials):
            if mat.name in ("金属板 · 雾蓝","艺术馆 · 钛灰"):
                obj.data.materials[i] = _material("剧场石墨灰铝板",(.137,.143,.158),"O11")
    # 临水平台底板从旧湖中抬至实心广场面，原台面和栏杆高度不变。
    platform = scene.objects["湖畔 · 临水平台"]
    mesh = platform.data.copy()
    mw = platform.matrix_world
    inv = mw.inverted()
    for v in mesh.vertices:
        p = mw @ v.co
        if p.z < 0:
            p.z = .001
            v.co = inv @ p
    mesh.update()
    platform.data = mesh
    for name, expected in (("湖畔 · 弧形场馆", (-152.138,-166.107)),
                           ("田径场 · 塑胶场地与径赛八道", (-52,-198.5))):
        a,b = _bounds([scene.objects[name]],dg)
        if math.dist((a+b).xy/2,expected) > .02:
            raise RuntimeError(f"蓝图定位点变动 {name}")
    names = {prefix+basin for basin in ("西区 · 小湖", "南区 · 水岸", "湖区 · 曲岸与长桥")
             for prefix in ("映波 · ", "石岸 · ")}
    names.update(("浅滩 · 花石驳岸、菖蒲与睡莲", "清荷 · 浮叶、花蕊与三重花瓣", "浅水带 · 蒲草与穗"))
    for name in names:
        obj = scene.objects[name]
        obj.hide_viewport = obj.hide_render = True
    for obj in scene.objects:
        if obj.name.startswith("十字桥 · "):
            obj.hide_viewport = obj.hide_render = True


def _promenade(group, x, y):
    body, trim = group("桥头圆形树坛广场", (x,y), 24, 24)
    for r, h, color in [(12,.244,"青石"),(11.58,.255,"米白"),(10.94,.263,"基石"),
                        (10.62,.274,"花岗岩"),(6.32,.28,"米白"),(6,.286,"花岗岩")]:
        body.post(color, 0, 0, r, -1.45, h, 72)
    for i in range(32):
        a = i*math.pi/16
        trim.line("基石", (6.34*math.cos(a), 6.34*math.sin(a)),
                  (10.61*math.cos(a), 10.61*math.sin(a)), .055, .274, .282)
    for r, h, color in [(4.45,.59,"基石"),(4.55,.73,"米白"),(4.01,.79,"草坪")]:
        body.post(color, 0, 0, r, .286, h, 48)
    _shade_tree(trim, 0, 0, .79, 2.17)
    for i, (tx,ty) in enumerate(_circle(0,0,2.42,9)):
        trim.post("新叶" if i%2 else "树影", tx, ty, .83, .78, 1.41, 10)


def _wood_rail(body, trim, a, b, floor):
    """木栏的上下枋和交叉棂条；通行口留空。"""
    for h in (.17,.82,1):
        body.line("檐底", a, b, .115, floor+h, floor+h+.11)
    n = math.ceil(math.dist(a,b)/1.1)
    a, b = Vector(a), Vector(b)
    for i in range(n):
        p,q = a.lerp(b,i/n),a.lerp(b,(i+1)/n)
        trim.box("檐底", *p, .115, .115, floor, floor+1.09)
        for h,k in ((.27,.83),(.83,.27)):
            trim.loft("檐底", [[(x,y,floor+z) for x,y in _rect(*pt,.062,.062)]
                             for pt,z in ((p,h),(q,k))])


def _flying_roof(trim, x, y, r, z, rise):
    # 四坡攒尖顶。横剖面角部上翘，纵剖面先缓后陡，瓦脊沿四角升起。
    def point(side, t, scale, h):
        u, v = ((t,-1),(1,t),(-t,1),(-1,-t))[side]
        return x+r*u*scale, y+r*v*scale, z+rise*h+.55*abs(t)**4*scale**2
    levels = [(1,0),(1,.07),(.78,.135),(.48,.32),(.22,.65),(.035,1)]
    trim.loft("翠瓦", [[point(s,j/6,scale,h) for s in range(4) for j in range(-6,6)]
                     for scale,h in levels]+[[(*point(s,j/6,.035,1)[:2],z+rise+.04)
                                             for s in range(4) for j in range(-6,6)]])
    for s in range(4):
        for j in range(-6,6):
            width = .17 if j == -6 else .047
            ribs = []
            for scale,h in levels[1:]:
                u,v,w = point(s,j/6,scale,h)
                ribs.append([(*p,w+.03) for p in _rect(u,v,width*scale+.02,width*scale+.02)])
            trim.loft("瓦脊", ribs)
        u,v,w = point(s,-1,1,.07)
        trim.post("瓦脊", u,v,.089,w,w+.28,8)
    trim.post("鎏金", x,y,.14,z+rise,z+rise+.36)


def _water_pavilion(body, trim):
    floor = 1.22
    # 灰石墩托起亭台与两折游廊，墩间露出水面。
    for x,y,w,d in ((0,0,6.5,6.5),(5.38,0,4.26,2.76),(8.88,2.25,2.74,7.26)):
        body.box("花岗岩",x,y,w,d,floor-.34,floor)
    for x,y in [(a,b) for a in (-2.9,2.9) for b in (-2.9,2.9)]+[
            (2.9,1.2),(2.9,-1.2),(7.7,-1.2),(7.7,1.2),(10,-1.2),(7.7,5.62),(10,5.62)]:
        body.box("基石",x,y,.61,.61,-1.45,floor-.33)
        body.box("米白",x,y,.49,.49,floor,floor+.26)
        high = 4.96 if abs(y)==2.9 else 4.19
        body.box("朱漆",x,y,.328,.328,floor+.26,high)
        trim.box("鎏金",x,y,.36,.36,high-.51,high-.405)
    for a,b in [((-2.9,-2.9),(2.9,-2.9)),((-2.9,2.9),(2.9,2.9)),((-2.9,-2.9),(-2.9,2.9)),
                ((2.9,-2.9),(2.9,-1.2)),((2.9,1.2),(2.9,2.9)),
                ((2.9,1.2),(7.7,1.2)),((2.9,-1.2),(10,-1.2)),((10,-1.2),(10,5.62)),((7.7,1.2),(7.7,5.62))]:
        _wood_rail(body,trim,a,b,floor)
    for s in (-1,1):
        for cross in (False,True):
            def beam(c,u,v,w,d,base,top):
                if cross:
                    trim.box(c,v,u,d,w,base,top)
                else:
                    trim.box(c,u,v,w,d,base,top)
            beam("彩绘蓝",0,s*2.9,6.18,.37,4.52,4.98)
            beam("米白",0,s*2.9,6.75,.71,4.98,5.12)
            for j in range(-3,4):
                beam("碧水",j*.79,s*3.09,.57,.035,4.55,4.93)
                beam("鎏金",j*.79,s*3.12,.27,.035,4.68,4.8)
        trim.box("彩绘蓝",5.21,s*1.2,4.65,.3,3.93,4.19)
        trim.box("彩绘蓝",8.85+s*1.15,2.18,.3,7.06,3.93,4.19)
    _flying_roof(trim,0,0,3.98,5.1,2.42)
    for x,y,w,d in [(5.38,0,5.18,3.5),(8.85,2.25,3.5,8.1)]:
        trim.box("米白",x,y,w,d,4.19,4.34)
        trim.loft("翠瓦", [[(*p,h) for p in _rect(x,y,w-r,d-r)]
                          for r,h in ((0,4.34),(0,4.49),(.9,4.63),(3.25,5.48))])
    for i in range(6):
        body.box("花岗岩",8.88,6.13+i*.5,2.74,.5,-1.45, floor-(i+1)*.14)


# O8 · 将 sat_01_south_lake_academies 的十字桥与漫游桥轴对齐后，
# 主楼长脊平行于 X，端楼平行于 Y。照片只作形制参考，不导入贴图。
_EAVE = .65


def _xieshan_roof(trim, length, depth, eave, cross):
    """下部四面放坡，上部两坡在山花两侧收口。所有屋面、瓦脊均有厚度。"""
    def point(u, v, h):
        return (-v, u, eave+h) if cross else (u, v, eave+h)

    def ring(a, b, h):
        return [point(u, v, h) for u, v in _rect(0, 0, 2*a, 2*b)]

    a, b = length/2+_EAVE, depth/2+_EAVE
    gable = a-b*.48
    top = .43+.49*b
    trim.loft("米白", [ring(a-.32,b-.32,0), ring(a-.32,b-.32,.205)])
    trim.loft("脊线", [ring(a,b,.205), ring(a,b,.36)])
    levels = [(a,b,.36), (a-.78,b-.78,.515), (gable,b*.52,.36+.175*b),
              (gable-.075,.14,top)]
    trim.loft("青绿琉璃", [ring(*level) for level in levels])

    # 阴影线、主脊及山花边线，脊尾略微抬起。
    trim.loft("脊线", [ring(gable+.28,.215,top), ring(gable+.28,.215,top+.21)])
    trim.loft("筒瓦", [ring(gable+.36,.145,top+.21), ring(gable+.36,.145,top+.31)])
    for s in (-1, 1):
        u, v, z = point(s*(gable+.23),0,top+.31)
        trim.post("脊线",u,v,.14,z,z+.26,8)
        for t in (-1, 1):
            trim.loft("筒瓦", [[point(s*(w-.10)+du,t*(d-.09)+dv,h+.048)
                               for du,dv in _rect(0,0,.19,.19)] for w,d,h in levels])
            trim.loft("米白", [[point(s*(w-.018)+du,t*(d-.09)+dv,h-.08)
                               for du,dv in _rect(0,0,.11,.15)] for w,d,h in levels[2:]])
        count = int(gable/.65)
        for i in range(-count, count+1):
            u = i*(gable-.36)/count
            trim.loft("筒瓦", [[point(u+du,s*(d-.04),h+dh)
                               for du,dh in _rect(0,0,.052,.058)] for _,d,h in levels])


def _open_storey(body, trim, length, depth, z, door):
    """首层保留内退外廊和贯穿门洞。教室为两段实心砖体，槛下饰花岗岩。"""
    half = depth/2-1.8
    for left,right in ((-length/2+.08,door-1.9),(door+1.9,length/2-.08)):
        w, x = right-left, (left+right)/2
        body.box("花岗岩",x,0,w,2*half,z,z+.78)
        body.box("砖红",x,0,w,2*half,z+.78,z+3.38)
        n = max(1, round(w/3.7))
        for side in (-1,1):
            for j in range(n):
                mid = left+w*(j+.5)/n
                trim.box("窗",mid,side*(half+.035),w/n-.52,.07,z+.97,z+2.9)
                trim.box("铁青",mid,side*(half+.09),.077,.04,z+.97,z+2.9)
                trim.box("米白",mid,side*(half+.08),w/n-.37,.18,z+.87,z+.97)


def _skywalk(body, trim, z, x, y, length, *, along_y, width=3.15):
    """各跨只到主楼外墙；首层柱廊、二三层廊板和低檐雨篷。"""
    def box(dst, color, u, v, w, d, low, high):
        if along_y:
            dst.box(color,x-v,y+u,d,w,z+low,z+high)
        else:
            dst.box(color,x+u,y+v,w,d,z+low,z+high)

    # 预留收口缝，避免栏板、封边与楼面重叠。
    span = length-.04
    box(body,"基石",0,0,span,width,0,.055)
    for h in (3.65,7.3):
        box(body,"米白",0,0,span,width,h-.27,h)
        for side in (-1,1):
            v = side*(width/2-.11)
            box(trim,"砖红",0,v,span,.18,h,h+.44)
            box(trim,"铁青",0,v,span,.12,h+.99,h+1.08)
            for k in range(1,math.ceil(span/.62)):
                box(trim,"铁青",-span/2+.62*k,v,.055,.065,h+.44,h+1)
    for side in (-1,1):
        for u in (-span*.32, span*.32):
            v = side*(width/2-.24)
            for low,high in ((.055,3.38),(3.65,7.03),(7.3,10.42)):
                box(body if low < 1 else trim,"砖红",u,v,.31,.30,low,high)
    box(trim,"米白",0,0,span,width+.28,10.42,10.61)
    box(trim,"青绿琉璃",0,0,span,width+.36,10.61,10.84)
    # 横廊遇三层端楼时，脊线须低于 10.95 米檐底。
    box(trim,"脊线",0,0,span,.17,10.84,10.91 if not along_y else 10.98)


def _pave_around(body, width, depth, footprints, z):
    """地坪在各楼基外分块封底，既不让基座重叠，也不在通廊下留洞。"""
    # 共线楼角统一到毫米，避免 22.4-2.6 与 19.8 的浮点尾差产生碎面。
    footprints = [tuple(round(v,3) for v in rect) for rect in footprints]
    xs = sorted({-width/2,width/2} | {x for a,_,b,_ in footprints for x in (a,b)})
    for a,b in pairwise(xs):
        intervals = sorted((y0,y1) for x0,y0,x1,y1 in footprints if x0 < b and x1 > a)
        start = -depth/2
        for end,after in intervals+[(depth/2,depth/2)]:
            if end-start > .001:
                body.box("花岗岩",(a+b)/2,(start+end)/2,b-a,end-start,-1.45,z)
            start = after


def _teaching_cluster(group, survey, number, center, width, depth, z):
    """分栋生成楼基、结构与屋顶，独立核验檐口净距。"""
    name = "初中学堂" if number == 22 else survey.rows[number]["地标"]
    yard, details = group(name,center,width,depth)
    # 主楼按北到南排列。端楼的长边旋转 90°，高度降一层。
    if number == 19:
        main = [(-5,y,36,9.6) for y in (19.6,0,-19.6)]
        ends = [(19.6,0,46,7.2)]
    elif number == 22:
        # 两列各三栋，中央留六米贯穿廊。
        main = [(side*11.6,y,17.2,9.6) for y in (19.6,0,-19.6) for side in (-1,1)]
        ends = [(side*24.6,17.6,14.4,4.8) for side in (-1,1)]
    else:
        main = [(-1.25,14,29.8,8.8),(-.55,-14,30.8,8.8)]
        ends = [(-13.5,0,13.4,6.8),(13.4,.45,12.2,6.8)]
    foundations, roofs = [], []
    min_gap = math.inf
    for cross, wings in ((False,main),(True,ends)):
        for j,(x,y,length,d) in enumerate(wings,1):
            label = f"{name} · {'端楼' if cross else '主楼'}{j}"
            w,h = (d,length) if cross else (length,d)
            origin = (center[0]+x,center[1]+y)
            body,trim = group(label,origin,w,h)
            body.box("花岗岩",0,0,w,h,-1.45,z)
            _wing(body,trim,0,0,length,d,z,3 if cross else 4,
                  cross=cross,open_base=not cross,academy=True,xieshan=True)
            if not cross:
                _open_storey(body, trim, length, d, z, door=0 if number == 22 else -x)
            foundations.append((x-w/2,y-h/2,x+w/2,y+h/2))
            xs,ys,_ = zip(*(body.v+trim.v))
            left,right = min(xs)-center[0],max(xs)-center[0]
            bottom,top = min(ys)-center[1],max(ys)-center[1]
            if max(abs(left),abs(right)) > width/2 or max(abs(bottom),abs(top)) > depth/2:
                raise ValueError(f"{label} 屋檐越界")
            for a,b,c,e in roofs:
                gap = math.hypot(max(left-c,a-right,0),max(bottom-e,b-top,0))
                if gap < .45:
                    raise ValueError(f"{label} 屋面净距不足 {gap:.3f}")
                min_gap = min(min_gap,gap)
            roofs.append((left,bottom,right,top))

    _pave_around(yard,width,depth,foundations,z)
    if number in (19,22):
        if number == 22:
            _skywalk(yard,details,z,0,0,49,along_y=True,width=5.56)
            for s in (-1,1):
                _skywalk(yard,details,z,s*21.2,19.6,1.7,along_y=False,width=2.8)
        else:
            for _,y,_,_ in main:
                _skywalk(yard,details,z,14.5,y,2.7,along_y=False)
        for side in (-1,1):
            y = side*9.8
            if number == 19:
                _skywalk(yard,details,z,8.7,y,9.88,along_y=True)
            for x in ((-18,-10,1) if number == 19 else (-16,-7,7,16)):
                details.box("基石",x,y,4.45,5.36,z,z+.12)
                details.box("草坪",x,y,4.15,5.06,z+.12,z+.18)
                _shade_tree(details,x,y,z+.18,1.05)
    else:
        # 四角留缝，短楼通过低层分跨廊与主楼相接，正中保留观景通道。
        for x,y,length,_ in ends:
            for side in (-1,1):
                start = y+side*length/2
                end = side*9.6
                _skywalk(yard,details,z,x,(start+end)/2,abs(end-start),along_y=True,width=2.8)
        for side in (-1,1):
            details.box("基石",side*5.15,0,6.3,12,z,z+.11)
            details.box("草坪",side*5.15,0,5.9,11.6,z+.11,z+.16)
            for y in (-3.2,3.2):
                _shade_tree(details,side*5.15,y,z+.16,1.26)
    key = "junior_academy" if number == 22 else str(number)
    survey.info.setdefault("split_roofs", {})[key] = dict(
        main_dimensions_m=[[w,d] for _,_,w,d in main], end_buildings=len(ends),
        min_eave_gap_m=round(min_gap,3), site_dimensions_m=[width,depth])
    print(f"[O8] {name} 主楼 {len(main)}，端楼 {len(ends)}，檐口最小净距 {min_gap:.2f} m")


def _new_academy(group, survey):
    """北侧转盘接入口路，西翼随斜路向东退台。"""
    name = "高二学堂（新综合楼）"
    center = survey.site(22, (-349,-187,-349,-187))
    z = .247
    yard, detail = group(name, center, 38,44)
    rows = [(0,16.5,35.4), (-.2,0,35.6), (.8,-16.5,34)]
    footprints = []
    for j, (x,y,w) in enumerate(rows,1):
        body, trim = group(f"{name} · 主楼{j}", (center[0]+x,center[1]+y), w,8.8)
        body.box("花岗岩",0,0,w,8.8,-1.45,z)
        _wing(body,trim,0,0,w,8.8,z,5,open_base=True,academy=True,xieshan=True)
        _open_storey(body,trim,w,8.8,z,door=-x)
        footprints.append((x-w/2,y-4.4,x+w/2,y+4.4))
    _pave_around(yard,38,44,footprints,z)
    for side in (-1,1):
        y = side*8.25
        for x in (-12,11):
            # 两端各让出 6 cm 柱础，保留外廊收口缝。
            _skywalk(yard,detail,z,x,y,7.7-2*.06,along_y=True,width=3)
        for x in (-5.5,4.7):
            detail.box("基石",x,y,4.1,2.6,z,z+.24)
            detail.box("草坪",x,y,3.85,2.35,z+.24,z+.28)
            _shade_tree(detail,x,y,z+.28,.86)

    # 错层平顶翼楼退让西侧校道。
    for j,(x,y,w,d,floors) in enumerate([(-373,-187,8.6,17,4),(-372.2,-201.72,7,12,2)],1):
        body, trim = group(f"新综合楼 · 西翼{j}",(x,y),w,d)
        body.box("基石",0,0,w,d,-1.45,z)
        for i in range(floors):
            h = z+3.65*i
            body.box("象牙白",0,0,w-.24,d-.24,h,h+3.35)
            body.box("米白",0,0,w,d,h+3.35,h+3.65)
            for side in (-1,1):
                for k in range(3):
                    trim.box("窗",side*(w/2-.08),(k-1)*d/3,.08,d/3-.58,h+.87,h+2.96)
                trim.box("砖红",0,side*(d/2-.08),w*.47,.08,h,h+3.35)
        h += 3.65
        trim.box("浅灰",0,0,w-.4,d-.4,h,h+.05)
        for side in (-1,1):
            trim.box("象牙白",0,side*(d/2-.1),w,.2,h,h+.55)
            trim.box("象牙白",side*(w/2-.1),0,.2,d-.4,h,h+.55)
        trim.box("象牙白",0,d*.15,w*.53,d*.33,h+.05,h+1.36)
        trim.box("米白",0,d*.15,w*.58,d*.36,h+1.36,h+1.57)
    # 西侧窗台挑出 11.5 cm，廊端退到窗台外。
    _skywalk(yard,detail,z,-18.91,0,1.46,along_y=False,width=3.4)

    body,trim = group("新综合楼 · 入口转盘",(-355,-149),21,32)
    body.post("路面",0,0,10,-1.45,.208,64)
    for r,low,high,col in [(9.7,.208,.22,"米白"),(9.38,.22,.23,"路面"),
                           (4.6,.23,.37,"米白"),(4.2,.37,.42,"草坪")]:
        body.post(col,0,0,r,low,high,64)
    for x,y in _circle(0,0,3.45,12):
        trim.post("新叶",x,y,.38,.42,.78,10)
    _shade_tree(trim,0,0,.42,1.15)
    for a,b in pairwise(_circle(0,0,6.97,36)):
        trim.line("白线",a,Vector(a).lerp(Vector(b),.57),.075,.23,.243)
    for side in (-1,1):
        body.box("花岗岩",0,side*13,5,6,-1.45,.21)
    gap = min(a[1]-b[1] for a,b in pairwise(rows))-8.8-2*_EAVE
    if gap < .45:
        raise ValueError("新综合楼檐口净距不足")
    survey.info["split_roofs"]["22"] = dict(main_dimensions_m=[[w,8.8] for _,_,w in rows],
        end_buildings=2, min_eave_gap_m=round(gap,3), site_dimensions_m=[38,44], west_wing_floors=[4,2])


def _retire_gym_zone(scene, dg):
    # 北馆在源文件中名为校史馆，南馆名为体育馆。仅替换两栋、附属立面和夹在中间的旧蓝场。
    boxes = {
        "校史馆与大礼堂": (-365.19,-11.19,0,-294.81,23.19,13.60),
        "校史馆与大礼堂 · 建筑细部": (-364.84,-14.65,.01,-295.16,22.56,13.97),
        "网球场组.001": (-365,-27.45,.02,-311,-13.37,1.11),
        "体育馆": (-369.19,-71.19,0,-290.81,-28.81,13.60),
        "体育馆 · 建筑细部": (-368.84,-74.65,.01,-291.16,-29.44,13.97),
    }
    for name, box in boxes.items():
        obj = scene.objects[name]
        if obj.get("o9_retired"):
            continue
        lo,hi = _bounds([obj],dg)
        if obj.type != "MESH" or math.dist((*lo,*hi),box) > .08:
            raise RuntimeError(f"两馆原始范围变化，停止替换 {name} {lo} {hi}")
    for name in boxes:
        obj = scene.objects[name]
        obj["o9_retired"] = obj.hide_render = obj.hide_viewport = True


def _sports_halls(group, survey):
    for i,x,y,w,d,h,name in [
        (33,-337,5.6,41,41,15.6,"宋庆龄体育馆（庆龄堂）"),
        (45,-331,-54,66,29,11.8,"小球馆"),
    ]:
        center = survey.site(i,(x,y,x,y))
        body, trim = group(name,center,w,d)
        stone = "米白" if i == 33 else "浅灰"
        body.box("花岗岩",0,0,w,d,-1.45,.23)
        body.box("基石",0,0,w-6,d-6,.23,.94)
        body.box("砖红",0,0,w-6,d-6,.94,h-.86)
        body.box(stone,0,0,w-.6,d-.6,h-.86,h-.23)
        body.box("铁青",0,0,w,d,h-.23,h)
        for cross,length,depth in [(False,w,d),(True,d,w)]:
            bays = round((length-6)/4.5) | 1
            span = (length-6)/bays
            for side in (-1,1):
                def facade(dst,col,u,v,a,b,low,high):
                    if cross:
                        dst.box(col,side*v,u,b,a,low,high)
                    else:
                        dst.box(col,u,side*v,a,b,low,high)
                edge = depth/2-3
                for j in range(bays+1):
                    u = (j-bays/2)*span
                    facade(body,stone,u,edge+1.73,.65,.75,.23,h-.86)
                    facade(trim,"基石",u,edge+1.73,.91,.98,.23,1.26)
                    facade(trim,stone,u,edge+1.73,.96,1.05,h-1.57,h-.86)
                    if j == bays:
                        continue
                    mid = u+span/2
                    door = j == bays//2
                    for low,high in [(.23 if door else 1.75,4.5),(h*.51,h-2)]:
                        facade(trim,"窗",mid,edge+.05,span-.44,.1,low,high)
                        for part in (-1,0,1):
                            facade(trim,stone,mid+part*(span-.44)/4,edge+.14,.082,.08,low,high)
                        facade(trim,stone,mid,edge+.18,span-.28,.36,high,high+.19)
                facade(trim,stone,0,edge+.51,length-6,1.02,4.82,5.12)
                facade(trim,stone,0,edge+1.5,span-.95,3,4.5,4.82)
        _hall_roof(body,trim,w,d,h,i==33)
    _tennis(group, survey)
    _gym_walk(group)


def _gym_walk(group):
    """体育馆东门通向庆龄广场，树池分列在通往网球场的步道两侧。"""
    body, trim = group("两馆林荫步道",(-312,-6),54,64)
    # 以东门台阶为起点，铺装绕开路缘、球场与两馆的基础。
    for x,y,w,d in [(10.75,11.6,30.5,5),(4,-7.7,3.6,33.6),
                    (-2.45,-19.5,9.3,3.6),(-17.5,-31.05,3,4.8),
                    (4,23.45,3.6,18.7)]:
        body.box("花岗岩",x,y,w,d,-1.45,.205)
    for side in (-1,1):
        trim.box("青石",10.75,11.6+side*2.22,30.5,.19,.205,.221)
    for x in (0,8,16):
        for y in (5.6,17.6):
            body.box("基石",x,y,4.3,3,-1.45,.52)
            trim.box("草坪",x,y,4,2.76,.52,.57)
            for side in (-1,1):
                trim.box("檐底",x,y+side*1.27,3.9,.38,.57,.65)
            _shade_tree(trim,x,y,.57,1.49)
    for x,y in [(-4,-12),(-4,-26),(-12,-31.2),(-24,-31.2),(10,-9),(10,-21),(18,-15)]:
        body.post("基石",x,y,1.72,-1.45,.29,24)
        trim.post("草坪",x,y,1.54,.29,.34,24)
        _shade_tree(trim,x,y,.34,1.66)


def _hall_roof(body, trim, w, d, h, main):
    """四坡统一坡度，金属板肋在斜脊处收口，采光窗沿两条中轴上坡。"""
    rise = 5.6 if main else 4.15
    run = d/2-(1 if main else .21)
    peak = h+rise
    body.loft("浅青绿" if main else "浅金黄",
              [[(*p,z) for p in _rect(0,0,w-2*t,d-2*t)] for t,z in ((0,h),(run,peak))])
    for sx in (-1,1):
        for sy in (-1,1):
            trim.loft("天窗" if main else "金肋", [
                [(sx*(w/2-t)+dx,sy*(d/2-t)+dy,z) for dx,dy in _rect(0,0,.26,.26)]
                for t,z in ((.16,h+.07),(run,peak+.09))])
    trim.box("采光带" if main else "金肋",0,0,w-2*run,2 if main else .42,peak,peak+.17)
    for cross, length, depth in [(False,w,d),(True,d,w)]:
        for side in (-1,1):
            def strip(col,u,width,t0,t1,base,thick):
                rings = []
                for t in (t0,t1):
                    v,z = side*(depth/2-t),h+rise*t/run+base
                    rings.append([(v,u+du,z+dz) if cross else (u+du,v,z+dz)
                                  for du,dz in _rect(0,thick/2,width,thick)])
                trim.loft(col,rings)
            if main:
                strip("采光带",0,1.86,0,run,0,.17)
                for j in range(9):
                    strip("天窗",0,.76,.32+j*2.13,2.18+j*2.13,.17,.064)
            else:
                # 金色屋面横向板缝在山面旋转 90 度。
                for j in range(-int(length/2),int(length/2)+1):
                    end = min(run,length/2-abs(j)-.24)
                    if end > .1:
                        strip("金影",j,.26,0,end,0,.04)
                        strip("金肋",j,.13,0,end,.04,.075)


def _tennis(group, survey):
    center = survey.site(17,(-341,-25.5,-341,-25.5))
    body,trim = group("网球场",center,36.58,18.29)
    body.box("球场红",0,0,36.58,18.29,-1.45,.21)
    body.box("球场绿",0,0,23.77,10.97,.21,.23)
    # 双打边线、单打边线、发球线和中线，球网中心下垂到 0.914 m。
    for side in (-1,1):
        trim.box("白线",side*11.835,0,.1,10.97,.23,.245)
        trim.box("白线",side*11.735,0,.1,.06,.23,.245)
        for y in (5.46,4.09):
            trim.box("白线",0,side*y,23.57,.05,.23,.245)
        trim.box("白线",side*6.375,0,.05,8.13,.23,.245)
        body.post("铁青",0,side*6.4,.075,.21,1.36)
        for j in range(1,40):
            trim.box("铁青",0,side*j*.16,.028,.026,.27,1.09+.15*(j/40)**2)
        for j in range(7):
            trim.box("铁青",0,side*3.17,.026,6.34,.32+.11*j,.34+.11*j)
    trim.box("白线",0,0,12.7,.05,.23,.245)
    trim.loft("白线",[[(dx,y,1.12+.156*(y/6.4)**2+dz) for dx,dz in _rect(0,0,.065,.055)]
                     for y in (j*.8 for j in range(-8,9))])
    trim.box("白线",0,0,.054,.064,.245,1.12)





# 蓝图右向 -X、下向 +Y。四臂对应南、北、东、西桥台的直岸段。
_SHORE = [
    (-164.9,-232),(-164.9,-215),(-170,-202),(-179,-188),(-183,-175),(-184,-158),
    (-181,-146),(-174,-136),(-178,-133),(-191,-135),(-204,-141),(-215,-152),
    (-221,-152),(-221,-143),(-225,-135),(-235,-128),(-241,-126),(-251,-126),
    (-259,-130),(-265,-139),(-268,-143),(-268,-155),(-265,-173),(-260,-189),
    (-251,-211),(-241,-211),(-233,-214),(-219,-216),(-201,-218),(-174,-220),
    (-174,-229),(-173,-236),(-168,-238),(-164.9,-236),
]
_BRIDGE = (-246,-148)
_ARMS = {"南": ((0,-1),63), "北": ((0,1),22), "东": ((1,0),25), "西": ((-1,0),22)}


def _shoreline(group):
    body,_ = group("兰溪湖",(-216,-182),108,116)
    pts = []
    for i,q in enumerate(_SHORE):
        p = Vector(q)
        a,b = (Vector(_SHORE[j%len(_SHORE)]) for j in (i-1,i+1))
        r = min(2.6,(a-p).length*.23,(b-p).length*.23)
        a,b = p+(a-p).normalized()*r,p+(b-p).normalized()*r
        for t in (0,.25,.5,.75,1):
            pts.append(a.lerp(p,t).lerp(p.lerp(b,t),t))
    body.prism("兰溪湖水",[(x-body.x,y-body.y) for x,y in pts],-1.45,.14)
    # 共用岸线和角平分线，使每段石岸端面相接。
    bank,edge = group("兰溪石岸",(-216,-182),110,118)
    strip = []
    for i,p in enumerate(pts):
        a = (p-pts[i-1]).normalized()
        b = (pts[(i+1)%len(pts)]-p).normalized()
        n = Vector((a.y+b.y,-a.x-b.x))/(1+a.dot(b))
        strip.append((p-Vector((bank.x,bank.y)),n))
    for (a,u),(b,v) in pairwise(strip+[strip[0]]):
        bank.prism("基石",[a,b,b+.68*v,a+.68*u],-1.45,.24)
        edge.prism("花岗岩",[a,b,b+.34*v,a+.34*u],.24,.275)


def _cross_bridge(group,survey):
    body,trim = group("状元桥",_BRIDGE,56,97)
    z = 1.20
    body.box("木桥",0,0,8,8,z-.35,z)
    for s in (-1,1):
        for t in (-1,1):
            body.box("基石",s*3.46,t*3.46,.54,.54,-1.45,z-.35)
            for x,y in ((4,2),(2,4)):
                _wood_rail(body,trim,(s*4,t*4),(s*x,t*y),z)
    for r,h,col in [(2.8,.013,"深木"),(2.67,.024,"木桥"),(.62,.032,"金肋")]:
        trim.post(col,0,0,r,z,z+h,32)
    ends = {}
    for name,((dx,dy),length) in _ARMS.items():
        def at(d,w=0):
            return dx*d-dy*w,dy*d+dx*w

        def slab(dst,col,d,w,run,width,lo,hi):
            a,b = (run,width) if dx else (width,run)
            dst.box(col,*at(d,w),a,b,lo,hi)

        span = length-4
        slab(body,"木桥",4+span/2,0,span,4,z-.32,z)
        n = math.ceil(span/.38)
        for j in range(1,n):
            slab(trim,"深木",4+span*j/n,0,.021,3.98,z,z+.009)
        for side in (-1,1):
            _wood_rail(body,trim,at(4,side*1.94),at(length,side*1.94),z)
            for j in range(8,length,6):
                slab(body,"基石",j,side*1.52,.48,.5,-1.45,z-.32)
            for d in (4,length):
                slab(body,"深木",d,side*1.94,.19,.19,z,z+1.25)
                slab(trim,"金肋",d,side*1.94,.23,.23,z+1.25,z+1.33)
        for i in range(6):
            h = z-i*.16
            slab(body,"花岗岩",length+.25+.5*i,0,.5,4.4,-1.45,h)
            for side in (-1,1):
                slab(body,"基石",length+.25+.5*i,side*2,.5,.32,h,h+.21)
        ends[name] = body.point(*at(length+3))
    survey.sites[30] = _BRIDGE
    survey.sites[47] = (-215,-181)
    survey.info["south_bank"] = dict(bridge_xy=_BRIDGE, landings_xy=ends,
        tree_plaza_xy=(-246,-226), junior_xy=survey.sites["junior_academy"],
        grade_one_xy=survey.sites[19],grade_two_xy=survey.sites[22],turnaround_xy=(-355,-149))



def _art_quarter(group):
    # 广场与原临水平台基座接平，东、北两面接校道。
    body,trim = group("艺术馆陆地广场",(-157,-184),46,116)
    body.prism("花岗岩",[(x+157,y+184) for x,y in [
        (-136.08,-200),(-166,-200),(-175,-185),(-179.5,-173),(-179.5,-151),
        (-171,-136),(-171,-125),(-136.08,-125)]],-1.45,0)
    # 展馆和附楼基座分别封底，周围分块铺地。
    for a,b in [(-164,-163.5),(-163.5,-152.5),(-152.5,-151.5),(-151.5,-136.5),(-136.5,-136.12)]:
        spans = [(-241.96,-200)]
        if a == -163.5:
            spans = [(-241.96,-212.5),(-201.5,-200)]
        if a == -151.5:
            spans = [(-241.96,-240),(-202,-200)]
        for c,d in spans:
            body.box("基石",(a+b)/2+157,(c+d)/2+184,b-a,d-c,-1.45,.16)
    path = [(-17,-2),(-21,7),(-23,15),(-23,26),(-21,35),(-16,44)]
    for i,(a,b) in enumerate(pairwise(path)):
        body.line("木桥",a,b,3.1,-1.45,.31+i*.006)
        if i:
            body.post("木桥",*a,1.55,-1.45,.305,16)
        for j in range(1,20):
            p = Vector(a).lerp(Vector(b),j/20)
            v = (Vector(b)-Vector(a)).normalized()
            n = Vector((-v.y,v.x))*1.54
            trim.line("深木",p-n,p+n,.024,.31+i*.006,.315+i*.006)
    for title,x,y,w,d,h,col in [
            ("银白展馆",-144,-221,15,38,11.6,"银白"),("方形附楼",-158,-207,11,11,8.3,"灰褐")]:
        body,trim = group("艺术馆"+title,(x,y),w,d)
        body.box("基石",0,0,w,d,-1.45,.43)
        body.box(col,0,0,w-.38,d-.38,.43,h)
        body.box(col,0,0,w,d,h,h+.32)
        for s in (-1,1):
            for j in range(int(d/3)):
                t = (j+.5)*d/int(d/3)-d/2
                trim.box("窗",s*(w/2-.16),t,.08,d/int(d/3)-.45,1.06,h-1.33)
                trim.box(col,s*(w/2-.11),t,.16,d/int(d/3)-.43,h*.5,h*.5+.21)
            trim.box("窗",0,s*(d/2-.15),w*.67,.1,.44,h*.51)
            trim.box(col,0,s*(d/2-.12),w,.24,h+.32,h+.76)
            trim.box(col,s*(w/2-.12),0,.24,d-.48,h+.32,h+.76)
        if col == "银白":
            trim.box("浅灰",0,0,6,21,h+.32,h+.6)
            for i in range(-4,5):
                for s in (-1,1):
                    trim.box("灰蓝玻璃",s*1.41,i*2.25,2.65,2.1,h+.6,h+.77)
        else:
            trim.box("灰褐",0,0,4,3,h+.32,h+1.46)
    body,trim = group("跨湾人行石桥",(-170,-224),12,4)
    for i in range(-7,8):
        h = 1.25-.135*abs(i)
        body.box("花岗岩",i*.8,0,.8,3.8,-1.45 if abs(i)==7 else h-.22,h)
        for s in (-1,1):
            body.box("基石",i*.8,s*1.78,.16,.19,h,h+.85)
            body.box("米白",i*.8,s*1.78,.8,.21,h+.85,h+.99)


def _garden(group,survey):
    px,py = -274,-247
    pool = survey.site(20,(px,py,px,py))
    book = survey.site(21,(-271,-224,-271,-224))
    body,trim = group("书香园",pool,36,27)
    for col,scale,z in (("青石",1,.32),("花岗岩",.969,.36),("碧水",.925,.38)):
        pts=[]
        for j in range(64):
            t = math.tau*j/64
            r = scale*(1+.055*math.cos(3*t)+.042*math.sin(5*t))
            pts.append((15.8*math.cos(t)*r,11.8*math.sin(t)*r))
        body.prism(col,pts,-1.45,z)
    body,trim = group("香山书房",book,19,11)
    body.box("基石",0,0,19,11,-1.45,.34)
    _wing(body,trim,0,0,17,8.6,.34,1,academy=True)
    pavilion = (px+6.25,py)
    survey.sites["waterside_pavilion"] = pavilion
    body,trim = group("红柱水亭",pavilion,21,18)
    _water_pavilion(body,trim)
    body,trim = group("书香园林径",(-274,-246),86,69)
    body.line("花岗岩",(15.13,7.9),(15.13,30),3.2,-1.45,.222)
    body.line("花岗岩",(13.5,15.2),(-30,15.2),2.6,-1.45,.21)
    body.line("花岗岩",(-29,15),(-38,-20),3.4,-1.45,.206)
    for i,(x,y) in enumerate([(22,2),(25,-6),(18,-9),(10,-14),(1,-17),(-9,-15),(-16,-10),
             (-21,-4),(-20,4),(-16,10),(-10,11.5),(-3,12.2),(27,-17),(34,-23),(0,-26),
             (-13,-23),(-26,-14),(-28,-5),(-27,6),(-31,22),(-21,24),(-14,21),(32,-10)]):
        body.post("基石",x,y,1.36,-1.45,.23)
        trim.post("草坪",x,y,1.25,.23,.26)
        _shade_tree(trim,x,y,.26,1.35+.28*math.cos(i))



def _bank_paths(group):
    body,trim = group("滨水大道与桥头广场",(-227,-167),182,98)
    def slab(x0,x1,y0,y1,z=.21,col="花岗岩"):
        body.box(col,(x0+x1)/2-body.x,(y0+y1)/2-body.y,x1-x0,y1-y0,-1.45,z)

    slab(-212,-171,-131,-125)
    slab(-220,-212,-142,-125)
    slab(-218,-215,-150.4,-142,.24)
    slab(-222,-220,-134,-125)
    slab(-253,-239,-125,-121.98,.24)
    slab(-284,-253,-125,-123.7)
    slab(-252,-240,-215,-212,.24)
    slab(-241,-231,-220,-216,.207)
    slab(-235,-176,-222,-220,.207)
    slab(-276,-269,-153,-143,.24)
    slab(-271,-268.85,-196,-153,.19)
    slab(-271,-258,-212,-210,.2)
    body.line("花岗岩",(-42,-28),(-32,-43),3.6,-1.45,.192)
    slab(-283,-269,-142,-138,.183)
    slab(-286,-276,-154,-142)
    for i in range(8):
        x = 19+i*4.7
        trim.box("基石",x,39,.043,5.94,.21,.218)
    for x,y in [(-178,-128),(-191,-128),(-205,-128),(-214,-134),
                (-265,-128),(-280,-130),(-292,-135),(-297,-144),(-309,-135),
                (-197,-220.5),(-208,-220.5),(-224,-220.5),(-233,-215.6)]:
        body.post("基石",x+227,y+167,1.38,-1.45,.35)
        trim.post("草坪",x+227,y+167,1.21,.35,.39)
        _shade_tree(trim,x+227,y+167,.39,1.29)

    # 北岸车道另一侧，广场与树池绕开新华学堂和停车带。
    body,trim = group("状元桥北岸广场",(-267,-95),50,34)
    slab(-279,-246,-112,-89,.19)
    slab(-294,-279,-102,-96,.186)
    slab(-294,-290,-96,-80,.184)
    slab(-294,-290,-69,-52,.18)
    slab(-297.98,-294,-56,-52,.18)
    for k in range(1,8):
        trim.box("基石",21-k*4.62,-5.5,.056,22.9,.19,.198)
    for x in (-9,9):
        for y in (-12,1):
            body.post("基石",x,y,2.2,.19,.52,24)
            trim.post("草坪",x,y,1.98,.52,.55,24)
            _shade_tree(trim,x,y,.55,1.64)
    for r,c,h in [(4.6,"青石",.21),(4.35,"米白",.22),(4.12,"花岗岩",.23),(1,"基石",.24)]:
        trim.post(c,0,-6,r,.19,h,48)
    body,trim = group("南门校道",(-325,-193),72,142)
    slab(-328.5,-321.5,-263,-124,.14,"路面")
    slab(-345,-328.5,-152.5,-145.5,.14,"路面")
    slab(-357.5,-352.5,-133,-119,.149,"路面")
    slab(-321.5,-286,-152,-146,.18)
    for s in (-1,1):
        trim.box("米白",3.22*s,-.5,.21,139,.14,.157)
    for i in range(22):
        trim.box("白线",0,65-i*6,.11,2.8,.14,.156)
    for y in (35,-20):
        for j in range(-3,4):
            trim.box("白线",j*.78,y,.36,3,.14,.166)
    for x,y in [(-339,-139),(-338,-156),(-366,-159),(-370,-145),(-352,-222),
                (-362,-231),(-338,-220),(-338,-232),(-314,-230),(-314,-241),(-307,-258)]:
        body.post("基石",x+325,y+193,1.33,-1.45,.26)
        trim.post("草坪",x+325,y+193,1.19,.26,.3)
        _shade_tree(trim,x+325,y+193,.3,1.46)

    body,trim = group("学堂南园步道",(-243,-246),120,72)
    slab(-321.5,-255,-216,-212,.184)
    slab(-238,-234,-278,-235,.18)
    slab(-289,-176,-279.6,-278,.185)


def _south_bank(group,survey):
    survey.sites["junior_academy"] = (-204,-250)
    _teaching_cluster(group,survey,22,survey.sites["junior_academy"],56,56,.247)
    center = survey.site(19,(-296,-182,-296,-182))
    _teaching_cluster(group,survey,19,center,50,56,.247)
    _new_academy(group,survey)
    _shoreline(group)
    _cross_bridge(group,survey)
    _promenade(group,-246,-226)
    _art_quarter(group)
    _garden(group,survey)
    _bank_paths(group)


def _verify_lanxi(scene,dg,survey,terrain):
    # 逐基础底点测埋深；另查不同楼栋、跨廊与端楼之间的实体穿插。
    names = survey.info["geometry"]["o11_structures"]
    depths, above = [], {}
    for name in names:
        base = scene.objects[name]
        for v in base.data.vertices:
            if v.co.z < -.6:
                ground = _height(terrain,v.co.xy)
                if ground is None or ground-v.co.z < 1.2:
                    raise RuntimeError(f"{name} 基底越界或埋深不足 {v.co}")
                depths.append(ground-v.co.z)
        if not name.startswith(("O6 · 初中学堂","O6 · 高一学堂","O6 · 高二学堂","O6 · 新综合楼")):
            continue
        for obj in (base,scene.objects.get(name+" · 细部")):
            if obj is None:
                continue
            mesh = obj.data
            mesh.calc_loop_triangles()
            pts = [v.co for v in mesh.vertices]
            # 铺装与柱础共用接缝，取高于基座的构件检验檐口、栏板与连廊。
            faces = [tuple(t.vertices) for t in mesh.loop_triangles
                     if max(pts[i].z for i in t.vertices) > .48]
            if faces:
                above[obj] = BVHTree.FromPolygons(pts,faces,all_triangles=True)
    for i,(a,tree) in enumerate(above.items()):
        for b,other in list(above.items())[:i]:
            if a.name.removesuffix(" · 细部") != b.name.removesuffix(" · 细部") and tree.overlap(other):
                raise RuntimeError(f"学堂上部穿模 {a.name} {b.name}")
    print(f"[O11] {len(depths)} 个基础采样点，最浅 {min(depths):.3f} m，三学堂跨栋无穿插")

    def surface(*names):
        return _surface([scene.objects["O6 · "+name] for name in names],dg)
    for i,expected in [(29,(-148.96,-94)),(45,(-331,-54))]:
        if math.dist(survey.sites[i],expected)>.02:
            raise RuntimeError(f"蓝图北侧锚点偏移 {i}")
    water = surface("兰溪湖")
    for name in ("艺术馆陆地广场","艺术馆银白展馆","艺术馆方形附楼","滨水大道与桥头广场",
                 "高一学堂","初中学堂","桥头圆形树坛广场","跨湾人行石桥"):
        if water.overlap(surface(name)):
            raise RuntimeError(f"兰溪湖与{name}相交")
    plaza = surface("艺术馆陆地广场")
    for x,y in [(-152,-166),(-141,-169),(-158,-184),(-161,-156),(-158,-131)]:
        if _height(water,(x,y)) is not None or _height(plaza,(x,y)) is None:
            raise RuntimeError(f"剧场基座或沿路广场缺少实地 {(x,y)}")
    stone = surface("跨湾人行石桥","艺术馆陆地广场","初中学堂")
    for y in (-225,-224,-223):
        heights = [_height(stone,(-176.49+i/10,y)) for i in range(130)]
        if None in heights or any(abs(a-b)>.17 for a,b in pairwise(heights)):
            raise RuntimeError(f"石桥两端接驳失败 {y}")
    print("[O11] 湖陆分界、剧场基座及跨湾石桥三条断面通过")
    bridge = surface("状元桥")
    land = surface("滨水大道与桥头广场","桥头圆形树坛广场","兰溪石岸","高一学堂")
    for name,((dx,dy),length) in _ARMS.items():
        for offset in (-1.45,0,1.45):
            prev = None
            for i in range(10*(length+4)+1):
                t = i/10+.013
                p = (_BRIDGE[0]+t*dx-offset*dy,_BRIDGE[1]+t*dy+offset*dx)
                z = _height(bridge,p)
                if t>length+3:
                    z = _height(land,p)
                    if _height(water,p) is not None:
                        raise RuntimeError(f"{name}桥头仍在水中 {p}")
                if z is None or (prev is not None and abs(z-prev)>.1701):
                    raise RuntimeError(f"{name}臂断面异常 {p} {prev} -> {z}")
                prev = z
    survey.info["south_bank"].update(checked_sections=12, step_rise_m=.16, dry_landings=4)
    print("[O11] 四臂中心及两侧共 12 条通行断面通过，末级外实岸 ≥1m")


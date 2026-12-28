# 浏览器实时 3D 开放世界校园漫游（Web Roam）

本目录为基于根目录 `中山纪念中学_漫游版.blend` 扩展的**浏览器实时 3D 校园漫游方案**，支持桌面端与手机触控端在线游览，**不修改原 `.blend` 文件**。

- **在线演示**：https://blog.fffcx.com/project/3d-jizhong/
- **独立项目仓库（含已导出的预构建 Draco GLB 资产）**：https://github.com/Sulflower314/3d-jizhong

## 核心特点

1. **非破坏式导出管线**（`blender_pipeline/`）：
   - 运行期在内存中叠加 2026 实景补景（兰溪湖轮廓、十字状元桥、艺术馆展馆、三座学堂阶梯布局、书香园与红柱水亭、宋庆龄体育馆与小球馆、寿屏山步径与西北山地广场等），绝不回写 `中山纪念中学_漫游版.blend`。
   - **渲染与物理碰撞彻底解耦**：导出 3 个 Draco 压缩渲染分区 GLB + 1 个轻量化纯结构 Trimesh 碰撞包（`campus_collider.glb`）+ 53 地标 `landmarks.json` + 2K 正射小地图。
   - **60 项自动化硬门禁**：`blender_pipeline/qa/verify_web_export.py` 校验源 `.blend` SHA-256、GLB 体积/面数红线、Draco 编码、PBR 材质与全部 53 地标地面射线。
2. **Three.js + Rapier3D 浏览器前端**（`web_app/`）：
   - 支持 1.65 m 人眼步行（Rapier KCC 自动上台阶）、自由轨道鸟瞰、8 关键帧自动巡游。
   - 手机端适配左下虚拟摇杆 + 右半屏自然 FPS 滑屏转向、底部停靠模式栏、53 地标搜索抽屉、实时正射小地图、4 档时辰光照（晨光/正午/晚霞/星夜）、动态水波与明信片截图导出。

## 本地导出与运行

> 本 PR 仅包含源码与脚本，不含大体积 GLB 二进制。先在仓库根目录拉取 `中山纪念中学_漫游版.blend`，再执行以下两步即可本地导出并启动：

```bash
# 1. 使用 Blender 4.5+ 非破坏式导出 Web 双层 GLB 与小地图，并运行 60 项验收
blender --background --factory-startup \
  "中山纪念中学_漫游版.blend" \
  --python-exit-code 1 --python web_roam/blender_pipeline/export_upstream_web.py

python web_roam/blender_pipeline/qa/verify_web_export.py

# 2. 启动前端开发服务器
cd web_roam/web_app
npm install
npm run dev
```

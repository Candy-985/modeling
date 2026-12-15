# 中山纪念中学 · 翠亨校本部

主工程位于上一级目录，可以直接打开。模型已包含网格、程序化材质、相机和光照。使用现成的工程不需要运行脚本。

## 精细版

直接打开 `中山纪念中学_精细版.blend` 可看到逸仙堂彩绘特写。按小键盘 0 进入或退出相机视图。在时间轴点击帧号即可查看下列镜头。右上角场景列表可切换旧址和全校。两个场景共享旧址，修改将同步显示。原桥保留为隐藏底稿。

| 帧 | 场景 01 · 旧址 | 场景 02 · 全校 |
|---|---|---|
| 1 | 旧址建筑群 | 校园鸟瞰 |
| 30 | 牌坊与广场 | 萧友梅艺术馆与十字桥 |
| 60 | 校门瓦当 | 滨湖学堂 |
| 90 | 逸仙堂彩绘和石栏 | 天象馆 |
| 120 | 寿屏堂双层柱廊 | 运动场看台 |
| 150 | 逸仙堂正面 | 北区楼群 |
| 180 | 三重台地 | 栈桥近景 |
| 210 | 沿用上一镜头 | 总平面 |

模型用于展示。脊兽、彩画与石雕纹样为艺术化概括。楼层、座位数量、屋顶设备和植物位置按外观估计。

在本目录运行以下 PowerShell 命令可基于原工程重新生成精细版副本，结果文件名包含时间戳。

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' --background --factory-startup '..\中山纪念中学_翠亨校本部.blend' --python-exit-code 1 --python '.\upgrade_detail.py'
```

`upgrade_detail.py` 按顺序执行屋面、门廊、校舍、运动区、绿化和湖岸等增补脚本。`render_detail.py` 使用 Cycles 渲染时间轴上的静态镜头。预览文件名前的两个数字对应场景和帧号。

## 重新生成

以下命令适用于本机 PowerShell，在本目录执行。脚本仅使用 Blender 内置的 Python 和 Windows 本地字体 STXingkai、STKaiti。后台进程将在本目录生成带时间戳的新文件，保留现有工程。

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' --background --factory-startup --python-exit-code 1 --python '.\model.py'
```

实时版工程另保留了启动时的 Scene。后台重建版只含两个校园场景。实时微调的湖面网格和局部配景可能与重建版略有出入。

## 修改模型

- `model.py`、`roofs.py`、`heritage.py` 定义基础构件、屋面、校门和旧址建筑。
- `garden.py`、`greenery.py`、`memorial.py` 定义台地、庭院、树种和纪念浮雕。
- `grounds.py`、`blocks.py`、`athletics.py` 定义全校布局、新校舍及运动区。
- `park.py`、`grove.py`、`lakeside.py` 定义山径、湖岸、亭台和远景林带。
- `campus.py`、`views.py`、`stage.py`、`finish.py` 用于场景组织、机位、灯光与收尾。

## 资料与范围

根据[中山市文化广电旅游局](https://www.zs.gov.cn/wglj/wlzs/whyc/whyc/content/post_1346305.html)、[孙中山故居纪念馆](https://www.sunyat-sen.org/portal/article/index.html?cid=145&id=25942)、[校内示意图](https://m.zs.bendibao.com/edu/37697.shtm)及[校园航拍](https://zsrbapp.zsnews.cn/upload/20210624/863c7c80be251532168b12b9b6c79592.jpg)制作。参考[牌坊](https://img.pconline.com.cn/images/upload/upc/tx/photoblog/1405/05/c8/33904220_33904220_1399300525671.jpg)和[逸仙堂](https://zsrbapp.zsnews.cn/api-v2/storage/upload/20241112/C30pddjaBsKF2bVzuedfMG8TMvOJkb0lo90aPbWG.jpg)照片估算外观。校名以行楷近似，碑文与浮雕为简化造型。模型用于外观展示，没有建室内，尺寸、高差、现代楼栋、设施数量和道路边界均为估算。

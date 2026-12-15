from pathlib import Path
d=Path(__file__).resolve().parent
f=d/'制作说明.md';s=f.read_text(encoding='utf8')
if '第39秒_修正片段.mp4' not in s:
 s=s.replace('[跳到第 39 秒]', '[观看 8.47 秒片段](./第39秒_修正片段.mp4)　·　[跳到第 39 秒]')
 s=s.replace('离线包包含两条 1080p 影片、导览、地图和说明','离线包包含两条 1080p 影片、修正片段、导览、地图和说明')
 s=s.replace('六个篮架落在场边，车道、步道与链栏绕开场内。','每片球场两端各设一个篮架，校道、步道和护链沿场边布置。')
 f.write_text(s,encoding='utf8')
f=d/'bundle.py';s=f.read_text(encoding='utf8')
if '第39秒_修正片段.mp4' not in s:s=s.replace("'球场方位.jpg','场地修正对比.jpg']","'球场方位.jpg','场地修正对比.jpg','第39秒_修正片段.mp4']")
f.write_text(s,encoding='utf8')
f=d/'deploy.py';s=f.read_text(encoding='utf8')
s=s.replace("'SHA256.txt','第39秒_修正片段.mp4',","'SHA256.txt',")
f.write_text(s,encoding='utf8')


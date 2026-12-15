import subprocess as sp, time,sys
from pathlib import Path
d=Path(__file__).resolve().parent
while not ((d/'晨光全景.jpg').exists() and (d/'hero.log').exists() and b'Blender quit' in (d/'hero.log').read_bytes()[-1200:]):
 time.sleep(3)
sp.run([sys.executable,'-X','utf8',str(d/'panorama.py')],check=True)
sp.run(['node',str(d/'print_map.cjs')],check=True)
print('Panorama ready')

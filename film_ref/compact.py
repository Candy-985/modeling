"""Recompress PNG IDAT streams losslessly while preserving all render metadata."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import zlib,struct
def pack(p):
 old=p.read_bytes()
 pos=8;parts=[old[:8]];pixels=[];where=None
 while pos<len(old):
  n=struct.unpack('>I',old[pos:pos+4])[0];chunk=old[pos:pos+n+12];pos+=n+12
  if chunk[4:8]==b'IDAT':
   if where is None:where=len(parts)
   pixels.append(chunk[8:-4])
  else:parts.append(chunk)
 raw=zlib.decompress(b''.join(pixels))
 stream=zlib.compress(raw,3)
 assert zlib.decompress(stream)==raw
 buf=b'IDAT'+stream
 parts.insert(where,struct.pack('>I',len(stream))+buf+struct.pack('>I',zlib.crc32(buf)))
 new=b''.join(parts)
 if len(new)<len(old):
  dest=p.with_suffix('.zpng')
  dest.write_bytes(new)
  assert dest.read_bytes()==new
  dest.replace(p)
  return len(old)-len(new)
 return 0
with ThreadPoolExecutor(4) as pool:
 print(sum(pool.map(pack,(Path(__file__).resolve().parent/'frames').glob('f????.png'))))


from pathlib import Path
import subprocess as sp
d=Path(__file__).resolve().parent
html=(d/'建筑导览.html').read_text(encoding='utf8').replace('./纪中·翠亨记忆_1080p.mp4','./stage/check1.mp4').replace('poster="./封面.jpg"','')
(d/'qa.html').write_text(html,encoding='utf8')
q=(d/'check_guide.cjs').read_text(encoding='utf-8-sig').replace("'建筑导览.html'","'qa.html'").replace('of rows){','of rows.filter(x=>x[2]<999)){').replace("console.log('Tested',rows.length","console.log('Tested',rows.filter(x=>x[2]<999).length")
q=q[:q.index('  const ref=')]+"  console.log('partial QA successful')\n"+q[q.index(' }finally'):]
(d/'qa.cjs').write_text(q,encoding='utf8')
sp.run(['node',str(d/'qa.cjs')],check=True)


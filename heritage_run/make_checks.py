from pathlib import Path
d=Path(__file__).resolve().parent
v=(d.parent/'campus_run/verify.py').read_text(encoding='utf-8-sig')
v=v.replace('25.1','65.1').replace('753','1953').replace('纪中·全校飞越_','纪中·翠亨记忆_')
v=v.replace(""" assert pcm(file)==pcm(reference)
 print('PCM match')""",""" from scipy.io import wavfile
 fs,ref=wavfile.read(d/'mix.wav')
 a=np.frombuffer(ff(file,'-map','0:a:0','-f','s16le','-'),'<i2').reshape(-1,2)
 assert fs==48000 and len(a)>=len(ref)
 corr=np.corrcoef(a[:len(ref)].ravel(),ref.ravel())[0,1]
 print('full audio correlation',corr)
 assert corr>.97""")
v=v[:v.index(' samples=')]+""" print('joins',[(f,round(delta[f-1],3)) for f in [185,1126,1553]])
 samples=[17,58,135,205,266,380,420,512,552,620,670,718,786,859,929,988,1118,1210,1331,1505,1580,1650,1730,1910]
"""+v[v.index(' cv.imwrite'):]
(d/'verify.py').write_text(v,encoding='utf8')
g=(d.parent/'campus_run/check_guide.cjs').read_text(encoding='utf-8-sig')
g=g.replace('81 处','98 处').replace('length,81','length,98').replace('25.1','65.1').replace('>14.3','>24')
g=g.replace("await page.getByRole('button',{name:new RegExp('^'+n+' ')}).first().click()", """await page.locator('#list button[data-name="'+n+'"]').click()""").replace("await page.getByRole('button',{name:/^状元桥 /}).click()", """await page.locator('#list button[data-name="状元桥"]').click()""")
g=g.replace("if(n==='状元桥'||n==='校园牌坊')", "if(['状元桥','校园牌坊','校训碑','纪中人'].includes(n))")
g=g.replace("assert.deepStrictEqual(errors,[])", """await page.setViewportSize({width:1360,height:830})
  await page.goto(pathToFileURL(path.join(__dirname,'校园地图.html')).href+'#21')
  await page.waitForSelector('#detail a[href*=html]')
  assert((await page.locator('#detail h2').textContent())==='状元桥')
  await page.screenshot({path:path.join(output,'allmap.jpg'),quality:85})
  const ref=await page.locator('#detail a[href*=html]').evaluate(a=>a.href)
  await page.goto(ref)
  await page.waitForFunction(()=>!document.getElementById('dot').hidden)
  assert((await page.locator('#label').textContent())==='状元桥')
  for(const n of ['纪中人','校训碑','校园牌坊','状元桥']){
   await page.locator('#shortcuts').getByText(n,{exact:true}).click()
   await page.waitForFunction(n=>document.getElementById('label').textContent===n&&!document.getElementById('dot').hidden,n)
  }
  console.log('Direct links verified')
  assert.deepStrictEqual(errors,[])""")
(d/'check_guide.cjs').write_text(g,encoding='utf8')


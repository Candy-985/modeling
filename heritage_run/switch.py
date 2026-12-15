from pathlib import Path
d=Path(__file__).parent
f=d/'建筑导览.html'
a=f.read_text(encoding='utf8')
if 'id="audioMode"' not in a:
 a=a.replace('<div class="tools"><button id="play">','''<div class="tools"><select id="audioMode" aria-label="切换配乐"><option value="ref">参考配乐</option><option value="orig">原创配乐</option></select><button id="play">''')
 a=a.replace('</style>','''#audioMode{cursor:pointer;border:1px solid #365054;color:#f4d599;background:#10282e;padding:9px 3px;border-radius:6px;font:14px "Microsoft YaHei",sans-serif}
@media(max-width:910px){#audioMode{font-size:13px;padding:7px 3px}.tools{flex-wrap:wrap}}@media(max-width:420px){.nav .tools{gap:4px}.tools button{padding:7px 6px}}
</style>''')
 a=a.replace("film.onloadedmetadata=()=>{el('alert').hidden=true;if(pending)locate(pending)};", """let resume=null;
const sources={ref:'./纪中·翠亨记忆_1080p.mp4',orig:'./纪中·翠亨晨钟_原创配乐版.mp4'};
el('audioMode').onchange=()=>{
 resume=resume||{now:film.currentTime,rate:film.playbackRate,play:!film.paused};
 if(active)pending=active;
 film.pause();dot.hidden=true;film.src=sources[el('audioMode').value];film.load()
};
film.onloadedmetadata=()=>{
 el('alert').hidden=true;
 if(resume){
  const back=resume;resume=null;film.playbackRate=back.rate;
  if(pending)locate(pending);
  else{film.currentTime=back.now;if(back.play)film.play().catch(promptError)}
 }else if(pending)locate(pending)
};""")
 a=a.replace('请将本页与「纪中·翠亨记忆_1080p.mp4」放在同一文件夹，再刷新页面。','请将本页与对应的 1080p 影片放在同一文件夹，再刷新页面或切换配乐。')
 f.write_text(a,encoding='utf8')
p=d/'check_guide.cjs';a=p.read_text(encoding='utf-8-sig')
if 'Switch to original' not in a:
 a=a.replace("console.log('Direct links verified')","""console.log('Direct links verified')
  await page.locator('#audioMode').selectOption('orig')
  await page.waitForFunction(()=>{const v=document.getElementById('film');return !v.seeking&&v.readyState>=2&&decodeURIComponent(v.currentSrc).includes('翠亨晨钟')&&!document.getElementById('dot').hidden&&Math.floor(v.currentTime*30)===718})
  console.log('Switch to original score verified')
  await page.locator('#play').click()
  await page.waitForFunction(()=>document.getElementById('film').currentTime>24.1)
  await page.locator('#audioMode').selectOption('ref')
  await page.waitForFunction(()=>{const v=document.getElementById('film');return !v.seeking&&v.readyState>=2&&!v.paused&&decodeURIComponent(v.currentSrc).includes('翠亨记忆')&&v.currentTime>24.2})
  console.log('Switch to reference score verified')""")
 p.write_text(a,encoding='utf8')
p=d/'制作说明.md';a=p.read_text(encoding='utf-8-sig');a=a.replace('导览读取同目录的参考配乐版。','导览可在同目录的两个 1080p 版本间切换配乐。')
p.write_text(a,encoding='utf-8-sig')


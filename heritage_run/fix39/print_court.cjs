const {chromium}=require(process.env.LOCALAPPDATA+'/npm-cache/_npx/dea9475797100b20/node_modules/playwright-core')
const {pathToFileURL}=require('url'), fs=require('fs'),path=require('path')
const pagefile=path.join(__dirname,'court.html')
const markers=[
 ['红绿篮球场',670,655,256,631,1],
 ['天象馆',840,1230,432,1256],
 ['纪中人',1068,728,1230,936],
 ['校训碑',1219,508,1296,188],
 ['皓东堂',1440,508,1580,310],
 ['校园牌坊',1720,620,1890,836],
 ['银色雕塑',1080,405,945,180]]
function marker([name,x,y,a,b,main]){
 let w=name.length*37+68,xe=a+(x<a?-w/2:w/2),t=main?'#ffd18b':'#fff4d9'
 let bend=Math.min(Math.abs(b-y),Math.abs(x-xe)*.75),xm=x+Math.sign(a-x)*bend;
 let s='M'+x+' '+y+' L'+xm+' '+b+' H'+xe;
 return `<g><path d="${s}" fill="none" stroke="#0c2124" stroke-opacity=".7" stroke-width="8"/><path d="${s}" stroke="${t}" stroke-width="3.4" fill="none"/>
 <circle cx="${x}" cy="${y}" r="15" stroke="${t}" stroke-width="3.5" fill="#0e2528"/><circle cx="${x}" cy="${y}" r="6" fill="${t}"/>
 <rect x="${a-w/2}" y="${b-37}" rx="8" width="${w}" height="74" fill="${main?t:'#09262a'}" stroke="${t}" stroke-width="1.7"/><text x="${a}" y="${b+13}" font-size="36" font-weight="600" text-anchor="middle" fill="${main?'#09262a':t}">${name}</text></g>`
}
fs.writeFileSync(pagefile,`<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>
body{margin:0;color:#fff8e7;font-family:'Microsoft YaHei',sans-serif;background:#09252b}
main{width:2120px;}header{display:flex;height:148px;align-items:center;justify-content:space-between;padding:0 72px}header b{font-size:56px;letter-spacing:3px;font-family:SimSun,serif}header em{color:#f5ce90;font-size:33px;font-style:normal;letter-spacing:4px}section{position:relative;width:2120px;height:1480px}img,svg{width:100%;height:100%;position:absolute;inset:0}footer{display:flex;align-items:center;justify-content:space-between;padding:0 72px;height:108px;font-size:30px;color:#d5e5de}footer span{font-size:27px;color:#d7bc8f}</style>
<main><header><b>红绿篮球场与周边地标</b><em>中山纪念中学　/　翠亨校本部　　00:39</em></header>
<section><img src="./球场俯视.jpg"><svg viewBox="0 0 2120 1480">${markers.map(marker).join('')}</svg></section>
<footer>三片球场斜向并排，校道从球场与校训碑之间绕过。<span>三维模型俯视图　·　位置与比例按影像估算</span></footer></main></html>`)
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-gpu']})
 try{
 const p=await browser.newPage({viewport:{width:2120,height:1736}})
 await p.goto(pathToFileURL(pagefile).href)
 await p.evaluate(()=>document.images[0].decode());await p.evaluate(()=>document.fonts.ready)
 await p.locator('main').screenshot({path:path.join(__dirname,'球场方位.jpg'),quality:96})
 console.log('map ready')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})


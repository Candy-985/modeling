const {chromium}=require(process.env.LOCALAPPDATA+'/npm-cache/_npx/dea9475797100b20/node_modules/playwright-core')
const path=require('path'),fs=require('fs')
const out=path.resolve(__dirname,'../output/playwright')
const target=process.argv[2]||'earth'
const url={all:'https://earth.google.com/web/@22.44707,113.51702,16a,1810d,35y,312h,0t,0r',axis:'https://earth.google.com/web/@22.44718,113.51933,14a,395d,35y,312h,0t,0r',earth:'https://earth.google.com/web/@22.44712,113.51689,18a,1490d,35y,0h,0t,0r', satellite:'https://www.google.com/maps/@22.44705,113.51698,1440m/data=!3m1!1e3', gate:'https://earth.google.com/web/@22.44715,113.51924,12a,340d,35y,0h,0t,0r'}
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--enable-unsafe-swiftshader']})
 try{
 const pg=await browser.newPage({viewport:{width:1710,height:1290},locale:'zh-CN'})
 pg.setDefaultTimeout(8000)
 try{await pg.goto(url[target],{waitUntil:"domcontentloaded",timeout:38000})}catch(e){console.log(e.message)}
 for(let i=0;i<4;i++){
 await pg.waitForTimeout([4000,8500,9200,12500][i])
 if(i===2){await pg.mouse.click(1059,415);await pg.waitForTimeout(900)}
 const tree=await pg.locator('body').ariaSnapshot({timeout:5000}).catch(e=>String(e))
 console.log(i,pg.url(),await pg.title(),tree.slice(0,330))
 fs.writeFileSync(path.join(out,target+i+'.yaml'),tree)
 await pg.screenshot({path:path.join(out,target+i+'.jpg'),quality:94,timeout:18000})
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})



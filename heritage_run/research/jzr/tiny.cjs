const {chromium}=require(process.env.LOCALAPPDATA+'/npm-cache/_npx/dea9475797100b20/node_modules/playwright-core')
const p=require('path')
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true})
 try{
 const pg=await browser.newPage({viewport:{width:2560,height:1706}})
 pg.setDefaultTimeout(8000)
 for (let [i,src] of Object.entries(process.argv.slice(2))){
 try{
 let x=await pg.goto(src,{waitUntil:"domcontentloaded",timeout:12000})
 console.log(x.status(),src,await pg.title())
 await pg.locator('img').evaluate(n=>{n.style.transformOrigin='top left';n.style.transform='translate(-7220px,-3240px) scale(5)'}); await pg.waitForTimeout(500)
 await pg.screenshot({clip:{x:0,y:0,width:1550,height:320},path:p.join(__dirname,'tiny'+i+'.jpg'),quality:95})
 }catch(e){console.log(e.message)}
 }
 }finally{await browser.close()}
})()



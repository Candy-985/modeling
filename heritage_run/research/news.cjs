const {chromium}=require(process.env.LOCALAPPDATA+'/npm-cache/_npx/dea9475797100b20/node_modules/playwright-core')
const p=require('path')
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true})
 try{
 const pg=await browser.newPage({viewport:{width:1050,height:850}})
 pg.setDefaultTimeout(8000)
 for (let [i,src] of Object.entries(process.argv.slice(2))){
 try{
 let x=await pg.goto(src,{waitUntil:"domcontentloaded",timeout:12000})
 console.log(x.status(),src,await pg.title())
 await pg.waitForTimeout(700)
 await pg.screenshot({path:p.join(__dirname,'new'+i+'.jpg'),quality:95})
 }catch(e){console.log(e.message)}
 }
 }finally{await browser.close()}
})()


const {chromium}=require(process.env.LOCALAPPDATA+'/npm-cache/_npx/dea9475797100b20/node_modules/playwright-core')
const {pathToFileURL}=require('url'),fs=require('fs'),path=require('path'),assert=require('assert')
const folder=path.resolve(__dirname,process.argv[2]||'../../纪中成片')
;(async()=>{
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--disable-gpu']})
try{
 const url=pathToFileURL(path.join(folder,'建筑导览.html')).href
 const page=await browser.newPage({viewport:{width:1340,height:820}})
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.setDefaultTimeout(8000)
 await page.goto(url+'#'+encodeURIComponent('红绿篮球场'))
 const correct=()=>page.waitForFunction(()=>{
 const v=document.getElementById('film')
 return !v.seeking&&v.readyState>1&&v.paused&&Math.floor(v.currentTime*30)===1170&&!document.getElementById('dot').hidden&&document.getElementById('label').textContent==='红绿篮球场'
 })
 await correct()
 assert((await page.locator('#note').textContent()).includes('三片'))
 let loc=await page.locator('#dot').evaluate(e=>[parseFloat(e.style.left),parseFloat(e.style.top)])
 assert(Math.abs(loc[0]-38.262)<.01&&Math.abs(loc[1]-38.344)<.01)
 await page.screenshot({path:path.join(__dirname,'published.jpg'),quality:88})
 await page.getByRole('searchbox').fill('操场')
 await page.locator('#list button[data-name="红绿篮球场"]').click()
 await correct()
 await page.locator('#audioMode').selectOption('orig')
 await page.waitForFunction(()=>decodeURIComponent(document.querySelector('video').currentSrc).includes('翠亨晨钟'))
 await correct()
 const newPage=page.waitForEvent('popup')
 await page.getByRole('link',{name:/球场俯视图/}).click()
 const pic=await newPage
 await pic.waitForLoadState()
 await pic.waitForFunction(()=>document.images.length===1&&document.images[0].naturalWidth===2120)
 await pic.close()
 await page.setViewportSize({width:390,height:830})
 await page.locator('#shortcuts').getByText('纪中人',{exact:true}).click()
 await page.waitForFunction(()=>Math.floor(document.querySelector('video').currentTime*30)===1210)
 await page.locator('#shortcuts').getByText('红绿篮球场',{exact:true}).click()
 await correct()
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
 await page.screenshot({path:path.join(__dirname,'court_mobile.jpg'),quality:88})
 assert.deepStrictEqual(errors,[])
 console.log('39s anchor, correct dot, keyword, two scores, overview link, mobile passed')
} finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})


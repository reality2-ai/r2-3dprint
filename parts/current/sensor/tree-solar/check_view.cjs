const {chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH,args:['--no-sandbox','--enable-unsafe-swiftshader']});
 const page=await browser.newPage({viewport:{width:1350,height:900}}),errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 page.setDefaultTimeout(120000);
 await page.goto('file://'+__dirname+'/Tree-solar.html',{waitUntil:'domcontentloaded',timeout:120000});
 await page.waitForSelector('body[data-ready="true"]',{state:'attached'});
 async function select(id,index){
  const button=page.locator('#'+id+' button').nth(index);await button.click();
  if(await button.getAttribute('aria-pressed')!=='true')throw Error(id+' selection');
 }
 for(let board=0;board<2;board++){
  await select('board',board);
  for(let panel=0;panel<2;panel++){
   await select('panel',panel);
   for(let direction=0;direction<3;direction++){
    await select('direction',direction);
    for(let angle=0;angle<3;angle++){
     await select('angle',angle);
     if(!(await page.locator('#recipe').textContent()).includes('H2S plates'))throw Error('plate selection');
    }
   }
  }
 }
 await page.locator('#board button').nth(1).click();await page.locator('#panel button').nth(0).click();
 await page.locator('#direction button').nth(1).click();await page.locator('#angle button').nth(1).click();
 await page.locator('#reset').click();
 await page.screenshot({path:__dirname+'/dovetail-mounted.png'});
 await page.locator('#view button').nth(2).click();await page.locator('#reset').click();
 await page.screenshot({path:__dirname+'/dovetail-uprights.png'});
 for(const view of [1,3,4,5,0])await page.locator('#view button').nth(view).click();
 if(errors.length)throw Error(errors.join('\n'));
 await browser.close();console.log('36 case/panel/tilt selections and all views passed');
})();

'use strict';
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const hash=x=>require('node:crypto').createHash('sha256').update(x).digest('hex');
// 设计负责人首屏观察，其他场景另由操作记录验证。
module.exports=async({p,fresh,width,check,mark})=>{
    const root=path.join(os.tmpdir(),'aoe13-views-'+process.pid);
    fs.mkdirSync(root,{recursive:true});
    for(const page of (process.env.AOE_PREVIEW||'M01 M04 M06 M07 W01 W02 W03 K01 K02 K04 B01 B02 B03 B04').split(' ')){
        await fresh(page);
        await p.evaluate(()=>document.fonts.ready);
        const main=p.locator('#main');
        const head=(await main.innerText()).replace(/\s+/g,' ').slice(0,100);
        await mark('AC103',page+' 首屏',head);
        const image=await p.screenshot({animations:'disabled',path:path.join(root,page+'-'+width+'.png')});
        await check('AC103',page+' '+hash(image),await main.isVisible()&&head.length>0,true);
    }
    if(!process.env.AOE_PREVIEW){
        await fresh('M04');
        await p.locator('.m-spots button[data-id=F]').click();
        await p.locator('#m-event').selectOption('E08.arrive');
        await p.evaluate(()=>window.scrollTo({top:0,behavior:'instant'}));
        await p.waitForFunction(()=>scrollY===0);
        await p.evaluate(()=>document.fonts.ready);
        await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))));
        await mark('AC103','到场时的首屏可用高度',await p.getByRole('button',{name:'核对条件',exact:true}).evaluate(el=>{
           const r=el.getBoundingClientRect(),nav=document.querySelector('nav.bottom');
           const edge=nav&&getComputedStyle(nav).position==='fixed'?nav.getBoundingClientRect().top:innerHeight;
           return [scrollY,r.top,r.bottom,edge,r.bottom<=edge];
        }));
        const choice=await p.locator('.m-spots [aria-pressed=true]').getAttribute('data-id');
        const values=await p.locator('.m-inspect .m-data > div dd').allInnerTexts();
        const image=await p.screenshot({animations:'disabled',path:path.join(root,'M04arrival-'+width+'.png')});
        await check('AC103','M04 实到与两种时间差 '+hash(image),[choice,...values.slice(0,3).map(t=>t.trim().replace(/\s+/g,' '))],['F','26:22 · arrived','26:00 · 晚 22 秒','26:10 · 晚 12 秒']);
    }
    console.log('Gallery',root);
};

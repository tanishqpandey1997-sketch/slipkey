// node test/page.mjs <port> <w> <h> [m]: walks the page, tries the demo, saves screenshots to test/out
import {launch,sleep} from './browser.mjs';import fs from 'fs';
const [,,port,w,h,m]=process.argv,O=new URL('./out/',import.meta.url).pathname;fs.mkdirSync(O,{recursive:true});
const b=await launch(+port),p=await b.page(+w,+h,!!m);await p.send('Page.navigate',{url:process.env.SITE||'http://127.0.0.1:5600/'});await sleep(1800);await p.ev('document.fonts.ready.then(()=>1)');
const s=n=>p.shot(O+w+'-'+n+'.png'),R={};
R.wide=await p.ev('document.documentElement.scrollWidth-'+w);R.film=await p.ev(`(()=>{const v=document.querySelector('.film');return [v.readyState,v.paused,v.currentSrc]})()`);await s('0hero');
for(const [n,q] of [['0layers','.layers'],['0split','.split'],['1proof','.proof'],['2trio','.trio'],['4use','.use'],['5limits','.limits'],['6foot','footer']]){await p.ev(`document.documentElement.style.scrollBehavior='auto';document.querySelector('${q}').scrollIntoView();1`);await sleep(500);await s(n)}
await p.ev(`document.querySelector('.try').scrollIntoView();1`);const key=d=>p.ev(`[...document.querySelectorAll('.pad button')].find(b=>b.textContent==='${d}').click();1`),type=async c=>{for(const d of c){await key(d);await sleep(90)}await sleep(500)},st=()=>p.ev(`[num.textContent,say.textContent,document.querySelectorAll('.cam circle').length].join(' | ')`);
await type('1568');R.veil=await st();await p.ev('again.click();1');await sleep(800);await type('1568');R.again=await st();await s('3demo');
await p.ev('again.click();1');await type('1158');R.repeat=await st();await p.ev(`document.querySelector('[data-mode=fixed]').click();1`);await sleep(700);await type('1568');R.fixed=await st();if(+w<1081)await p.ev(`document.querySelector('.out').scrollIntoView();1`);await sleep(300);await s('3fixed');
await p.ev(`document.querySelectorAll('.set button')[0].click();1`);R.set=await p.ev(`document.querySelector('.set-say').textContent`);R.small=await p.ev(`[...document.querySelectorAll('button,.btn')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<40).map(e=>e.textContent)`);R.errs=p.errs;console.log(JSON.stringify(R,null,1));b.close();process.exit()

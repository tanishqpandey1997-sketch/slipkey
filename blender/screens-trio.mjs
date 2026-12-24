// brighter lock screens for the three-phones picture: solid yellow taps, clearer keys
import {launch,sleep} from '../test/browser.mjs';
const b=await launch(9477),p=await b.page(1200,2564);await p.send('Page.navigate',{url:'file://'+process.cwd()+'/screen.html'});await sleep(1500);await p.ev('document.fonts.ready.then(()=>1)');
await p.ev(`(()=>{const s=document.createElement('style');s.textContent="body{background:linear-gradient(#0a2a8c,#0d3fc4 55%,#1a62ee)}.k{background:rgba(255,255,255,.2);font-weight:500;font-size:124px}.k.on{background:#ffb110;color:#111;font-weight:700}.t{font-weight:600;font-size:70px}.f{opacity:1}";document.head.append(s)})();1`);
for(let i=0;i<3;i++){await p.ev(`set(${i},0,4);[0,4,5,7].forEach(c=>[...document.querySelectorAll('.k')].find(k=>k.textContent==L[${i}][c]).classList.add('on'));1`);await p.shot(`screens/t${i}.png`)}
console.log(p.errs);b.close();process.exit()

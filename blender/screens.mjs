import {launch,sleep} from '../test/browser.mjs';
const b=await launch(9471),p=await b.page(1200,2564);await p.send('Page.navigate',{url:'file://'+process.cwd()+'/screen.html'});await sleep(1500);await p.ev('document.fonts.ready.then(()=>1)');
for(let i=0;i<3;i++){await p.ev(`set(${i},0,0);1`);await p.shot(`screens/l${i}.png`);console.log(i,await p.ev(`set(${i},1,4)`));await p.shot(`screens/r${i}.png`)}
if(process.argv[2]==='anim')for(let f=0;f<144;f++){await p.ev(`set(${f/48},0,0);1`);await p.shot(`screens/a${String(f).padStart(4,'0')}.png`)}
console.log(p.errs);b.close();process.exit()

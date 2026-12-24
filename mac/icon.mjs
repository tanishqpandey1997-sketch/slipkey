// node icon.mjs <out dir>: draws the Mac icon at every size
import {launch,sleep} from '../test/browser.mjs';import fs from 'fs';const O=process.argv[2],b=await launch(9551),p=await b.page(1024,1024);
const mark=fs.readFileSync(new URL('../brand/app-icon.svg',import.meta.url),'utf8');
await p.send('Page.navigate',{url:'data:text/html,'+encodeURIComponent(`<style>body{margin:0;background:transparent}div{position:absolute;inset:100px;border-radius:185px;overflow:hidden;box-shadow:0 12px 26px rgba(0,0,0,.28);display:grid;place-items:center}svg{width:824px;height:824px}</style><div>${mark}</div>`)});await sleep(700);await p.send('Emulation.setDefaultBackgroundColorOverride',{color:{r:0,g:0,b:0,a:0}});await p.shot(O+'/icon.png');b.close();process.exit()

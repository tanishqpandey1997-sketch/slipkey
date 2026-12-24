(()=>{const $=q=>document.querySelector(q),$$=q=>[...document.querySelectorAll(q)];
/* films: wide or tall, pausable, still if the visitor prefers less motion */
const vs=$$('.film'),tall=matchMedia('(max-width:860px),(max-aspect-ratio:1/1)'),pb=$('.pause');let want=!matchMedia('(prefers-reduced-motion:reduce)').matches;
const label=()=>{pb.textContent=want?'Pause':'Play';pb.setAttribute('aria-label',want?'Pause the films':'Play the films')},go=v=>v.play().catch(()=>{});
const load=v=>{const n=v.dataset.n+(tall.matches?'-tall':'');v.poster='img/'+n+'.jpg?v=2';v.src='img/'+n+'.mp4?v=2';v.ready=1};
const io=new IntersectionObserver(es=>es.forEach(e=>{const v=e.target;v.seen=e.isIntersecting;if(v.seen){if(!v.ready)load(v);if(want)go(v)}else v.pause()}),{rootMargin:'200px'});vs.forEach(v=>io.observe(v));
tall.addEventListener('change',()=>vs.forEach(v=>{if(v.ready){load(v);if(want&&v.seen)go(v)}}));label();pb.onclick=()=>{want=!want;vs.forEach(v=>want?v.seen&&go(v):v.pause());label()};
const nav=$('.nav'),bar=()=>nav.classList.toggle('on',scrollY>innerHeight*.8);addEventListener('scroll',bar,{passive:true});bar();
/* pictures lower down wait until the page is ready, then all load, so nobody scrolls into a gap */
const soon=()=>$$('img[loading=lazy]').forEach(i=>i.loading='eager');document.readyState==='complete'?soon():addEventListener('load',soon);setTimeout(soon,2500);
/* the lock screen */
const pad=$('.pad'),svg=$('.cam svg'),num=$('#num'),say=$('#say'),again=$('#again'),dots=$$('.dots i');
const at=c=>c===9?[150,350]:[50+c%3*100,50+Math.floor(c/3)*100],PLAIN=[1,2,3,4,5,6,7,8,9,0];
let mode='veil',lay=PLAIN,taps=[],old=null,busy=false,tries=0;
const keys=PLAIN.map(d=>{const b=document.createElement('button');b.type='button';b.textContent=d;b.onclick=()=>tap(d);pad.append(b);return b});
const rnd=n=>{const a=new Uint32Array(1),m=4294967296-4294967296%n;do crypto.getRandomValues(a);while(a[0]>=m);return a[0]%n};
const mix=()=>{const a=[...PLAIN];for(let i=9;i;i--){const j=rnd(i+1);[a[i],a[j]]=[a[j],a[i]]}return a};
function place(){keys.forEach((b,k)=>{const[x,y]=at(lay.indexOf(PLAIN[k]));b.style.transform=`translate(${x}px,${y}px)`});[...keys].sort((a,b)=>lay.indexOf(+a.textContent)-lay.indexOf(+b.textContent)).forEach((b,i)=>b.tabIndex=0)}
function path(t,cls){if(!t.length)return'';const seen={};return`<g class="${cls}"><polyline points="${t.map(c=>at(c).join()).join(' ')}"/>${t.map((c,i)=>{const[x,y]=at(c),n=seen[c]=(seen[c]||0)+1;return`<circle cx="${x+(n-1)*16}" cy="${y}" r="21"/>`+(cls?'':`<text x="${x+(n-1)*16}" y="${y}">${i+1}</text>`)}).join('')}</g>`}
function draw(){dots.forEach((d,i)=>d.classList.toggle('on',i<taps.length));svg.innerHTML=(old?path(old,'old'):'')+path(taps.map(t=>t.c),'')}
function start(){taps=[];busy=false;again.hidden=true;num.className='num';num.textContent='0 of 4';lay=mode==='veil'?mix():PLAIN;place();draw()}
function tap(d){if(busy)return;const c=lay.indexOf(d);taps.push({d,c});const b=keys[PLAIN.indexOf(d)];b.classList.add('hit');setTimeout(()=>b.classList.remove('hit'),60);draw();num.textContent=taps.length+' of 4';if(taps.length===4){busy=true;setTimeout(end,350)}}
function end(){tries++;const u=new Set(taps.map(t=>t.c)).size;let n=1;for(let i=0;i<u;i++)n*=10-i;
 if(mode==='fixed'){num.textContent=taps.map(t=>t.d).join('');num.className='num bad';say.textContent='The keys never move, so four places are four numbers. The camera has your code.'}
 else{num.textContent=n.toLocaleString('en-US');num.className='num good';say.textContent=(u<4?'codes fit those places. A repeated number narrows it down, but not to yours.':'codes fit those four places. The camera can’t tell which one is yours.')+(old?'':' Now type the same code again.')}
 again.hidden=false;again.focus({preventScroll:true})}
again.onclick=()=>{old=taps.map(t=>t.c);start();say.textContent=mode==='veil'?'The keys moved. Type the same code and watch the camera’s side. White is your last try.':'Same keys, same places. White is your last try.'};
$('.del').onclick=()=>{if(!busy&&taps.length){taps.pop();draw();num.textContent=taps.length+' of 4'}};
$$('[data-mode]').forEach(b=>b.onclick=()=>{mode=b.dataset.mode;$$('[data-mode]').forEach(x=>x.setAttribute('aria-pressed',x===b));old=null;start();say.textContent='Tap any four numbers. Don’t use your real code.'});
start();
/* when to move the keys */
const rs=$$('.set button'),pick=b=>{rs.forEach(x=>{x.setAttribute('aria-checked',x===b);x.tabIndex=x===b?0:-1});$('.set-say').textContent=b.dataset.s};
rs.forEach((b,i)=>{b.tabIndex=i===1?0:-1;b.onclick=()=>pick(b);b.onkeydown=e=>{const s={ArrowDown:1,ArrowRight:1,ArrowUp:-1,ArrowLeft:-1}[e.key];if(s){e.preventDefault();const n=rs[(i+s+3)%3];pick(n);n.focus()}}});
})();

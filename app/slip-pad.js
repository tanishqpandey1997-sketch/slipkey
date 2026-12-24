/* <slip-pad length="4"> : a number pad whose keys move after every code.
   Attributes: length, fixed (keys stay put), label.  Events: "tap" {count}, "code" {code, places, ms}.
   Works in any page: <script src="slip-pad.js"></script><slip-pad></slip-pad>  MIT */
(()=>{const css=new CSSStyleSheet();css.replaceSync(`:host{display:block;width:300px;color:#fff;user-select:none;-webkit-user-select:none;font:400 31px/1 system-ui,sans-serif}
.l{margin:0;text-align:center;font-size:17px;font-weight:500}.d{display:flex;gap:16px;justify-content:center;margin:24px 0 10px;height:12px}.d i{width:12px;height:12px;border-radius:50%;box-shadow:inset 0 0 0 1.5px #fff}.d .on{background:#fff}
.p{position:relative;height:392px}button{font:inherit;color:inherit;border:0;cursor:pointer;touch-action:manipulation}.p button{position:absolute;left:0;top:0;width:76px;height:76px;margin:-38px;border-radius:50%;background:rgba(150,178,255,.17);transition:transform .6s cubic-bezier(.7,0,.2,1),background .2s}.p button:active,.p .h{background:rgba(190,208,255,.6);transition:transform .6s cubic-bezier(.7,0,.2,1),background 0s}
.p .x{background:none;font-size:15px;font-weight:500}button:focus-visible{outline:3px solid #62aef0;outline-offset:3px}@media(prefers-reduced-motion:reduce){.p button{transition:none!important}}`);
const N=[1,2,3,4,5,6,7,8,9,0],at=c=>c===9?[150,342]:[50+c%3*100,48+Math.floor(c/3)*98];
const rnd=n=>{const a=new Uint32Array(1),m=4294967296-4294967296%n;do crypto.getRandomValues(a);while(a[0]>=m);return a[0]%n};
class SlipPad extends HTMLElement{static observedAttributes=['fixed','length','label'];
 constructor(){super();const r=this.attachShadow({mode:'open'});r.adoptedStyleSheets=[css];r.innerHTML='<p class="l"></p><div class="d" aria-hidden="true"></div><div class="p"></div>';this.k=N.map(d=>{const b=document.createElement('button');b.type='button';b.textContent=d;b.onclick=()=>this.tap(d,b);return b});const x=document.createElement('button');x.type='button';x.className='x';x.textContent='Delete';x.style.transform='translate(250px,342px)';x.onclick=()=>{if(!this.busy&&this.v.length){this.v.pop();this.dots()}};this.x=x;this.v=[]}
 connectedCallback(){this.reset()}attributeChangedCallback(){if(this.isConnected)this.reset()}
 get n(){return Math.min(8,Math.max(3,+this.getAttribute('length')||4))}
 reset(){this.v=[];this.busy=false;this.t0=0;this.shadowRoot.querySelector('.l').textContent=this.getAttribute('label')||'Enter passcode';this.o=[...N];if(!this.hasAttribute('fixed'))for(let i=9;i;i--){const j=rnd(i+1);[this.o[i],this.o[j]]=[this.o[j],this.o[i]]}
  const p=this.shadowRoot.querySelector('.p');if(!p.firstChild)p.append(...this.k,this.x);this.k.forEach((b,i)=>{const[x,y]=at(this.o.indexOf(N[i]));b.style.transform=`translate(${x}px,${y}px)`});this.dots()}
 dots(){this.shadowRoot.querySelector('.d').innerHTML=Array.from({length:this.n},(_,i)=>`<i class="${i<this.v.length?'on':''}"></i>`).join('')}
 tap(d,b){if(this.busy)return;if(!this.v.length)this.t0=performance.now();this.v.push({d,c:this.o.indexOf(d)});b.classList.add('h');setTimeout(()=>b.classList.remove('h'),70);this.dots();this.dispatchEvent(new CustomEvent('tap',{detail:{count:this.v.length}}));
  if(this.v.length===this.n){this.busy=true;const e={code:this.v.map(x=>x.d).join(''),places:this.v.map(x=>x.c),ms:performance.now()-this.t0};setTimeout(()=>{this.reset();this.dispatchEvent(new CustomEvent('code',{detail:e}))},280)}}}
customElements.define('slip-pad',SlipPad)})();

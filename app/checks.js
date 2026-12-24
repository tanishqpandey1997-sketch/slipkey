/* The three checks behind Slipkey. No page code here, so they can be tested on their own. */
(root=>{
/* 1. passcodes: patterns people pick, which is what gets tried first */
const TOP=['1234','1111','0000','1212','7777','1004','2000','4444','2222','6969','9999','3333','5555','6666','1122','1313','8888','4321','2001','1010','123456','111111','000000','123123','654321','121212','112233','666666','696969','159753','147258','159357','789456','101010','123321','2580','0852','1379','147852'];
function pin(c){const r=[],n=c.length;if(TOP.includes(c))r.push('It’s on the list of codes people pick most.');
 if(/^(\d)\1+$/.test(c))r.push('It’s one number repeated.');else if(n%2===0&&c.slice(0,n/2)===c.slice(n/2))r.push('The second half repeats the first.');
 const st=[...c].slice(1).map((d,i)=>(+d-+c[i]+10)%10);if(st.every(x=>x===1)||st.every(x=>x===9))r.push('It counts up or down.');
 const dm=(a,b)=>(+a>=1&&+a<=31&&+b>=1&&+b<=12)||(+b>=1&&+b<=31&&+a>=1&&+a<=12);
 if(n===4){if(+c>=1930&&+c<=2030)r.push('It looks like a year.');else if(dm(c.slice(0,2),c.slice(2)))r.push('It could be a date, like a birthday.')}
 if(n===6&&(dm(c.slice(0,2),c.slice(2,4))||((+c.slice(0,4)>=1930&&+c.slice(0,4)<=2030)&&+c.slice(4)<=12&&+c.slice(4)>0)))r.push('It could be a date, like a birthday.');
 if(new Set(c).size===2&&!r.length)r.push('It only uses two numbers.');
 return{ok:!r.length,why:r,total:10**n}}
/* 2. Wi-Fi passwords: can be guessed away from the router, so only length and surprise help */
const COMMON=/pass|wifi|wi-fi|home|admin|welcome|internet|qwerty|asdf|router|guest|family|love|jio|airtel|netgear|tplink|india|sunshine|dragon|iloveyou|letmein|abcd|1234/i,SPEED=2e6;
function wifi(p){const r=[];let bits,phrase=false;const L=p.length,plain=p.toLowerCase().replace(/[@4]/g,'a').replace(/0/g,'o').replace(/[$5]/g,'s').replace(/3/g,'e');if(L<8)return{ok:false,bits:0,secs:0,why:['Wi-Fi passwords need at least 8 characters.']};
 if(/^\d+$/.test(p)){bits=Math.log2(10)*L;r.push(L===10?'It’s ten numbers, like a phone number.':'It’s only numbers.')}
 else{const words=[...new Set(p.toLowerCase().split(/[^a-z]+/).filter(w=>w.length>2))],lone=/^[A-Za-z]+[^A-Za-z]*$/.test(p),left=p;
  if(words.length>=4){bits=words.length*8+left.replace(/[A-Za-z]/g,'').replace(/[-_ .]/g,'').length*3.3;phrase=true;if(bits<50)r.push('Random words are a good idea. Use six or more.')}
  else if(lone){bits=Math.min(L*2.6,18+(L-(words[0]||'').length)*3.3+Math.max(0,(words[0]||'').length-8)*2);r.push('It’s a name or word with a few characters added.')}
  else{const set=(/[a-z]/.test(p)?26:0)+(/[A-Z]/.test(p)?26:0)+(/\d/.test(p)?10:0)+(/[^A-Za-z0-9]/.test(p)?20:0);bits=Math.log2(set)*L*.85}}
 if(!phrase&&(COMMON.test(p)||/pass|admin|welcome/.test(plain))&&bits<70){bits=Math.min(bits,30);r.push('It has a word that’s tried early.')}
 if(/(.)\1{3,}/.test(p)){bits*=.7;r.push('It repeats the same character.')}
 const secs=2**bits/2/SPEED;if(bits<50&&!r.length)r.push('It’s too short for how simple it is.');return{ok:bits>=50,bits,secs,why:r}}
function time(s){if(s<1)return'under a second';const U=[['year',31557600],['month',2629800],['day',86400],['hour',3600],['minute',60],['second',1]];for(const[n,k]of U)if(s>=k){const v=s/k;if(n==='year'&&v>=1e6)return'over a million years';const m=10**Math.max(0,Math.floor(Math.log10(v))-1),q=v>=100?Math.round(v/m)*m:Math.round(v);return'about '+q.toLocaleString('en-US')+' '+n+(q===1?'':'s')}}
/* 4. scripts: what a command would touch. Reads text only, never runs it. 3 = stop, 2 = look first, 1 = note */
const RULES=[
[3,/\b(curl|wget|iwr|irm|invoke-webrequest|invoke-restmethod)\b[^\n;]*\|\s*(sudo\s+(-\S+\s+)*)?([\w./]*\/)?((ba|z|k|da|fi)?sh|python[\d.]*(?!\S*\s+-m\s+json)|node|perl|ruby|php|iex|invoke-expression)(\s|$|["')])|\b(iex|invoke-expression)\b.*(http|download|iwr|irm)|((ba|z)?sh\s+(-c\s+)?|\bsource\s+|(^|\s)\.\s+)["']?(<\(|\$\()\s*(curl|wget)/i,'Runs code straight from the internet','You can’t see what it does first, and it can change later.'],
[3,/\/dev\/(tcp|udp)\/|\bnc(at)?\b[^\n]*\s-\w*[ec]\b|\bsocat\b[^\n]*exec/i,'Gives someone control of this computer','It opens a connection that lets another computer type commands here.'],
[3,/:\(\)\s*\{\s*:\s*\|/,'Freezes the computer','It copies itself until nothing else can run.'],
[3,/find-(generic|internet)-password|dump-keychain|login\.keychain|netsh\s+wlan\s+show\s+profile.*key|wpa_supplicant\.conf|nmcli.*(-s|--show-secrets)|system-connections/i,'Reads saved passwords','This includes Wi-Fi and account passwords kept on the computer.'],
[3,/~?\/?\.ssh\/(id_|\*|config)|id_rsa|id_ed25519|\.aws\/credentials|\.gnupg|\.kube\/config|\.netrc/i,'Opens your private keys','These unlock servers and accounts without a password.'],
[3,/(login data|\/cookies|cookies\.sqlite|key4\.db|logins\.json|\/local state)(["'\s/]|$)|application support\/(google\/chrome|firefox|bravesoftware)/i,'Reads your browser’s saved logins','Copied cookies can sign someone in as you.'],
[3,/\brm\s+(?=[^\n;|&]*\s?-(\w*r|-recursive))(-\S+\s+)+["']?(~|\$\{?home\}?|\/(users|home|system|library|etc|usr|var|bin)?)["']?(\/?\*|\/)?["']?(\s|$|[;&|])|\b(remove-item|ri|rmdir|rd|del)\b[^\n]*\s["']?c:[\\/]?\*?["']?(\s|$)|\bformat\s+c:|\bmkfs|\bdd\b[^\n]*of=\/dev|diskutil\s+erase/i,'Deletes everything','It wipes your home folder or the whole disk.'],
[3,/base64\s+(-d|-D|--decode)|frombase64string|-enc(odedcommand)?\s+[A-Za-z0-9+/=]{16,}|\beval\s*(?!["']?\$\([^)]*(shellenv|ssh-agent|init|hook)\b)[("$]|(^|[^.\w])exec\(|xxd\s+-r/i,'Hides what it runs','The real command is scrambled, then run.'],
[3,/csrutil\s+disable|spctl\s+(--master-disable|--global-disable)|xattr\s+[^\n]*quarantine|setenforce\s+0|set-mppreference|ufw\s+disable|dangerously-skip-permissions|--yolo\b/i,'Turns off a safety check','It switches off something that’s there to protect you.'],
[2,/\b(curl|wget)\b[^\n]*\s(-d|--data\S*|-F|--form|-T|--upload-file|--post-file|-X\s*(POST|PUT))\b|requests\.post|\b(scp|rsync)\b[^\n]*:|\bnc\b\s+(-\w+\s+)*\S+\s+\d+/i,'Sends something out','Check what is sent, and who gets it.'],
[2,/\bsudo\b|runas|osascript[^\n]*administrator/i,'Asks for full control','With your password it can change anything on the computer.'],
[2,/\brm\s+(-\w+\s+)*|remove-item|\bunlink\b|shred\b|find\b[^\n]*-delete/i,'Deletes files','Deleted this way, they don’t go to the Bin.'],
[2,/crontab|launchagents|launchdaemons|launchctl\s+(load|bootstrap)|systemctl\s+enable|schtasks|\.(zshrc|bashrc|bash_profile|zprofile)|authorized_keys/i,'Keeps running later','It sets itself to start again without asking.'],
[2,/pbpaste|xclip|get-clipboard|screencapture|imagesnap|\bsox\b|ffmpeg[^\n]*avfoundation/i,'Watches your screen, camera or clipboard','It can see what you copy or what’s on screen.'],
[2,/chmod\s+(-\w+\s+)*(\+x|7[0-7]{2})/i,'Lets a file run as a program','Fine for a file you know. Risky for one just downloaded.'],
[2,/\b(npm|pnpm|yarn)\s+(i|install|add)\b|\bpip3?\s+install|\bbrew\s+install|\bnpx\b|\buvx\b|cargo\s+install/i,'Installs software','Check the name letter by letter. Fakes use similar names.'],
[2,/((cat|cp|open|type)\s+[^\n]*|@\S*)\.env\b/i,'Reads a secrets file','.env files often hold passwords and paid keys.'],
[1,/\b(curl|wget|iwr|irm|invoke-webrequest|invoke-restmethod|git\s+clone)\b|\bfetch\(/i,'Uses the internet','It downloads or contacts something.'],
[1,/\b(mv|cp|touch|mkdir|sed\s+-i)\b|>>?\s*[~./\w]/i,'Changes or moves files','Make sure they’re the files you meant.']];
const esc=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
/* a file that is downloaded and then run, even a few lines later */
function fetched(lines){const all=lines.join('\n'),at=[];lines.forEach((l,i)=>{if(NOTE.test(l))return;for(const[g]of l.matchAll(/\b(curl|wget)\b[^\n;&|]*/g)){const o=g.match(/(?:\s-[a-zA-Z]*[oO]|--output|--output-document|>)[\s=]*["']?(?!https?:)([^\s"']+)/),u=g.match(/https?:\/\/[^\s"'?#]*\/([^\s"'?#\/]+)/),n=((o||u||[])[1]||'').split('/').pop();
 if(n&&new RegExp('(^|[\\n;&|]|sudo)\\s*((ba|z|da)?sh|source|\\.|python[\\d.]*|node|perl|ruby)\\s+(-\\S+\\s+)*["\']?(\\S*/)?'+esc(n)+'|(^|[\\n;&|]|sudo)\\s*["\']?[\\w.~$/-]*/'+esc(n)+'(["\'\\s;&|]|$)').test(all))at.push(i)}});return at}
const NOTE=/^\s*(#(?!!)|\/\/|rem\b)/i;
/* a command split over lines with \ is read as one, but keeps its line number */
function join(t){const l=t.split(/\r?\n/);for(let i=l.length-2;i>=0;i--)if(/\\\s*$/.test(l[i])&&!NOTE.test(l[i])){l[i]=l[i].replace(/\\\s*$/,' ')+l[i+1];l[i+1]=''}return l}
function script(t){const lines=join(t),out=[];for(const[lv,re,name,why]of RULES){const at=[];lines.forEach((l,i)=>{if(!NOTE.test(l)&&re.test(l))at.push(i)});if(at.length)out.push({lv,name,why,at})}
 const dl=fetched(lines);if(dl.length&&!out.some(o=>o.name===RULES[0][2]))out.unshift({lv:3,name:RULES[0][2],why:RULES[0][3],at:dl});
 const s=new Set(out.map(o=>o.name));if(s.has('Sends something out')&&[...s].some(x=>/^(Reads|Opens|Watches)/.test(x)))out.unshift({lv:3,name:'Takes something private and sends it away',why:'It reads secrets and sends data out in the same script.',at:[]});
 if(s.has('Deletes everything'))out.splice(out.findIndex(o=>o.name==='Deletes files'),s.has('Deletes files')?1:0);
 if(s.has('Runs code straight from the internet')||s.has('Sends something out')){const i=out.findIndex(o=>o.name==='Uses the internet');if(i>=0)out.splice(i,1)}
 return{level:out.reduce((a,o)=>Math.max(a,o.lv),0),found:out}}
root.SlipChecks={pin,wifi,time,script,RULES}})(typeof window==='undefined'?globalThis:window);

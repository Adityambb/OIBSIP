const $ = id => document.getElementById(id)
const main = document.querySelector('main')
const apps = [
 ['voice','Echo','VoiceAssistant','Voice assistant','Ask a question, search the web or set a reminder.','#bbe9d6','M8 33h6m8-14v28m10-39v50m11-36v22m11-32v42m11-29v16m10-8h6'],
 ['bmi','Index','BMICalculator','BMI calculator','Calculate an adult BMI and compare readings in this tab.','#e5f798','M9 51a34 34 0 0 1 68 0M43 51l19-23M15 51h5m46 0h5M43 24v-2'],
 ['password','Cipher','PasswordGenerator','Password generator','Choose a length and character set, then generate a sample locally.','#dcd2fc','M36 30a14 14 0 1 1 0-.1L77 30v13m-12-13v9'],
 ['weather','Atmos','WeatherApp','Weather dashboard','Look up current conditions and the five-day outlook by city.','#c4e6fb','M18 54a11 11 0 0 1 0-22 18 18 0 0 1 36-1 12 12 0 0 1 4 23ZM60 9v5m16 2-4 4m7 11h5'],
 ['chat','Threadline','ChatApplication','Real-time chat','Exchange messages across tabs. Online peer sessions are experimental.','#ffd6b7','M8 9h55v30H32L19 51V39H8ZM38 48h16l13 11V48h12V21h-6']
]
function links(i) {
 return `<a href="demos/Aditya_Kumar_Task${i+1}.mp4">Video</a> <a href="https://github.com/Adityambb/OIBSIP/tree/main/Python-Task${i+1}-${apps[i][2]}">Source ↗</a>`
}
const index = apps.findIndex(a => a[0]===new URLSearchParams(location.search).get('app'))
if(index<0){
 main.innerHTML='<section><small>OIBSIP / Python Programming</small><h1>Five Python projects.</h1><p>Try the browser editions here, watch a walkthrough or explore the Python source.</p><a class="btn" href="demos/Aditya_Kumar_Tasks1-5.mp4">Watch all five projects ↗</a></section><div class="grid">'+apps.map(([id,name,dir,title,desc,color,path],i)=>
 `<article><div class="art" style="--tone:${color}"><small>Task 0${i+1}</small><svg viewBox="0 0 90 66" aria-hidden="true"><path d="${path}"/></svg></div><h2>${name}</h2><b>${title}</b><p>${desc}</p><div class="row"><a class="btn" href="?app=${id}">Try app →</a>${links(i)}</div></article>`).join('')+'</div>'
}else{
 const [,name,,title,desc]=apps[index]
 document.title=name+' • '+title
 main.innerHTML=`<section class="solo"><div class="row"><a href="./">← All projects</a>${links(index)}</div><h1>${name}</h1><small>0${index+1} / ${title}</small><p>${desc}</p></section><div id="panel" class="panel"></div>`
 ;[voice,bmi,password,weather,chat][index]($('panel'))
}
function line(parent, heading, body, mine=false){
 const box=document.createElement('div'), title=document.createElement('strong')
 box.className='bubble'+(mine?' mine':'')
 title.textContent=heading
 box.append(title,body)
 parent.append(box)
 parent.scrollTop=parent.scrollHeight
 return box
}
function bmi(el){
 el.innerHTML=`<form><label>Weight (kg)<input required type="number" min=".01" max="1000" step="any" id="kg" placeholder="70"></label><label>Height (metres)<input required type="number" min=".1" max="3" step="any" id="m" placeholder="1.75"></label><div class="row"><button type="submit">Calculate</button><button type="reset">Clear history</button></div></form><output id="score"></output><div class="log" id="history"></div><p>For education only. BMI alone cannot assess health. Readings disappear when you refresh.</p>`
 el.querySelector('form').onsubmit=e=>{
   e.preventDefault()
   const v=+$('kg').value/(+$('m').value)**2
   const label=['Underweight','Normal','Overweight','Obese'][[18.5,25,30].filter(x=>v>=x).length]
   $('score').textContent=v.toFixed(2)+' · '+label
   line($('history'),$('kg').value+' kg / '+$('m').value+' m',$('score').textContent)
 }
 el.querySelector('form').onreset=()=>{$('history').replaceChildren();$('score').textContent=''}
}
async function copy(value,button){
 try{await navigator.clipboard.writeText(value);button.textContent='Copied'}
 catch{button.textContent='Select and copy manually'}
}
function password(el){
 const groups=['ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz','0123456789','!@#$%^&*+-_=?']
 el.innerHTML=`<form><label>Length <b id="num">20</b><input type="range" id="size" min="8" max="128" value="20"></label>${['Uppercase','Lowercase','Digits','Symbols'].map((s,i)=>'<label><input type="checkbox" checked id="g'+i+'"> '+s+'</label>').join('')}<label><input type="checkbox" checked id="skip"> Exclude ambiguous characters</label><div class="row"><button type="submit">Generate</button><button type="button" id="copy">Copy</button></div></form><output id="pw"></output><p id="quality"></p>Demo only. Avoid using these samples for real accounts.`
 function random(n){
   let x
   do{x=crypto.getRandomValues(new Uint32Array(1))[0]}while(x>=4294967296-4294967296%n)
   return x%n
 }
 const pick=s=>s[random(s.length)]
 function generate(e){
   e?.preventDefault()
   const sets=groups.filter((_,i)=>$('g'+i).checked).map(s=>$('skip').checked?s.replace(/[OIl01]/g,''):s)
   const size=+$('size').value
   $('num').textContent=size
   $('copy').textContent='Copy'
   $('copy').disabled=sets.length<2
   if(sets.length<2){$('pw').textContent='Select at least two groups.';$('quality').textContent='';return}
   const all=sets.join(''), chars=sets.map(pick)
   while(chars.length<size) chars.push(pick(all))
   for(let i=size-1;i>0;i--){const j=random(i+1);[chars[i],chars[j]]=[chars[j],chars[i]]}
   $('pw').textContent=chars.join('')
   $('quality').textContent='Length and variety estimate · '+(size>=16?'Strong':size>=12?'Moderate':'Short')
 }
 el.querySelector('form').onsubmit=generate
 el.oninput=generate
 $('copy').onclick=()=>copy($('pw').textContent,$('copy'))
 generate()
}
function voice(el){
 el.innerHTML=`<div class="row" id="examples"></div><div id="log" class="log" aria-live="polite"></div><form class="row"><input id="query" aria-label="Command" placeholder="Type a command" required maxlength="200"><button type="submit">Send</button><button type="button" id="mic">Speak</button></form><label><input type="checkbox" id="read"> Read replies aloud</label><p>Keep this tab open for reminders. Voice recognition depends on your browser and may send audio to its speech service.</p>`
 function reply(s){
   if($('read').checked&&window.speechSynthesis) speechSynthesis.speak(new SpeechSynthesisUtterance(s))
   return line($('log'),'Echo',s)
 }
 function run(q){
   q=q.trim()
   if(!q)return
   line($('log'),'You',q,true)
   $('query').value=''
   let m=q.match(/^remind me in (\d+) (second|minute|hour)s? to (.+)/i)
   if(m){
     const ms=Number(m[1])*({second:1000,minute:60000,hour:3600000}[m[2].toLowerCase()])
     if(ms<1000||ms>86400000)return reply('Choose 1 second to 24 hours.')
     setTimeout(()=>reply('Reminder · '+m[3]),ms)
     return reply('Reminder set for '+new Date(Date.now()+ms).toLocaleTimeString())
   }
   m=q.match(/^(search( for)?|google|weather( in)?) (.+)/i)
   if(m){
     let a=document.createElement('a')
     a.href=(/^weather/i.test(q)?'?app=weather&city=':'https://www.google.com/search?q=')+encodeURIComponent(m[4])
     a.textContent='Open results for '+m[4];a.target='_blank';a.rel='noopener'
     return reply('').append(a)
   }
   if(/\btime\b/i.test(q))return reply(new Date().toLocaleTimeString())
   if(/date|today|what day/i.test(q))return reply(new Date().toLocaleDateString('en-IN',{dateStyle:'full'}))
   if(/python/i.test(q))return reply('Python is a programming language used for automation, data analysis and web development.')
   reply('Hello! Try “time”, “date”, “weather in Kolkata”, “search for Python” or “remind me in 5 seconds to stretch”.')
 }
 for(const q of ['Time','Date','Weather in Kolkata','Search for Python','Remind me in 5 seconds to stretch']){
   const b=document.createElement('button');b.textContent=q;b.onclick=()=>run(q);$('examples').append(b)
 }
 el.querySelector('form').onsubmit=e=>{e.preventDefault();run($('query').value)}
 $('mic').onclick=()=>{
   const Speech=window.SpeechRecognition||window.webkitSpeechRecognition
   if(!Speech)return reply('Speech recognition unavailable. Please type instead.')
   const r=new Speech()
   r.lang='en-IN';r.onresult=e=>run(e.results[0][0].transcript.replace(/[.]$/,''))
   r.onerror=()=>reply('Could not hear a command. Check microphone permissions or type instead.')
   r.onend=()=>{$('mic').disabled=false;$('mic').textContent='Speak'}
   r.start();$('mic').disabled=true;$('mic').textContent='Listening…'
 }
}
function weather(el){
 el.innerHTML=`<form class="row"><input id="city" aria-label="City" required minlength="2" maxlength="80" placeholder="Enter city"><button type="submit">Get weather</button><button type="button" id="unit">Use °F</button></form><output id="now"></output><div id="forecast"></div><p>Local time at the first matching city · <a href="https://open-meteo.com/">Open-Meteo</a> / GeoNames</p>`
 let data,place,f=false,request=0
 const temp=t=>t==null?'—':(f?t*1.8+32:t).toFixed(1)+(f?' °F':' °C')
 const sky=c=>c===0?'Clear':c<3?'Partly cloudy':c===3?'Overcast':c<50?'Fog':c<60?'Drizzle':c<70?'Rain':c<80?'Snow':c<85?'Showers':c<90?'Snow showers':'Thunderstorms'
 function draw(){
   const {current:c,daily:d,hourly:h}=data
   $('now').textContent=[place.name,place.admin1,place.country].filter(Boolean).join(', ')+' · '+temp(c.temperature_2m)+' · '+sky(c.weather_code)
   const out=$('forecast')
   out.replaceChildren()
   function add(s){const div=document.createElement('div');div.textContent=s;out.append(div)}
   add(c.time.replace('T',' ')+' · Humidity '+c.relative_humidity_2m+'% · Wind '+c.wind_speed_10m+' km/h')
   add('Next six hours')
   const i=h.time.findIndex(t=>t>c.time)
   add(h.time.slice(i,i+6).map((t,j)=>t.slice(-5)+'  '+temp(h.temperature_2m[i+j])).join('   /   '))
   add('Five-day forecast · low to high')
   d.time.slice(0,5).forEach((t,j)=>add(t+' · '+sky(d.weather_code[j])+' · '+temp(d.temperature_2m_min[j])+' – '+temp(d.temperature_2m_max[j])))
 }
 async function get(url){
   const res=await fetch(url,{signal:AbortSignal.timeout(14000)})
   if(!res.ok)throw Error()
   return res.json()
 }
 async function loadCity(e){
   e?.preventDefault()
   const key=++request
   data=null;$('forecast').replaceChildren();$('now').textContent='Looking up city…'
   try{
     const geo=await get('https://geocoding-api.open-meteo.com/v1/search?name='+encodeURIComponent($('city').value.trim())+'&count=1')
     if(request!==key)return
     place=geo.results?.[0]
     if(!place){$('now').textContent='City not found. Check the spelling.';return}
     const result=await get('https://api.open-meteo.com/v1/forecast?latitude='+place.latitude+'&longitude='+place.longitude+'&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m&hourly=temperature_2m&daily=weather_code,temperature_2m_max,temperature_2m_min&timezone=auto&forecast_days=6')
     if(request===key){data=result;draw()}
   }catch{if(request===key){data=null;$('now').textContent='Weather service unavailable. Try again or watch the video above.'}}
 }
 $('unit').onclick=()=>{f=!f;$('unit').textContent=f?'Use °C':'Use °F';if(data)draw()}
 el.querySelector('form').onsubmit=loadCity
 $('city').value=new URLSearchParams(location.search).get('city')||'Kolkata'
 loadCity()
}
function chat(el){
 const invited=/^#[a-f0-9-]{36}$/.test(location.hash)
 const room=invited?location.hash.slice(1):crypto.randomUUID()
 const link=location.href.split('#')[0]+'#'+room
 const channel=new BroadcastChannel('threadline-'+room)
 const peers=new Set(), seen=new Set()
 el.innerHTML=`<div class="row"><a id="tab" target="_blank" rel="noopener">Open second tab ↗</a><button id="peer">Connect online</button></div><p id="status" role="status">Local mode · Try two tabs in this browser.</p><div id="invite" hidden><input id="url" aria-label="Room invitation" readonly><button id="share">Copy invitation</button></div><label>Display name<input id="name" maxlength="24"></label><div id="messages" class="log" aria-live="polite"></div><form class="row"><input id="text" required maxlength="500" aria-label="Message" placeholder="Write a message"><button type="submit">Send</button></form><p>For experimental online chat, the host connects first and shares the invitation. Guests open it and click Connect online. Keep the host tab open. Uses PeerJS signaling and direct WebRTC connections, which may expose network addresses to peers. Use trusted guests only. No identity checks or saved history.</p>`
 $('tab').href=link;$('url').value=link;$('name').value=invited?'Guest':'Host'
 $('share').onclick=()=>copy(link,$('share'))
 function receive(msg,source){
   if(!msg||typeof msg.id!=='string'||typeof msg.name!=='string'||typeof msg.text!=='string'||seen.has(msg.id))return
   seen.add(msg.id)
   line($('messages'),msg.name.slice(0,24)+' · '+new Date().toLocaleTimeString(),msg.text.slice(0,500),!source)
   if(source!==channel)channel.postMessage(msg)
   for(const peer of peers)if(peer!==source&&peer.open)peer.send(msg)
 }
 channel.onmessage=e=>receive(e.data,channel)
 el.querySelector('form').onsubmit=e=>{
   e.preventDefault()
   const text=$('text').value.trim()
   if(!text)return
   receive({name:$('name').value.trim()||'Guest',text,id:crypto.randomUUID()})
   $('text').value=''
 }
 const status=s=>$('status').textContent=s
 function attach(c){
   c.on('open',()=>{peers.add(c);status('Connected · '+peers.size+' remote peer(s)')})
   c.on('data',msg=>receive(msg,c))
   c.on('close',()=>{peers.delete(c);status(peers.size+' remote peer(s) remaining')})
   c.on('error',()=>status('Peer disconnected. Try local tabs.'))
 }
 $('peer').onclick=()=>{
   $('peer').disabled=true
   status('Connecting…')
   const script=document.createElement('script')
   script.src='https://cdn.jsdelivr.net/npm/peerjs@1.5.5/dist/peerjs.min.js'
   script.onerror=()=>{status('Network unavailable. Local tabs still work.');$('peer').disabled=false}
   script.onload=()=>{
     const p=invited?new Peer():new Peer('threadline-'+room)
     p.on('error',()=>status('Connection failed. Check that the host is online or use local tabs.'))
     p.on('connection',attach)
     p.on('open',()=>{
       if(invited){attach(p.connect('threadline-'+room,{reliable:true}));status('Waiting for host…')}
       else{$('invite').hidden=false;status('Hosting · Share the invitation with a friend.')}
     })
     setTimeout(()=>{if(invited&&!peers.size)status('No remote connection. Check the host and network or use local tabs.')},18000)
   }
   document.head.append(script)
 }
}

import {firebaseConfig} from './firebase-config.js';
import {initializeApp} from 'https://www.gstatic.com/firebasejs/12.19.0/firebase-app.js';
import {getAuth,createUserWithEmailAndPassword,signInWithEmailAndPassword,signOut,onAuthStateChanged,sendEmailVerification,sendPasswordResetEmail,reload,getIdToken} from 'https://www.gstatic.com/firebasejs/12.19.0/firebase-auth.js';
import {getFirestore,collection,doc,addDoc,updateDoc,deleteDoc,query,where,orderBy,limit,onSnapshot,serverTimestamp} from 'https://www.gstatic.com/firebasejs/12.19.0/firebase-firestore.js';
const $=id=>document.getElementById(id);
const show=(id,yes)=>$(id).hidden=!yes;
const status=msg=>$('status').textContent=msg;
const safe=async fn=>{try{await fn()}catch(e){status(e.code||e.message||'Request failed.')}};
const node=(tag,text,cls)=>{const n=document.createElement(tag);n.textContent=text;if(cls)n.className=cls;return n};
function button(text,fn){const n=node('button',text);n.type='button';n.onclick=()=>safe(fn);return n}
if(!firebaseConfig.apiKey||!firebaseConfig.projectId||!firebaseConfig.appId){
  status('Setup pending: connect a separate Firebase project before registering or chatting.');
}else{
const app=initializeApp(firebaseConfig),auth=getAuth(app),db=getFirestore(app);
let user=null,rooms=[],selected=null,stopRooms=null,stopMessages=null,epoch=0;
function cleanup(){if(stopRooms)stopRooms();if(stopMessages)stopMessages();stopRooms=stopMessages=null;rooms=[];selected=null;$('rooms').replaceChildren();$('messages').replaceChildren();$('roomTitle').textContent='Select a conversation';show('send',false)}
function renderRooms(){
 const root=$('rooms');root.replaceChildren();
 for(const r of rooms){
   const box=node('div','','room');box.append(node('strong',r.name),node('p',r.status));
   if(r.status==='pending'&&r.invitee===user.uid){
     box.append(button('Accept',()=>updateDoc(doc(db,'rooms',r.id),{status:'accepted'})),button('Decline',()=>updateDoc(doc(db,'rooms',r.id),{status:'declined'})));
   }else if(r.status==='accepted'){box.append(button('Open chat',()=>openRoom(r)))}
   root.append(box);
 }
}
function openRoom(r){
 if(stopMessages)stopMessages();
 selected=r.id;$('roomTitle').textContent=r.name;$('messages').replaceChildren();show('send',true);
 const rid=r.id, uid=user.uid;
 stopMessages=onSnapshot(query(collection(db,'rooms',rid,'messages'),orderBy('created','desc'),limit(100)),snap=>{
   if(selected!==rid||user?.uid!==uid)return;
   const box=$('messages');box.replaceChildren();
   for(const d of [...snap.docs].reverse()){
     const m=d.data(),own=m.sender===uid;
     const b=node('article',m.text,'bubble'+(own?' mine':''));
     b.append(node('small',(own?'You':'Friend')+' · '+(m.created?.toDate().toLocaleString()||'Sending…')));
     if(own)b.append(button('Delete',async()=>{if(confirm('Permanently delete this message for both participants?'))await deleteDoc(d.ref)}));
     box.append(b);
   }
   box.scrollTop=box.scrollHeight;
 },e=>{show('send',false);status(e.code||'Chat unavailable.')});
}
async function refreshUser(u){
 const run=++epoch;cleanup();user=u;show('auth',!u);show('logout',!!u);show('verify',false);show('workspace',false);
 if(!u){status('Sign in or create an account.');return}
 if(!u.emailVerified){show('verify',true);status('Email verification is required.');return}
 await getIdToken(u,true);if(run!==epoch)return;
 show('workspace',true);$('uid').textContent=u.uid;status('Signed in. Share your invite code with a friend.');
 stopRooms=onSnapshot(query(collection(db,'rooms'),where('members','array-contains',u.uid),limit(50)),snap=>{
   if(run!==epoch)return;
   rooms=snap.docs.map(d=>({id:d.id,...d.data()}));
   if(selected&&!rooms.some(r=>r.id===selected&&r.status==='accepted')){
     if(stopMessages)stopMessages();stopMessages=null;selected=null;$('messages').replaceChildren();show('send',false);
   }
   renderRooms();
 },e=>status(e.code||'Conversations unavailable.'));
}
onAuthStateChanged(auth,u=>safe(()=>refreshUser(u)));
$('login').onsubmit=e=>{e.preventDefault();safe(()=>signInWithEmailAndPassword(auth,$('email').value.trim(),$('password').value))};
$('register').onclick=()=>safe(async()=>{if(!$('login').reportValidity())return;const c=await createUserWithEmailAndPassword(auth,$('email').value.trim(),$('password').value);await sendEmailVerification(c.user);status('Verification email sent.')});
$('reset').onclick=()=>safe(async()=>{await sendPasswordResetEmail(auth,$('email').value.trim());status('If registered, check your inbox for reset instructions.')});
$('logout').onclick=()=>safe(()=>signOut(auth));
$('resend').onclick=()=>safe(async()=>{await sendEmailVerification(auth.currentUser);status('Verification email sent.')});
$('verified').onclick=()=>safe(async()=>{await reload(auth.currentUser);await refreshUser(auth.currentUser)});
$('copy').onclick=()=>safe(async()=>{await navigator.clipboard.writeText(user.uid);status('Invite code copied.')});
$('invite').onsubmit=e=>{e.preventDefault();safe(async()=>{
 const peer=$('peer').value.trim(),name=$('name').value.trim();
 if(!peer||peer===user.uid||!name)throw Error('Enter a friend’s invite code and conversation name.');
 await addDoc(collection(db,'rooms'),{owner:user.uid,invitee:peer,members:[user.uid,peer],name,status:'pending',created:serverTimestamp()});
 $('peer').value='';$('name').value='';status('Invitation saved. Ask your friend to accept it.');
})};
$('send').onsubmit=e=>{e.preventDefault();const input=$('message'),text=input.value.trim(),rid=selected; if(!rid||!text)return; const submit=$('send').querySelector('button');submit.disabled=true;
 safe(async()=>{try{await addDoc(collection(db,'rooms',rid,'messages'),{sender:user.uid,text,created:serverTimestamp()});if(input.value.trim()===text)input.value=''}finally{submit.disabled=false}});
};
}
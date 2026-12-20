import React,{useEffect,useRef,useState} from 'react';
import {createRoot} from 'react-dom/client';
const element=document.getElementById('root'), user=element.dataset.user, csrf=element.dataset.csrf;
async function api(path,data){
  const r=await fetch(path,data===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json','X-CSRF-Token':csrf},body:JSON.stringify(data)});
  const d=await r.json().catch(()=>({error:r.status===401?'Sign in again.':'Request failed.'}));
  if(!r.ok)throw Error(d.error||'Request failed.');return d;
}
function ChatApp(){
  const [rooms,setRooms]=useState([]),[invitations,setInvites]=useState([]),[room,setRoom]=useState(null),[connection,setConnection]=useState('Connecting…'),[ready,setReady]=useState(false),[messages,setMessages]=useState([]),[notice,setNotice]=useState(''),[roomInput,setRoomInput]=useState(''),[roomType,setRoomType]=useState('direct'),[inviteName,setInviteName]=useState(''),[message,setMessage]=useState(''),[unreads,setUnreads]=useState({}),[busy,setBusy]=useState(false);
  const socket=useRef(null), current=useRef(null), scroll=useRef(null), composer=useRef(null), presenceId=useRef(0);
  const selected=rooms.find(r=>r.id===room);
  const unreadCount=Object.values(unreads).reduce((a,b)=>a+b,0);
  async function refresh(){
    try{const [r,i]=await Promise.all([api('/api/conversations'),api('/api/invitations')]);setRooms(r);setInvites(i);
      if(current.current&&!r.some(x=>x.id===current.current)){current.current=null;setRoom(null);setMessages([]);setReady(false)}
    }catch(e){setNotice(e.message)}
  }
  function open(id){
    current.current=id;setRoom(id);setMessages([]);setReady(false);setNotice('');
    setUnreads(old=>({...old,[id]:0}));if(socket.current?.connected)socket.current.emit('join',{room_id:id});
  }
  useEffect(()=>{
    const s=window.io();socket.current=s;
    s.on('connect',()=>{setConnection('Connected');if(current.current)s.emit('join',{room_id:current.current});refresh()});
    s.on('disconnect',()=>{setConnection('Disconnected · reconnecting');setReady(false)});
    s.on('connect_error',()=>{setConnection('Connection unavailable');setReady(false)});
    s.on('history',h=>{if(current.current!==h.room_id)return;setMessages(h.messages);setReady(true);setNotice('');refresh()});
    s.on('message_new',m=>{
      if(m.room_id===current.current)setMessages(old=>old.some(x=>x.id===m.id)?old:[...old,m]);
      if(m.username!==user&&(document.hidden||m.room_id!==current.current))setUnreads(old=>({...old,[m.room_id]:(old[m.room_id]||0)+1}));
    });
    s.on('presence',p=>{if(p.room_id===current.current)setMessages(old=>[...old,{id:'presence-'+(++presenceId.current),presence:p.text}])});
    s.on('conversations_updated',refresh);s.on('error_message',e=>setNotice(e.message));
    const visibility=()=>{if(!document.hidden&&current.current)setUnreads(old=>({...old,[current.current]:0}))};document.addEventListener('visibilitychange',visibility);
    return ()=>{s.disconnect();document.removeEventListener('visibilitychange',visibility)}
  },[]);
  useEffect(()=>{document.title=unreadCount?'('+unreadCount+') Threadline':'Threadline · Private chats'},[unreadCount]);
  useEffect(()=>{if(scroll.current)scroll.current.scrollTop=scroll.current.scrollHeight},[messages]);
  async function perform(fn){setBusy(true);setNotice('');try{await fn()}catch(e){setNotice(e.message)}finally{setBusy(false)}}
  function newChat(e){e.preventDefault();perform(async()=>{const data=await api('/api/conversations',{kind:roomType,name:roomInput.trim()});setRoomInput('');await refresh();open(data.id)})}
  function accept(i,choice){perform(async()=>{const r=await api('/api/invitations/'+i.id,{accept:choice});await refresh();if(r.room_id)open(r.room_id);else setNotice('Invitation declined.')})}
  function invite(e){e.preventDefault();perform(async()=>{await api('/api/conversations/'+room+'/invite',{username:inviteName.trim()});setInviteName('');setNotice('Invitation sent. They need to accept it.')})}
  function leave(){if(!confirm('Leave this conversation? You will lose access to its history.'))return;perform(async()=>{await api('/api/conversations/'+room+'/leave',{});current.current=null;setRoom(null);setMessages([]);setReady(false);await refresh();setNotice('Conversation left.')})}
  function send(e){e.preventDefault();if(!ready||!message.trim()||!selected||selected.members<2)return;socket.current.emit('message_send',{room_id:room,text:message});setMessage('');composer.current?.focus()}
  return <main className="shell"><aside>
    <div className="brand"><span className="mark">T</span><div>Threadline<small>PRIVATE MESSAGING</small></div></div>
    <div className="account"><span className="avatar">{user.slice(0,2).toUpperCase()}</span><div><b>{user}</b><div className="muted">Your account</div></div></div>
    <h2>Conversations <span className="count">{rooms.length}</span></h2>
    <nav aria-label="Private conversations">{rooms.length===0&&<p className="muted empty-note">No conversations yet.</p>}{rooms.map(r=><button key={r.id} type="button" className={'room'+(room===r.id?' active':'')} onClick={()=>open(r.id)}><span className="room-icon">{r.kind==='direct'?'●':'#'}</span><span className="room-name">{r.name}<small>{r.kind==='direct'?'Direct message':r.members+' members'}</small></span>{unreads[r.id]>0&&<span className="badge">{unreads[r.id]}</span>}</button>)}</nav>
    {invitations.length>0&&<section className="invites" aria-label="Invitations"><h2>Invitations <span className="count">{invitations.length}</span></h2>{invitations.map(i=><article key={i.id} className="invite"><b>{i.inviter}</b><small>{i.kind==='direct'?'wants to chat with you':'invited you to '+i.name}</small><div className="inline"><button disabled={busy} onClick={()=>accept(i,true)}>Accept</button><button className="secondary" disabled={busy} onClick={()=>accept(i,false)}>Decline</button></div></article>)}</section>}
    <form id="room-form" onSubmit={newChat}><label htmlFor="room-type">New conversation</label><select id="room-type" value={roomType} onChange={e=>{setRoomType(e.target.value);setRoomInput('')}}><option value="direct">Direct message</option><option value="group">Private group</option></select><div className="inline"><input id="new-room" maxLength={40} required placeholder={roomType==='direct'?'Their username':'Group name'} aria-label={roomType==='direct'?'Their username':'Group name'} value={roomInput} onChange={e=>setRoomInput(e.target.value)}/><button disabled={busy}>Start</button></div></form>
    <form action="/logout" method="post" className="logout"><input type="hidden" name="csrf" value={csrf}/><button className="secondary">Log out</button></form>
  </aside>
  <section className="conversation">
    <header><div><h1 id="room-title">{selected?selected.name:'Your conversations'}</h1><p id="connection" className="muted" role="status">{connection}{selected?' · '+(selected.kind==='direct'?'Direct message':selected.members+' members'):''}</p></div>{selected&&<button className="secondary small-button" onClick={leave} disabled={busy}>Leave</button>}</header>
    {selected?.can_invite&&<form className="invite-form" onSubmit={invite}><label htmlFor="invite-name">Invite a registered user</label><div className="inline"><input id="invite-name" required maxLength={24} placeholder="Username" value={inviteName} onChange={e=>setInviteName(e.target.value)}/><button disabled={busy}>Invite</button></div></form>}
    {!selected?<div className="welcome"><div className="welcome-mark">T</div><h2>Start a private conversation</h2><p>Enter someone’s registered username to request a direct chat, or create an invitation-only group.</p><p className="muted">Only accepted members can access the conversation.</p></div>:<div ref={scroll} id="messages" aria-live="polite" className="messages">
      {selected.members<2&&<div className="pending">Waiting for someone to accept an invitation. Messages are enabled once another member joins.</div>}
      {messages.map(m=>m.presence?<div key={m.id} className="presence">{m.presence}</div>:<article key={m.id} className={'message'+(m.username===user?' mine':'')}><p className="meta">{m.username} · {new Date(m.created).toLocaleString([],{month:'short',day:'numeric',hour:'2-digit',minute:'2-digit'})}</p><div className="bubble">{m.body}</div></article>)}</div>}
    <div id="notice" role="status">{notice}</div>
    {selected&&<form id="message-form" className="composer" onSubmit={send}><label htmlFor="message" className="sr-only">Your message</label><input id="message" ref={composer} required maxLength={1000} placeholder="Write a message…" value={message} onChange={e=>setMessage(e.target.value)} disabled={!ready||selected.members<2}/><button id="send" disabled={!ready||selected.members<2}>Send</button></form>}
    <p className="muted tip">Access-controlled · Encrypted message storage · Not end-to-end encrypted · Emoji: :smile: :thumbsup: :heart:</p>
  </section></main>
}
createRoot(element).render(<ChatApp/>);

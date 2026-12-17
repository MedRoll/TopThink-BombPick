/* finto PeerJS per i test: collega le pagine dello stesso browser con BroadcastChannel */
(()=>{const bc=new BroadcastChannel('fakepeer'),peers={};
class Conn{constructor(local,remote,cid){this.local=local;this.peer=remote;this.cid=cid;this.h={};this.open=false}
  on(e,f){this.h[e]=f}
  send(m){if(!this.open)return;bc.postMessage({k:'data',to:this.peer,cid:this.cid,m:JSON.parse(JSON.stringify(m))})}
  close(){if(!this.open&&this.closed)return;this.open=false;this.closed=true;bc.postMessage({k:'close',to:this.peer,cid:this.cid});this.h.close&&this.h.close()}}
class Peer{constructor(id){this.id=id||('anon-'+Math.random().toString(36).slice(2,8));this.h={};this.conns={};
    setTimeout(()=>{bc.postMessage({k:'who',id:this.id});setTimeout(()=>{if(this.taken){this.h.error&&this.h.error({type:'unavailable-id'});return}peers[this.id]=this;this.h.open&&this.h.open(this.id)},30)},5)}
  on(e,f){this.h[e]=f}
  connect(to){const cid=Math.random().toString(36).slice(2),c=new Conn(this,to,cid);this.conns[cid]=c;
    c._t=setTimeout(()=>{if(!c.open)this.h.error&&this.h.error({type:'peer-unavailable'})},400);
    bc.postMessage({k:'conn',to,from:this.id,cid});return c}
  destroy(){delete peers[this.id];Object.values(this.conns).forEach(c=>c.close());this.destroyed=true}
  reconnect(){}}
bc.onmessage=e=>{const d=e.data;
  if(d.k==='who'){if(peers[d.id])bc.postMessage({k:'taken',id:d.id});return}
  if(d.k==='taken'){Object.values(window.__fp||{}).forEach(()=>{});return}
  const p=peers[d.to];if(!p)return;
  if(d.k==='conn'){const c=new Conn(p,d.from,d.cid);p.conns[d.cid]=c;c.open=true;p.h.connection&&p.h.connection(c);setTimeout(()=>{c.h.open&&c.h.open();bc.postMessage({k:'ack',to:d.from,cid:d.cid})},5)}
  else if(d.k==='ack'){const c=p.conns[d.cid];if(c){clearTimeout(c._t);c.open=true;c.h.open&&c.h.open()}}
  else if(d.k==='data'){const c=p.conns[d.cid];c&&c.h.data&&c.h.data(d.m)}
  else if(d.k==='close'){const c=p.conns[d.cid];if(c&&!c.closed){c.open=false;c.closed=true;c.h.close&&c.h.close()}}};
window.Peer=Peer;})();

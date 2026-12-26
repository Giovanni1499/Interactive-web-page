const $=id=>document.getElementById(id),menu=$('lang');
document.addEventListener('click',e=>{if(!menu.contains(e.target))menu.open=false});
document.addEventListener('keydown',e=>{if(e.key==='Escape')menu.open=false});
let seen=[];try{seen=JSON.parse(localStorage.getItem('seen'))||[]}catch(e){}
if(PAGE.story!==null&&!seen.includes(PAGE.story)){seen.push(PAGE.story);try{localStorage.setItem('seen',JSON.stringify(seen))}catch(e){}}
document.querySelectorAll('.card').forEach(c=>{if(!seen.includes(+c.dataset.id))c.insertAdjacentHTML('beforeend',`<span class="new">${c.dataset.new}</span>`)});
if(PAGE.story!==null){
  addEventListener('scroll',()=>{const h=document.documentElement,m=h.scrollHeight-h.clientHeight;$('bar').style.width=(m>0?scrollY/m*100:0)+'%'});
  // Commenti di prova, in memoria
  const list=[],u=PAGE.u,c=PAGE.c,box=$('comments');let to=null,id=1;
  const esc=t=>t.replace(/[&<>"]/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[x]));
  const form=()=>`<form><label>${u.name}<input name="who" maxlength="40"></label><label>${u.text}<textarea name="msg" rows="3" maxlength="1000"></textarea></label><button class="send">${u.send}</button> <span class="note"></span></form>`;
  const thread=(p,d)=>list.filter(x=>x.p===p).sort((a,b)=>p===null?b.id-a.id:a.id-b.id).map(x=>`<div class="c"><p><strong>${esc(x.who)}</strong> <span class="note">${x.date.toLocaleString(PAGE.loc,{dateStyle:'short',timeStyle:'short'})}</span></p><p class="msg">${esc(x.msg)}</p><button type="button" class="reply" data-id="${x.id}">${c[to===x.id?1:0]}</button>${to===x.id?form():''}<div class="${d<3?'kids':''}">${thread(x.id,d+1)}</div></div>`).join('');
  const draw=()=>box.innerHTML=`<h3>${u.comments} (${list.length})</h3><p class="note">${c[2]}</p>${to===null?form():''}${thread(null,0)||`<p class="note">${u.none}</p>`}`;
  box.addEventListener('click',e=>{const b=e.target.closest('.reply');if(!b)return;to=to===+b.dataset.id?null:+b.dataset.id;draw()});
  box.addEventListener('submit',e=>{e.preventDefault();const f=e.target,who=f.elements.who.value.trim(),msg=f.elements.msg.value.trim();
    if(!who||!msg){f.querySelector('span').textContent=c[3];return}
    list.push({id:id++,p:to,who,msg,date:new Date()});to=null;draw()});
  draw();
}

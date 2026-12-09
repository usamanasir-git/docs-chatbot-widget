"use strict";(()=>{function H(e){try{let t=new URL(e);return t.protocol==="http:"||t.protocol==="https:"?t.href:null}catch{return null}}function O(e,t){return new URL(t||e).origin}var k=class{constructor(){this.buf=""}push(t){this.buf+=t.replace(/\r\n/g,`
`);let l=[],o;for(;(o=this.buf.indexOf(`

`))!==-1;){let p=this.buf.slice(0,o);this.buf=this.buf.slice(o+2);let r="message",i=[];for(let b of p.split(`
`))b.startsWith("event:")?r=b.slice(6).trim():b.startsWith("data:")&&i.push(b.slice(5).trimStart());try{l.push({event:r,data:JSON.parse(i.join(`
`)||"{}")})}catch{}}return l}};var q=e=>`
:host { all: initial; }
* { box-sizing: border-box; }
.wrap { position: fixed; right: 20px; bottom: 20px; z-index: 2147483000;
  font: 15px/1.5 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; color: #e9edf3; --accent: ${e}; }
.launcher { width: 56px; height: 56px; border-radius: 50%; border: 0; cursor: pointer; background: var(--accent);
  color: #0b0e14; display: grid; place-items: center; box-shadow: 0 8px 24px rgba(0,0,0,.35);
  transition: transform .15s ease; }
.launcher:hover { transform: scale(1.05); }
.launcher:focus-visible, button:focus-visible, textarea:focus-visible, a:focus-visible {
  outline: 3px solid var(--accent); outline-offset: 2px; }
.panel { position: absolute; right: 0; bottom: 72px; width: 370px; height: min(560px, calc(100vh - 120px));
  display: flex; flex-direction: column; background: #12161f; border: 1px solid #262d3b; border-radius: 16px;
  overflow: hidden; box-shadow: 0 20px 60px rgba(0,0,0,.45); }
.panel[hidden] { display: none; }
.head { display: flex; align-items: center; justify-content: space-between; padding: 12px 14px;
  border-bottom: 1px solid #262d3b; font-weight: 600; }
.head button { background: none; border: 0; color: #9aa3b5; cursor: pointer; font-size: 20px; line-height: 1;
  padding: 4px 8px; border-radius: 6px; }
.log { flex: 1; overflow-y: auto; padding: 14px; display: flex; flex-direction: column; gap: 10px; }
.msg { max-width: 88%; padding: 9px 12px; border-radius: 12px; white-space: pre-wrap; word-wrap: break-word; }
.bot { background: #1b2130; align-self: flex-start; border-bottom-left-radius: 4px; }
.user { background: var(--accent); color: #0b0e14; align-self: flex-end; border-bottom-right-radius: 4px; }
.sources { margin-top: 8px; padding-top: 8px; border-top: 1px solid #2b3345; font-size: 13px; }
.sources p { margin: 0 0 4px; color: #9aa3b5; }
.sources a { color: var(--accent); display: block; text-decoration: underline; text-underline-offset: 2px; }
.typing { color: #9aa3b5; }
form { display: flex; gap: 8px; padding: 10px; border-top: 1px solid #262d3b; }
textarea { flex: 1; resize: none; height: 44px; max-height: 120px; padding: 10px; border-radius: 10px; overflow-y: auto;
  border: 1px solid #2b3345; background: #0d1118; color: inherit; font: inherit; line-height: 1.4; }
form button { border: 0; border-radius: 10px; padding: 0 14px; background: var(--accent); color: #0b0e14;
  font-weight: 600; cursor: pointer; font: inherit; }
form button:disabled { opacity: .5; cursor: default; }
.note { padding: 0 12px 10px; font-size: 12px; color: #7d8699; }
.sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
@media (max-width: 480px) {
  .wrap { right: 12px; bottom: 12px; }
  .panel { position: fixed; inset: 0; width: auto; height: auto; border-radius: 0; }
  .wrap.open .launcher { display: none; } /* the panel's \xD7 closes it */
}
@media (prefers-reduced-motion: reduce) { .launcher { transition: none; } .launcher:hover { transform: none; } }
`;var D='<svg width="26" height="26" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M4 5h16v11H8l-4 4V5z" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>';function n(e,t,l){let o=document.createElement(e);return t&&(o.className=t),l!==void 0&&(o.textContent=l),o}function $(e){let t=document.createElement("div");t.setAttribute("data-docs-chatbot","");let l=t.attachShadow({mode:"open"}),o=n("style");o.textContent=q(e.accent);let p=n("div","wrap"),r=n("button","launcher");r.type="button",r.innerHTML=D,r.setAttribute("aria-label",`Open ${e.title}`),r.setAttribute("aria-expanded","false"),r.setAttribute("aria-controls","dcw-panel");let i=n("div","panel");i.id="dcw-panel",i.hidden=!0,i.setAttribute("role","dialog"),i.setAttribute("aria-label",e.title);let b=n("div","head"),m=n("button",void 0,"\xD7");m.type="button",m.setAttribute("aria-label","Close chat"),b.append(n("span",void 0,e.title),m);let h=n("div","log");h.setAttribute("role","log"),h.setAttribute("aria-live","polite");let v=n("form"),A=n("label","sr","Your question");A.htmlFor="dcw-q";let u=n("textarea");u.id="dcw-q",u.maxLength=500,u.placeholder="Ask a question\u2026";let y=n("button",void 0,"Send");y.type="submit",v.append(A,u,y),i.append(b,h,v,n("p","note","Answers come from our help docs and may be incomplete.")),p.append(i,r),l.append(o,p),document.body.appendChild(t);let C=[],T=!1,L=!1;function w(){h.scrollTop=h.scrollHeight}function z(a){h.append(n("div","msg user",a)),w()}function S(a){let f=n("div","msg bot",a);return h.append(f),w(),f}function M(a,f){let d=f.map(s=>({...s,href:H(s.url)})).filter(s=>s.href);if(!d.length)return;let c=n("div","sources");c.append(n("p",void 0,"Sources"));for(let s of d){let x=n("a",void 0,`[${s.n}] ${s.title}`);x.href=s.href,x.target="_blank",x.rel="noopener noreferrer",c.append(x)}a.append(c),w()}function N(){p.classList.add("open"),i.hidden=!1,r.setAttribute("aria-expanded","true"),r.setAttribute("aria-label",`Close ${e.title}`),!T&&e.greeting&&(S(e.greeting),T=!0),u.focus()}function E(){p.classList.remove("open"),i.hidden=!0,r.setAttribute("aria-expanded","false"),r.setAttribute("aria-label",`Open ${e.title}`),r.focus()}return r.addEventListener("click",()=>i.hidden?N():E()),m.addEventListener("click",E),i.addEventListener("keydown",a=>{a.key==="Escape"&&E()}),u.addEventListener("keydown",a=>{a.key==="Enter"&&!a.shiftKey&&(a.preventDefault(),v.requestSubmit())}),v.addEventListener("submit",async a=>{a.preventDefault();let f=u.value.trim();if(!f||L)return;L=!0,y.disabled=!0,u.value="",z(f);let d=S("");d.classList.add("typing"),d.textContent="\u2026";let c="";try{let s=await fetch(`${e.api}/api/chat`,{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({question:f,history:C.slice(-6)})});if(!s.ok||!s.body){d.textContent=s.status===429?"Too many questions at once. Please wait a minute.":"Sorry, the chat is unavailable right now.";return}let x=s.body.getReader(),U=new TextDecoder,_=new k;for(;;){let{value:j,done:B}=await x.read();if(B)break;for(let g of _.push(U.decode(j,{stream:!0})))g.event==="delta"?(c||d.classList.remove("typing"),c+=g.data.text,d.textContent=c,w()):g.event==="replace"?(c=g.data.text,d.textContent=c):g.event==="sources"&&M(d,g.data.sources||[])}C.push({role:"user",content:f},{role:"assistant",content:c})}catch{d.textContent="Sorry, the connection dropped. Please try again."}finally{d.classList.remove("typing"),L=!1,y.disabled=!1,u.focus()}}),t.__ui={addBot:S,addSources:M},t}(()=>{let e=document.currentScript;if(!e||document.querySelector("[data-docs-chatbot]"))return;let t=e.dataset,l=()=>{var o,p;return $({api:O(e.src,(o=t.api)!=null?o:null),title:t.title||"Ask our docs",accent:/^#[0-9a-f]{3,8}$/i.test(t.accent||"")?t.accent:"#4fd1c5",greeting:(p=t.greeting)!=null?p:"Hi! Ask me anything about our product. I answer from the help docs."})};document.body?l():document.addEventListener("DOMContentLoaded",l)})();})();

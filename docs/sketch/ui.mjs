// Static markup only. Put user text in textContent or value, including on replay.
// The same shadow tree runs in the workshop and in a standalone CAD review.
const paths={
  close:'M6 6l12 12M6 18L18 6',
  copy:'M8 8h12v13H8z M15 5V3H4v13h1',
  pen:'M4 20l5-1L21 7l-4-4L5 15z M14 6l4 4 M5 15l4 4',
  pan:'M8 13V5a1.5 1.5 0 0 1 3 0v6-8a1.5 1.5 0 0 1 3 0v8-6a1.5 1.5 0 0 1 3 0v7-4a1.5 1.5 0 0 1 3 0v7a7 7 0 0 1-7 7h-1c-3 0-5-2-6-4l-3-6q1-2 3-1z',
  list:'M4 6h1m0 6H4m0 6h1M9 6h11M9 12h11M9 18h11',
  arrow:'M3 19C5 8 10 5 21 6 M15 2l6 4-5 6',
  erase:'M9 20l-6-6L14 3l7 7-10 10H9z M7 10l7 7 M10 20h11',
  undo:'M9 5L3 10l6 5 M4 10h10a5 5 0 010 10h-3',
  redo:'M15 5l6 5-6 5 M20 10H10a5 5 0 000 10h3',
  image:'M3 4h18v16H3z M3 16l5-5 5 5 3-3 5 5 M15 8.5a1.5 1.5 0 103 0a1.5 1.5 0 10-3 0',
  plus:'M12 5v14 M5 12h14',
  fit:'M4 9V4h5 M15 4h5v5 M20 15v5h-5 M9 20H4v-5',
  clear:'M3 6h18 M6 6l1 15h10l1-15 M9 6V3h6v3 M10 10v7 M14 10v7',
  check:'M4 12l5 5L20 6',
  share:'M12 15V3 M7 8l5-5 5 5 M5 12H3v9h18v-9h-2',
  download:'M12 3v12 M7 10l5 5 5-5 M4 16v5h16v-5'
}
export function icon(name) {
  return '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="'+paths[name]+'"/></svg>'
}

export function editorUI() {
  return `<style>
:host{
  --dark:#142f32;--teal:#075e53;--small:#506768;--rule:#d3deda;--white:#fff;
  --pad:max(10px,env(safe-area-inset-left),env(safe-area-inset-right));
  --shade:0 2px 6px #163c3410,0 12px 40px #163c3410;
  position:fixed;inset:0 auto auto 0;width:100%;height:100vh;height:100dvh;
  max-height:none;max-width:none;padding:0;margin:0;border:0;
  overflow:hidden;background:#f6f8f6;color:var(--dark);color-scheme:light;
  font:1rem/1.35 system-ui,sans-serif;overscroll-behavior:none
}
*{box-sizing:border-box}
[hidden]{display:none!important}
#app{height:100%;display:flex;flex-direction:column;isolation:isolate}
#app:focus,#sheet:focus{outline:none}
button,textarea{font:inherit;color:inherit}
button{border:none;background:none;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;
  font-weight:630;line-height:1.2;font-size:.92rem;min-height:48px;min-width:44px;
  padding:0 11px;gap:6px;border-radius:12px;touch-action:manipulation;-webkit-tap-highlight-color:transparent}
button svg{width:21px;height:21px;flex-shrink:0}
button:disabled{opacity:.37;cursor:default}
button:active:enabled{background:#dce7e5}
@media (hover:hover){button:hover:enabled{background:#edf4f2}}
button:focus-visible,textarea:focus-visible,canvas:focus-visible{outline:3px solid #bf6814;outline-offset:-3px}
button.primary{background:var(--teal);color:white;padding-inline:16px}
button.primary:hover:enabled,button.primary:active:enabled{background:#043f39}
button.danger{color:#aa2d24}
button.plain{border:1px solid var(--rule);background:white}
#bar,.row,.tools,.compose{display:flex;align-items:center;gap:6px}
#bar{padding:calc(7px + env(safe-area-inset-top)) var(--pad) 7px;background:white;border-bottom:1px solid var(--rule)}
#bar>div,#dialogTitle{flex:1;min-width:0}
#bar strong,#bar small,#noteText{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#bar strong{font-size:1.04rem;line-height:1.3;letter-spacing:-.02em}
#bar small,small{font-size:.83rem;color:var(--small)}
#copy{white-space:nowrap}
#clearAll{padding-inline:8px;gap:4px}
#clearAll svg{width:18px}
#board{position:relative;min-height:0;flex:1;overflow:hidden;user-select:none;-webkit-user-select:none}
#board canvas{position:absolute;inset:0;width:100%;height:100%}
#paper{touch-action:none;cursor:crosshair;-webkit-touch-callout:none}
#paper.pan{cursor:grab}
#paper.pan:active{cursor:grabbing}
#inking{pointer-events:none}
#tip,#toast,#fit{position:absolute;left:50%;transform:translateX(-50%);border-radius:24px;
  background:#ffffffec;box-shadow:0 2px 10px #173c3512;text-align:center;padding:8px 14px;
  width:max-content;max-width:94%;font-size:.87rem;font-weight:550;pointer-events:none;color:var(--small)}
#tip{top:12px}
#tip.picking{top:auto;bottom:10px;color:var(--colour)}
#toast{bottom:9px;color:white;background:#143f3c;z-index:3}
#fit{top:10px;left:auto;right:var(--pad);transform:none;pointer-events:auto;color:var(--teal)}
#dock{padding:8px var(--pad) max(10px,env(safe-area-inset-bottom));background:#fff;border-top:1px solid var(--rule)}
#dock>div{max-width:570px;margin:auto}
.compose{padding-bottom:7px;border-bottom:1px solid #e6ece9}
#notes{color:var(--teal);gap:6px;padding:0 8px;white-space:nowrap;border:1px solid var(--rule)}
#notes svg{width:18px}
#notes:after{content:"";width:6px;height:6px;margin:-3px 1px 0 2px;transform:rotate(45deg);border:solid currentColor;border-width:0 1.8px 1.8px 0}
#tabs{max-height:68dvh;overflow-y:auto;overscroll-behavior:contain}
#tabs button{width:100%;padding:10px 9px;justify-content:flex-start;gap:12px;min-height:56px;text-align:left}
#tabs button[aria-current]{background:#e9f1ee}
#tabs button span+span{flex:1;min-width:0;overflow-wrap:anywhere;line-height:1.4;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:3;overflow:hidden}
#tabs small{font-weight:500;white-space:nowrap}
#explain{min-width:0;flex:1;padding:7px 8px;background:#e9f1ee;justify-content:flex-start;gap:8px;text-align:left}
#explain svg{width:16px;height:16px;margin-left:auto;color:var(--teal)}
#noteText{font-weight:550;color:#335355}
#noteText:empty+svg{display:none}
#noteText:empty:after{content:"Explain marks"}
.number{display:grid;place-items:center;min-width:27px;height:27px;background:var(--colour);color:white;border-radius:50%;font-weight:710;font-size:.92rem}
#new{color:var(--teal);flex-shrink:0;padding:0 6px}
#pick{color:var(--teal);flex-shrink:0}
#pick[aria-pressed=true]{color:white;background:var(--colour);min-width:88px}
#borrow{width:100%;margin-top:5px;color:var(--teal)}
.tools{padding-top:7px;justify-content:space-between;gap:2px}
.tools button{flex-direction:column;gap:4px;flex:1;padding:6px 1px;min-height:52px;font-weight:600;font-size:.84rem}
.tools button[aria-pressed=true]{background:#eef1f0;color:var(--teal)}
.tools :is(#pen,#arrow)[aria-pressed=true]{color:var(--colour);background:color-mix(in srgb,var(--colour) 9%,white)}
.tools i{height:28px;border-right:1px solid var(--rule);margin:0 2px}
#panel{position:absolute;inset:0;background:#0d252960;display:flex;align-items:end;justify-content:center;z-index:2}
#sheet{background:white;padding:13px 18px max(16px,env(safe-area-inset-bottom));border-radius:20px 20px 0 0;
  width:min(580px,100%);max-height:96%;overflow:auto;overscroll-behavior:contain;box-shadow:var(--shade)}
#dialogTitle{font-size:1.18rem;letter-spacing:-.02em;margin:0}
#edit textarea,#restore textarea,#overflowNotes,#manual{resize:vertical;width:100%;display:block;min-height:94px;max-height:32dvh;line-height:1.5;
  border:1px solid #99aeab;border-radius:10px;padding:12px;background:white;margin:10px 0}
#manual{height:225px}
#edit .row,#export .row{justify-content:space-between;flex-wrap:wrap}
#edit .row button{flex-grow:0}
#preview{display:block;width:100%;padding:0;max-height:64dvh;min-height:110px;overflow:auto;overscroll-behavior:contain;background:#edf1ef;
  border:1px solid var(--rule);border-radius:12px;margin:6px auto 12px;cursor:zoom-in}
#preview canvas{width:100%;height:auto;display:block}
#imageKind:has(#frameOnly[aria-pressed=true])+#preview[aria-pressed=false] canvas{
  max-height:inherit;object-fit:contain}
#preview[aria-pressed=true]{cursor:zoom-out}
#preview[aria-pressed=true] canvas{width:165%}
#sheet:has(#export:not([hidden])){display:flex;flex-direction:column}
#export{display:flex;flex-direction:column;min-height:0}
#sheet>.row,#export>:not(#preview),#answer{flex-shrink:0}
#export .row button{flex:1}
#imageKind{border-radius:10px;display:flex;background:#edf1ef;padding:3px;gap:3px;margin-top:6px}
#imageKind button{flex:1;min-height:40px;font-size:.86rem}
#imageKind button[aria-pressed=true]{background:white;color:var(--teal);box-shadow:0 1px 3px #142f3220}
@media(max-width:470px){
  #clearAll svg,#copy svg{display:none}
  #copy{padding-inline:12px}
  #notes svg{display:none}
  #export .row:has(#native:not([hidden])) button{padding-inline:6px;min-width:0;font-size:.88rem}
  #export .row:has(#native:not([hidden])) .plain svg{display:none}
}
#export small{display:block;margin:10px auto 0}
#back{width:100%;margin-top:12px;background:#e6f4f0;color:var(--teal)}
#answer{margin:8px 0;overflow-wrap:anywhere}
@media(min-width:700px) and (min-height:520px) {
  #bar{padding-inline:24px}
  #dock{padding-block:11px 14px}
  #sheet{border-radius:20px;align-self:center}
}
@media(max-width:390px) {
  .tools i{display:none}
  .tools button{min-width:0;font-size:.78rem}
  #bar{gap:1px}
  #copy{padding-inline:12px;font-size:.86rem}
  #bar strong{font-size:.96rem}
  #new{padding-inline:4px}
  #notes:not([hidden])~#new span{display:none}
  #notes,#pick{padding-inline:5px}
  #notes:not([hidden])~#pick{font-size:.83rem}
  #explain{gap:5px}
  #noteText:empty:after{content:"Explain"}
}
@media(max-width:350px) {
  #bar small,#noteText+svg{display:none}
  #bar strong{font-size:.89rem}
  #copy{padding-inline:8px}
  #clearAll{padding-inline:5px}
  #dock{padding-inline:max(4px,env(safe-area-inset-left))}
  .tools{gap:0}
}
@media(max-width:350px),(max-height:520px) and (min-width:560px){
  #bar #title{font-size:0}
  #title:before{content:"Sketch";font-size:.87rem}
}
@media(max-height:520px) and (min-width:560px) {
  #app{display:grid;grid-template-columns:1fr minmax(268px,32%);grid-template-rows:auto minmax(0,1fr)}
  #board{grid-column:1;grid-row:1/3}
  #bar,#dock{grid-column:2;padding:6px 8px;border-left:1px solid var(--rule)}
  #bar{grid-row:1;gap:2px}
  #bar strong{font-size:.89rem}
  #bar small,#copy svg,#clearAll svg,.tools i,#notes svg{display:none}
  #copy{padding:0 9px;font-size:.86rem}
  #clearAll{padding-inline:4px;font-size:.85rem}
  #dock{overflow:auto;border-top:none;grid-row:2}
  #notes:not([hidden])~#new span,#explain svg{display:none}
  #explain{gap:5px;padding:5px}
  #notes,#pick{font-size:.8rem;padding-inline:4px}
  #notes:after{display:none}
  #noteText:empty:after{content:"Explain"}
  .tools{display:grid;grid-template-columns:repeat(4,1fr)}
  .tools #image{grid-column:span 2}
  #sheet{max-height:100%}
  #sheet:has(#export:not([hidden])){
    display:grid;grid-template-columns:minmax(0,1fr) 184px;gap:5px 15px;align-items:center;
    padding:10px 15px;width:min(760px,100%);height:100%;border-radius:0
  }
  #sheet:has(#export:not([hidden]))>*{grid-column:2}
  #export{display:contents}
  #preview{grid-column:1;grid-row:1/7;max-height:calc(100dvh - 22px);margin:0}
  #imageKind{grid-column:2}
  #imageKind button{padding-inline:3px;font-size:.78rem}
  #export .row{grid-column:2;flex-direction:column;align-items:stretch}
  #back,#answer{grid-column:2;margin:0}
  #export small{display:none}
  #dialogTitle{font-size:1rem}
}
</style>
<div id="app" tabindex="-1" autofocus>
  <div id="bar">
    <button id="leave" aria-label="Close sketch" title="Close sketch">${icon('close')}</button>
    <div><strong id="title"></strong><small id="subtitle"></small></div>
    <button id="clearAll" class="danger" title="Clear all marks and notes" aria-label="Clear sketch">${icon('clear')} Clear</button>
    <button id="copy" class="primary">${icon('copy')} Copy for chat</button>
  </div>
  <div id="board">
    <canvas id="paper" tabindex="0" aria-label="Draw on the sheet. Use two fingers to zoom or pan."></canvas>
    <canvas id="inking" aria-hidden="true"></canvas>
    <div id="tip"></div>
    <button id="fit" hidden>${icon('fit')} Fit</button>
    <div id="toast" role="status" hidden></div>
  </div>
  <div id="dock">
    <div class="compose">
      <button id="explain"><span class="number" id="number"></span><span id="noteText"></span>${icon('pen')}</button>
      <button id="notes" aria-haspopup="dialog" hidden>${icon('list')} <span></span></button>
      <button id="new" aria-label="New note">${icon('plus')} <span>New note</span></button>
      <button id="pick" hidden>Pick marks</button>
    </div>
    <div class="tools" role="group" aria-label="Drawing tools">
      ${['pen','arrow','erase','pan','undo','redo','image'].map((name,i)=>
        (i===4||i===6?'<i></i>':'')+'<button id="'+name+'">'+icon(name)+name[0].toUpperCase()+name.slice(1)+'</button>').join('')}
    </div>
  </div>
  <div id="panel" hidden>
    <div id="sheet" role="dialog" aria-modal="true" tabindex="-1" aria-labelledby="dialogTitle">
      <div class="row"><span id="editNumber" class="number"></span><h2 id="dialogTitle"></h2>
        <button id="cancel" aria-label="Close panel">${icon('close')}</button></div>
      <div id="tabs" role="group" aria-label="Select a note" hidden></div>
      <form id="edit">
        <textarea id="words" rows="3" aria-label="Note" placeholder="What should change or stay the same?"></textarea>
        <div class="row">
          <button type="button" class="danger" id="remove">${icon('clear')} <span></span></button>
          <button class="primary" type="submit">${icon('check')} Done</button>
        </div>
        <button type="button" class="plain" id="borrow">Pick marks from other notes</button>
      </form>
      <div id="export" hidden>
        <div id="imageKind" role="group" aria-label="Image content" hidden>
          <button id="frameOnly">Frame + marks</button>
          <button id="withNotes">With notes</button>
        </div>
        <button id="preview" title="Enlarge image" aria-pressed="false"></button>
        <div class="row">
          <button id="native" class="primary" hidden>${icon('share')} Share</button>
          <button id="save" class="plain">${icon('download')} Download image</button>
          <button id="png" class="plain" hidden>${icon('copy')} Copy image</button>
        </div>
        <small id="imageHelp"></small>
        <textarea id="overflowNotes" hidden readonly aria-label="Full notes outside the PNG"></textarea>
        <div id="restore" hidden>
          <textarea aria-label="Paste full sketch message" placeholder="Paste the whole chat message to restore notes"></textarea>
          <button type="button">Restore notes</button>
        </div>
        <button id="back" hidden>${icon('pen')} Continue drawing</button>
      </div>
      <p id="answer" role="status"></p>
      <textarea id="manual" readonly hidden aria-label="Sketch text to copy"></textarea>
    </div>
  </div>
</div>`
}

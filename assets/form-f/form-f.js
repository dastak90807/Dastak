// Form F fill-and-print tool. Everything runs in the visitor's browser: nothing typed is sent or saved,
// except the facilitator's own name and mobile number on the facilitator page.
(function(){
const F={"1": {"x": 253.4, "b": 91.85, "w": 281.7, "c": 258.9}, "2": {"x": 253.4, "b": 107.55, "w": 281.7, "c": 258.9}, "3": {"x": 355.0, "b": 123.25, "w": 180.1, "c": 360.5}, "4": {"x": 96.2, "b": 138.95, "w": 438.9, "c": 101.7}, "5": {"x": 96.2, "b": 154.65, "w": 279.3, "c": 101.7}, "6": {"x": 441.0, "b": 154.65, "w": 94.1, "c": 446.5}, "7": {"x": 177.6, "b": 179.8, "w": null, "c": 183.1}, "8": {"x": 202.1, "b": 179.8, "w": null, "c": 207.5}, "9": {"x": 226.5, "b": 179.8, "w": null, "c": 232.0}, "10": {"x": 248.3, "b": 179.8, "w": null, "c": 256.4}, "11": {"x": 272.7, "b": 179.8, "w": null, "c": 280.8}, "12": {"x": 321.5, "b": 179.8, "w": null, "c": 329.6}, "13": {"x": 345.9, "b": 179.8, "w": null, "c": 354.0}, "14": {"x": 370.4, "b": 179.8, "w": null, "c": 378.4}, "15": {"x": 394.8, "b": 179.8, "w": null, "c": 402.9}, "16": {"x": 419.2, "b": 179.8, "w": null, "c": 427.3}, "17": {"x": 443.6, "b": 179.8, "w": null, "c": 451.7}, "18": {"x": 468.1, "b": 179.8, "w": null, "c": 476.1}, "19": {"x": 516.9, "b": 179.8, "w": null, "c": 525.0}, "20": {"x": 177.9, "b": 209.85, "w": 129.4, "c": 186.0}, "21": {"x": 428.7, "b": 209.85, "w": 106.4, "c": 436.8}, "22": {"x": 177.9, "b": 225.55, "w": 129.4, "c": 186.0}, "23": {"x": 453.2, "b": 225.55, "w": 81.9, "c": 461.3}, "24": {"x": 177.9, "b": 241.25, "w": 129.4, "c": 186.0}, "25": {"x": 453.2, "b": 241.25, "w": 81.9, "c": 461.3}, "26": {"x": 324.9, "b": 256.95, "w": 210.2, "c": 333.0}, "27": {"x": 177.9, "b": 272.65, "w": 357.2, "c": 186.0}, "28": {"x": 177.9, "b": 288.35, "w": 357.2, "c": 186.0}, "29": {"x": 177.9, "b": 304.05, "w": 129.4, "c": 186.0}, "30": {"x": 416.4, "b": 304.05, "w": 118.7, "c": 424.5}, "31": {"x": 264.8, "b": 319.75, "w": 42.6, "c": 272.8}, "32": {"x": 441.0, "b": 319.75, "w": 94.1, "c": 449.1}, "33": {"x": 367.3, "b": 335.45, "w": 167.8, "c": 375.4}, "34": {"x": 367.3, "b": 351.15, "w": 167.8, "c": 375.4}, "35": {"x": 391.9, "b": 366.85, "w": 143.2, "c": 399.9}, "36": {"x": 264.8, "b": 410.35, "w": 270.4, "c": 272.8}, "37": {"x": 201.3, "b": 426.05, "w": 73.4, "c": 209.4}, "38": {"x": 465.5, "b": 426.05, "w": 45.0, "c": 473.6}, "39": {"x": 157.2, "b": 439.05, "w": 117.4, "c": 165.3}, "40": {"x": 428.7, "b": 439.05, "w": 81.8, "c": 436.8}, "41": {"x": 157.2, "b": 452.05, "w": 117.4, "c": 165.3}, "42": {"x": 416.4, "b": 452.05, "w": 94.1, "c": 424.5}, "43": {"x": 157.2, "b": 465.05, "w": 117.4, "c": 165.3}, "44": {"x": 416.4, "b": 465.05, "w": 94.1, "c": 424.5}, "45": {"x": 253.4, "b": 480.75, "w": 281.7, "c": 261.5}, "46": {"x": 177.9, "b": 509.3, "w": 357.2, "c": 186.0}, "47": {"x": 157.2, "b": 553.55, "w": 117.4, "c": 165.3}, "48": {"x": 441.0, "b": 553.55, "w": 94.1, "c": 449.1}, "49": {"x": 311.4, "b": 569.25, "w": 223.8, "c": 319.4}, "50": {"x": 201.3, "b": 584.95, "w": 333.8, "c": 209.4}, "51": {"x": 355.0, "b": 752.25, "w": 180.1, "c": 363.1}};
const panel=document.getElementById('ff-panel'),view=document.getElementById('ff-view'),ov=document.getElementById('ff-ov');
if(!panel)return;
const sheet=document.getElementById('ff-sheet'),print=document.getElementById('ff-print');
const M=JSON.parse(document.getElementById('ff-messages').textContent);
const fac=panel.dataset.mode==='facilitator';
const base='/assets/form-f/',own=fac?base+'fac/':base;
// group key, open, fields: [key, form field number(s), type]
const G=[['owner',1,[['name',1],['father',2],['addr',[3,4,5],'area'],['phone',6,'tel'],['cnic',null,'cnic']]],
['vehicle',1,[['cls',20],['body',21],['maker',22],['year',23,'num'],['colour',24],['cyl',25,'num'],['wb',26],['chassis',27],['engine',28],['hp',29],['fuel',30],['seat',31,'num'],['unl',32],['own',33],['use',34],['prev',35]]],
['transport',0,[['tyres',36],['laden',37],['l1',39],['l2',41],['l3',43],['axw',38],['a1',40],['a2',42],['a3',44]]],
['trailer',0,[['tbody',47],['tunl',48],['ttyre',49],['taxle',50]]],
['hirep',0,[['hire',51]]]];
if(fac)G.push(['fac',0,[['fname',null,'fac'],['fphone',null,'fac']]]);
// English suggestions only; anything else can still be typed
const LISTS={cls:['Motor Cycle','Motor Car','Jeep','Pickup','Rickshaw','Tractor','Bus','Truck'],body:['Solo','Sedan','Hatchback','Station Wagon','Open','Closed'],maker:['Honda','Suzuki','Toyota','Yamaha','United','Road Prince','Hyundai','Kia','Changan'],colour:['Black','White','Red','Blue','Silver','Grey'],fuel:['Petrol','Diesel','CNG','LPG','Electric','Hybrid'],own:['Private','Government','Semi-Government']};
const el=(tag,cls,text)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e};
const $=id=>document.getElementById('ff-'+id);
for(const [g,open,list] of G){
  const d=el('details','ff-group');d.open=!!open;d.appendChild(el('summary','',M.groups[g]));
  for(const [k,n,x] of list){
    const lab=el('label','',M.labels[k]);lab.htmlFor='ff-'+k;d.appendChild(lab);
    const i=el(x==='area'?'textarea':'input');i.id='ff-'+k;i.dir='ltr';i.autocomplete='off';i.spellcheck=false;
    if(x==='area')i.rows=3;
    if(x==='tel'||k==='fphone')i.inputMode='tel';
    if(x==='num'||x==='cnic')i.inputMode='numeric';
    if(x==='cnic')i.placeholder='12345-1234567-1';else if(k!=='hp')i.className='ff-up';
    d.appendChild(i);
    if(LISTS[k]){const l=el('datalist');l.id='ff-'+k+'L';for(const v of LISTS[k]){const o=el('option');o.value=v;l.appendChild(o)}i.setAttribute('list',l.id);d.appendChild(l)}
    if(M.hints[k]){const h=el('p','ff-hint',M.hints[k]);h.id='ff-'+k+'H';i.setAttribute('aria-describedby',h.id);d.appendChild(h)}
  }
  if(g==='fac')d.appendChild(el('p','ff-hint',M.facNote));
  panel.appendChild(d);
}
const check=el('div','ff-check');check.appendChild(el('b','',M.checkTitle));const checks=el('div');check.appendChild(checks);panel.appendChild(check);
const warn=el('p','ff-warn');warn.setAttribute('role','alert');panel.appendChild(warn);
const inapp=el('p','ff-inapp',M.inapp);inapp.hidden=!/FBAN|FBAV|FB_IAB|Instagram|TikTok|BytedanceWebview|musical_ly|Line\/|; wv\)/i.test(navigator.userAgent);panel.appendChild(inapp);
const acts=el('div','ff-actions');
const button=(id,cls,text)=>{const b=el('button',cls,text);b.type='button';b.id='ff-'+id;acts.appendChild(b);return b};
const dl=button('dl','btn g',M.download),pr=button('pr','btn o',M.print),cl=button('cl','btn o',M.clear);
panel.appendChild(acts);
panel.appendChild(el('p','ff-hint',M.printHint));
panel.appendChild(el('p','ff-trust',fac?M.trustFac:M.trust));

const clean=s=>s.replace(/[‘’]/g,"'").replace(/[“”]/g,'"').replace(/[–—]/g,'-').toUpperCase().replace(/[^\x20-\x7E\n]/g,'');
const foreign=s=>/[^\x20-\x7E\n\r\t‘’“”–—]/.test(s);
const mc=document.createElement('canvas').getContext('2d');
const width=(t,s)=>{mc.font='100px FFSerif';return mc.measureText(t).width*s/100};
function fit(t,w){let s=11;while(s>6&&width(t,s)>w)s-=.25;return {s,over:width(t,s)>w}}
function wrap(t,ws){ // address over three lines
  for(let s=11;s>=6;s-=.25){const words=t.split(/\s+/).filter(Boolean),out=[];let i=0;
    for(const w of ws){let line='';while(i<words.length&&width((line?line+' ':'')+words[i],s)<=w){line+=(line?' ':'')+words[i++]}out.push(line)}
    if(i>=words.length)return {s,out,over:false};
    if(s<=6)return {s,out,over:true};}}
function layout(){
  const items=[],bad=[];
  for(const [,, list] of G)for(const [k,n,x] of list){
    if(x==='fac')continue;
    const raw=$(k).value,label=M.labels[k];
    if(x!=='cnic'&&foreign(raw))bad.push(M.english+' '+label);
    let v=clean(raw).trim();if(k==='hp')v=v.replace(/KW(?![A-Z])/g,'kW').replace(/CC(?![A-Z])/g,'cc');
    if(!v)continue;
    if(x==='cnic'){const d=v.replace(/\D/g,'').slice(0,13),slots=[7,8,9,10,11,12,13,14,15,16,17,18,19];[...d].forEach((c,i)=>items.push({t:c,x:F[slots[i]].c,b:F[slots[i]].b,s:12,mid:true,bold:true}));if(d.length<13)bad.push(M.cnicShort);continue}
    if(x==='area'){const r=wrap(v.replace(/\n/g,' '),n.map(i=>F[i].w));r.out.forEach((t,j)=>t&&items.push({t,x:F[n[j]].x,b:F[n[j]].b,s:r.s}));if(r.over)bad.push(M.tooLong+' '+label);continue}
    const f=F[n],r=fit(v,f.w);if(r.over)bad.push(M.tooLong+' '+label);items.push({t:v,x:f.x,b:f.b,s:r.s});
  }
  if(fac){const name=clean($('fname').value).trim(),ph=clean($('fphone').value).trim();
    if(name||ph){items.push({t:'Facilitated by: Maryam Ki Dastak, Govt of Punjab',x:297.65,b:815,s:9,mid:true});
      items.push({t:'Facilitator: '+name+(ph?'   Mobile: '+ph:''),x:297.65,b:827,s:9,mid:true});}}
  return {items,bad};
}
function draw(){
  const {items,bad}=layout();ov.textContent='';
  for(const i of items){const e=document.createElementNS('http://www.w3.org/2000/svg','text');e.textContent=i.t;e.setAttribute('x',i.x);e.setAttribute('y',i.b);e.setAttribute('font-size',i.s);if(i.mid)e.setAttribute('text-anchor','middle');if(i.bold)e.setAttribute('font-weight','bold');ov.appendChild(e)}
  warn.textContent=bad.join('. ');
  checks.textContent='';for(const k of ['cnic','engine','chassis']){const d=el('div','',M.check[k]+': ');const b=el('bdi','',clean($(k).value).trim()||M.notFilled);d.appendChild(b);checks.appendChild(d)}
  // a copy of the sheet sits directly under <body>, so printing shows the form only (also with Ctrl+P)
  const copy=sheet.cloneNode(true);copy.removeAttribute('id');for(const e of copy.querySelectorAll('[id]'))e.removeAttribute('id');print.textContent='';print.appendChild(copy);
}
panel.addEventListener('input',e=>{
  const t=e.target;
  if(t.id==='ff-cnic'){ // keep the cursor where the visitor is typing
    const before=t.value.slice(0,t.selectionStart).replace(/\D/g,'').length;
    const d=t.value.replace(/\D/g,'').slice(0,13),v=[d.slice(0,5),d.slice(5,12),d.slice(12)].filter(Boolean).join('-');
    if(v!==t.value){t.value=v;let pos=0,n=0;while(pos<v.length&&n<before){if(/\d/.test(v[pos]))n++;pos++}t.setSelectionRange(pos,pos)}
  }
  if(t.id==='ff-fname'||t.id==='ff-fphone'){try{localStorage.setItem(t.id,t.value)}catch(_){}}
  draw();
});
panel.addEventListener('submit',e=>e.preventDefault());
if(fac)for(const k of ['fname','fphone'])try{$(k).value=localStorage.getItem('ff-'+k)||''}catch(_){}
const applicant=()=>[...panel.querySelectorAll('input,textarea')].filter(e=>e.id!=='ff-fname'&&e.id!=='ff-fphone');
addEventListener('beforeunload',e=>{if(applicant().some(i=>i.value.trim())){e.preventDefault();e.returnValue=''}});

const loading={};
const js=u=>loading[u]||(loading[u]=new Promise((ok,no)=>{const s=document.createElement('script');s.src=u;s.onload=ok;s.onerror=()=>{s.remove();delete loading[u];no(new Error(u))};document.head.appendChild(s)}));
const get=async u=>{const r=await fetch(u);if(!r.ok)throw new Error(u);return r.arrayBuffer()};
const libs=async()=>{await js(base+'pdf-lib.min.js?v=1');await js(base+'fontkit.umd.min.js?v=1')};
async function makePDF(){
  await libs();
  const doc=await PDFLib.PDFDocument.load(await get(own+'blank.pdf?v=1'));doc.registerFontkit(fontkit);
  const font=await doc.embedFont(await get(base+'LiberationSerif-Regular.ttf'),{subset:false});
  const bold=await doc.embedFont(await get(base+'LiberationSerif-Bold.ttf'),{subset:false});
  const p=doc.getPage(0),H=p.getHeight();
  for(const i of layout().items){const f=i.bold?bold:font;const x=i.mid?i.x-f.widthOfTextAtSize(i.t,i.s)/2:i.x;p.drawText(i.t,{x,y:H-i.b,size:i.s,font:f})}
  return doc.save();
}
const ok=()=>{const b=layout().bad;return !b.length||confirm(b.join('\n')+'\n\n'+M.confirmBad)};
dl.onclick=async()=>{
  if(!ok())return;dl.disabled=true;
  try{const data=await makePDF(),u=URL.createObjectURL(new Blob([data],{type:'application/pdf'})),a=el('a');a.href=u;
    const n=clean($('name').value).trim().replace(/[^A-Z0-9]+/g,'_').replace(/^_|_$/g,'');a.download='Form-F'+(n?'-'+n:'')+'-Dastak-90807.pdf';
    document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),30000);
  }catch(e){alert(M.pdfError)}
  dl.disabled=false;
};
pr.onclick=()=>{if(ok())window.print()};
cl.onclick=()=>{if(!confirm(M.confirmClear))return;for(const e of applicant())e.value='';draw()};

// phones: one button to jump between the boxes and the filled form
const jump=document.getElementById('ff-jump');
let onForm=false;
if('IntersectionObserver' in window)new IntersectionObserver(es=>{onForm=es[0].isIntersecting;jump.textContent=onForm?M.back:M.see},{rootMargin:'0px 0px -40% 0px'}).observe(view);
jump.textContent=M.see;
jump.onclick=()=>(onForm?panel:view).scrollIntoView({behavior:'smooth',block:'start'});

addEventListener('load',()=>setTimeout(()=>libs().then(()=>get(own+'blank.pdf?v=1')).catch(()=>{}),1500));
draw();if(document.fonts){document.fonts.load('11px FFSerif').then(draw);document.fonts.load('bold 12px FFSerif').then(draw)}
})();

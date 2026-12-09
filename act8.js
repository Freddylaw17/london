/* London Data round 8 (8 Dec 2026): actuarial review steps 2-4.
   2. Method: London total of Sunday attendance as an expected value with a range.
   3. Church card: estimates outside the Church of England shown as a size band, marked low confidence.
   4. Ward card: "By 2041" adds a slower-delivery case (half of projected growth arrives).
   Loaded after ur7.js / bar9.js. */
(function(){try{
const N=x=>Number(x).toLocaleString('en-GB');
const st=document.createElement('style');st.textContent='.atg.lowc{background:#fff4d6;color:#7a4b00;border:1px solid #e0b860}.act8n{margin-top:4px;font-size:12px;color:var(--muted,#555)}.uxact8{margin-top:4px}';document.head.appendChild(st);

/* ---- step 3: credibility labels ---- */
const Z={'Church of England':.88,'Pentecostal':.45,'Charismatic / new church networks':.45,'Independent evangelical':.38,'Baptist':.25,'Methodist':.32,'United Reformed Church':.32,'Presbyterian & Reformed':.32,'Lutheran':.32};
const ABND=[['under 50',0,50],['50–149',50,150],['150–299',150,300],['300–599',300,600],['600 or more',600,1e9]];
const band=m=>(ABND.find(b=>m>=b[1]&&m<b[2])||ABND[0])[0];
if(typeof attline==='function'){const _al=attline;
 attline=function(d){const a=d&&d.att;let h=_al.apply(this,arguments);
  if(!a||a.t!=='Estimated')return h;
  const g=d.denom_group||d.dg||'';if(g==='Church of England')return h;
  const z=Z[g];
  h=h.replace(/Sunday attendance: <b>about [\d,]+<\/b> <span class="atg est">Estimated<\/span>/,
   `Sunday attendance: <b>${band(a.mid)}</b> <span class="atg est">Estimated</span> <span class="atg lowc" title="Few churches of this kind publish attendance">Low confidence</span>`);
  const why=z?`Only a few ${g==='Charismatic / new church networks'?'Pentecostal and Charismatic':g} churches in London publish their attendance, so the estimate leans on Church of England examples (credibility ${z.toFixed(2)} on a 0–1 scale). Read it as a size band; the middle of the range is about ${N(a.mid)}.`
   :`Few or no churches of this kind in London publish attendance alongside their accounts, so the estimate rests on other traditions' figures. Read it as a size band; the middle of the range is about ${N(a.mid)}.`;
  return h.replace(/(<div class="ats">)/,`$1${why} `)}}

/* ---- step 2: totals in Method ---- */
const TOT=`<p id="act8tot"><b>Adding the figures up (checked 8 Dec 2026).</b> The middle figures shown on each card are medians: half of real churches would sit above, half below. Because the misses on the high side are larger than on the low side, adding up medians understates the total by about 16%. Allowing for that, the 1,975 estimated churches add up to about <b>204,000</b> on a usual Sunday (likely range 187,000–224,000), and with the 224 reported figures (47,500) the churches in this index come to about <b>250,000</b> (likely range about 210,000–300,000 once differences in what churches count, such as adults only or all ages, are allowed for). Adding up each card's low and high figures (75,000–382,000) is not a valid range for the total. Pentecostal estimates, which have run about a quarter too low, are not corrected here, so the true total is more likely above the middle figure than below it.</p>
<p id="act8cred"><b>Confidence by tradition.</b> The method was tested on 153 churches, 114 of them Church of England. A standard credibility check (Bühlmann) gives the Church of England group a weight of 0.88 out of 1; every other tradition has 5 to 12 test churches and a weight of 0.25 to 0.45, too few to judge on its own. Splitting the estimate by tradition did not make it more accurate. So for churches outside the Church of England the card now shows a size band marked "Low confidence" instead of a single number. In the test, the error for those groups ranged from 25% to 52% and the true figure fell inside the stated range only 52% to 92% of the time (Church of England: 34% and 80%).</p>`;
const putTot=()=>{const h=document.getElementById('attmethod');if(!h||document.getElementById('act8tot'))return;
 let p=h.nextElementSibling,last=null;while(p&&!/^(H2|H3|SECTION)$/.test(p.tagName)){last=p;p=p.nextElementSibling}
 (last||h).insertAdjacentHTML('afterend',TOT)};
putTot();{const ai=document.getElementById('aboutIn');if(ai)new MutationObserver(putTot).observe(ai,{childList:true})}

/* ---- step 4: slower growth case on ward cards ---- */
const U=window.UR7,R=U&&U.m&&U.m.R;
if(typeof WD!=='undefined'&&R){
 WD.forEach(w=>{if(w.p41g==null||w.new41==null)return;const p21=w.p41g-w.new41;w.gr41x=p21>0?w.new41/p21:0;
  w.needSlow=Math.max(0,Math.ceil((w.p41g-w.new41/2)/R)-(w.chc||0))});
 const tot=WD.reduce((t,w)=>t+(w.needSlow||0),0);
 if(typeof WM!=='undefined'&&WM.need41&&!/half of the projected/.test(WM.need41.src))WM.need41.src+=' If only half of the projected growth arrives by 2041 (as happened within 8 to 9 years in past fast-growing areas of London), the London total would be about '+N(tot)+'.';
 const deco=c=>{const w=WD.find(x=>x.c===c),ci=document.querySelector('#card .card-in');if(!w||!ci||ci.querySelector('.uxact8'))return;
  if(!(w.new41>=500&&w.gr41x>=.2))return;
  const b=[...ci.querySelectorAll('.uxg41')].find(e=>/By 2041/.test(e.textContent));if(!b)return;
  const r10=v=>N(Math.round(v/10)*10);
  b.insertAdjacentHTML('beforeend',`<p class="uxact8"><b>If building is slower:</b> in past fast-growing areas of London only about half of the projected growth arrived within 8 to 9 years. With half (+${r10(w.new41/2)} residents), about <b>${N(w.needSlow)}</b> more church${w.needSlow===1?'':'es'} would match the London average${w.needSlow!==w.need41?` instead of ${N(w.need41||0)}`:''}.</p>`);
  if(typeof fitCard==='function')try{fitCard()}catch(e){}};
 if(typeof wardCard==='function'){const _wc=wardCard;wardCard=function(c){const r=_wc.apply(this,arguments);try{deco(c)}catch(e){console.warn('act8 card',e)}return r}}
}
}catch(e){console.warn('act8',e)}})();

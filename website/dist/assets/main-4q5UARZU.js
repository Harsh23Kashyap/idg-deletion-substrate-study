(function(){const e=document.createElement("link").relList;if(e&&e.supports&&e.supports("modulepreload"))return;for(const l of document.querySelectorAll('link[rel="modulepreload"]'))i(l);new MutationObserver(l=>{for(const o of l)if(o.type==="childList")for(const h of o.addedNodes)h.tagName==="LINK"&&h.rel==="modulepreload"&&i(h)}).observe(document,{childList:!0,subtree:!0});function a(l){const o={};return l.integrity&&(o.integrity=l.integrity),l.referrerPolicy&&(o.referrerPolicy=l.referrerPolicy),l.crossOrigin==="use-credentials"?o.credentials="include":l.crossOrigin==="anonymous"?o.credentials="omit":o.credentials="same-origin",o}function i(l){if(l.ep)return;l.ep=!0;const o=a(l);fetch(l.href,o)}})();async function Z(){const t=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!t.ok)throw new Error(`HTTP ${t.status}`);const e=await t.json();if(e.schema!==1||!Array.isArray(e.claims))throw new Error("unexpected data shape");return e}function W(t,e,a,i){const l={schema:1,package_version:a.package_version,data_sha256:a.data_sha256,claim_ids:i,exported_at:new Date().toISOString(),...e},o=new Blob([JSON.stringify(l,null,1)],{type:"application/json"}),h=document.createElement("a");h.href=URL.createObjectURL(o),h.download=t,h.click(),URL.revokeObjectURL(h.href)}function K(t,e){try{const a=localStorage.getItem(t);if(!a)return e;const i=JSON.parse(a);return typeof i=="object"&&i!==null?{...e,...i}:e}catch{return e}}function V(t,e){try{localStorage.setItem(t,JSON.stringify(e))}catch{}}const j="idg-substrate-bench",I=document.querySelector("#status"),F=document.querySelector("#error"),m=document.querySelector("#app"),r=t=>t.replace(/[&<>"]/g,e=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[e]),u=t=>t.toFixed(3),f=t=>t.del_zero_IG-t.del_zero_IDG,b=t=>t.del_blur_IG-t.del_blur_IDG,v=t=>t.replace(/\.JPEG$/,"");function X(t){const e=new Map(t.claims.map(l=>[l.id,l])),a=l=>{const o=e.get(l);if(!o)throw new Error(`claim ${l} missing`);return o};return{get:a,v:(l,o)=>`<span class="num">${r(a(l).display_values[o])}</span>`}}function N(t,e){if(!t)return"";const a=[["Zero fill, IG",t.del_zero_IG],["Zero fill, IDG",t.del_zero_IDG],["Blur fill, IG",t.del_blur_IG],["Blur fill, IDG",t.del_blur_IDG]];return`<ul class="strip" aria-label="${r(e)}">${a.map(([i,l])=>`
    <li class="tile"><span class="swatch" aria-hidden="true" style="background: rgba(var(--tile-deep), ${Math.max(.06,Math.min(1,l)).toFixed(3)})"></span>
    <span class="name">${i}</span><span class="num">${u(l)}</span></li>`).join("")}</ul>`}function Y(t){const e=a=>t.reduce((i,l)=>i+l[a],0)/t.length;return{file:"cohort mean",wnid:"",class_name:"all classes",rank:0,del_zero_IG:e("del_zero_IG"),del_zero_IDG:e("del_zero_IDG"),del_blur_IG:e("del_blur_IG"),del_blur_IDG:e("del_blur_IDG"),early_rise_ge_0_8:t.every(a=>a.early_rise_ge_0_8)}}function Q(t){const{get:e,v:a}=X(t),i=t.cases,l=i.find(s=>s.file===t.saved_case),o=[...new Map(i.map(s=>[s.wnid,s.class_name])).entries()],h=K(j,{classFilter:"all",compareTo:"mean"});h.classFilter!=="all"&&!o.some(([s])=>s===h.classFilter)&&(h.classFilter="all"),h.compareTo!=="mean"&&!i.some(s=>s.file===h.compareTo)&&(h.compareTo="mean");let n=l;m.innerHTML=`
  <div class="hero">
    <div>
      <h1>Does the IDG deletion lead depend on what fills the deleted pixels?</h1>
      <p>Integrated Decision Gradients (IDG) is an attribution method for image classifiers. Its paper reports that it beats Integrated Gradients (IG) on the RISE deletion test, where the most important pixels are removed first and a lower area under the falling class score is better.</p>
      <h2>The paper's setup: zero fill</h2>
      <p>In the paper's Table 1, on ${a("C7",5)} ImageNet images with ResNet${a("C11",0)}, the mean deletion score is ${a("C7",3)} for IG and ${a("C7",4)} for IDG. Deleted pixels take the baseline colour, the same value the attribution path starts from.</p>
      <p class="muted">Our question: does that lead hold when deleted pixels are replaced by a blurred copy instead?</p>
    </div>
    <div class="card">
      <h2>Our cohort: zero fill against blur fill, ${a("C1",0)} images</h2>
      <p class="lead">IDG's lead is smaller under blur by ${a("C1",1)}</p>
      <p>Mean paired change in the IG minus IDG gap, ${a("C1",2)}% interval ${a("C1",3)} to ${a("C1",4)}, on ${a("C1",0)} of ${a("C1",0)} images. IDG still leads under both fills.</p>
      <div class="scroll-region" role="region" aria-label="Control table, scrolls sideways" tabindex="0"><table>
        <caption>IG is the control: same model, images, baseline and steps. Mean deletion AUC, lower is better.</caption>
        <thead><tr><th scope="col">Fill</th><th scope="col" class="n">IG</th><th scope="col" class="n">IDG</th><th scope="col">IDG lower</th></tr></thead>
        <tbody>
          <tr><th scope="row">Zero fill</th><td class="num">${r(e("C2").display_values[0])}</td><td class="num">${r(e("C2").display_values[1])}</td><td>${a("C2",2)} of ${a("C2",3)}</td></tr>
          <tr><th scope="row">Blur fill</th><td class="num">${r(e("C3").display_values[0])}</td><td class="num">${r(e("C3").display_values[1])}</td><td>${a("C3",2)} of ${a("C3",3)}</td></tr>
        </tbody>
      </table></div>
      <h3>Saved example: ${r(l.class_name)}, <span class="file">${r(v(l.file))}</span></h3>
      ${N(l,"Deletion AUC of the saved example under each fill and method")}
      <button class="primary" type="button" id="open-saved">Open this image on the bench</button>
    </div>
  </div>

  <section aria-labelledby="paper-h">
    <div class="halves">
      <div>
        <h2 id="paper-h">The paper</h2>
        <h3>What it set out to do</h3>
        <p>IG adds up gradients along a straight path from a baseline image to the input. Much of that path lies where the model's class score has already saturated, so those gradients say little. IDG weights each gradient by how fast the class logit is rising at that point and places more of its samples where the rise is steep.</p>
        <h3>The deletion test in plain terms</h3>
        <p>Rank pixels by attribution, delete them in that order, and record the class score after each step. A good attribution makes the score fall fast, so the area under the curve is small. "Fill" is the value a deleted pixel takes: the paper uses ${a("C11",2)} in normalised space, which is the ImageNet mean colour and also the attribution baseline.</p>
        <h3>Paper setup, zero fill, our ${a("C7",0)} development images</h3>
        <p>Label: ${r(e("C7").label)}.</p>
        <p>${r(e("C7").text)}</p>
      </div>
      <div>
        <h2>Our study</h2>
        <p>Label for the four results below: ${r(e("C1").label)}. A sealed run scored ${a("C1",0)} images (seven per class, ten Imagenette classes) under both fills, then a separate validator recomputed every number from the per-image rows.</p>
        <h3>Zero fill, ${a("C2",3)} images</h3>
        <p>${r(e("C2").text)}</p>
        <h3>Blur fill, ${a("C3",3)} images</h3>
        <p>${r(e("C3").text)}</p>
        <h3>Change from zero fill to blur fill, ${a("C1",0)} images</h3>
        <p>${r(e("C1").text)}</p>
        <p>${r(e("C4").text)}</p>
        <p class="muted">This is a difference in test setup, not a contradiction: under the paper's zero fill, the paper's ordering held here.</p>
        <h3>Mechanism check, ${a("C5",0)} images</h3>
        <p>${r(e("C5").text)}</p>
      </div>
    </div>
  </section>

  <section aria-labelledby="bench-h">
    <h2 id="bench-h">Image bench: the ${a("C1",0)} cohort images under both fills</h2>
    <p>Choose an image to read its four deletion scores, compare it with another image or the cohort mean, and export a case card. Per-image scores come from the validated per-image rows. D is IG minus IDG, so a positive D means IDG did better.</p>
    <div class="bench">
      <div class="controls">
        <label>Class
          <select id="class-filter">
            <option value="all">All classes</option>
            ${o.map(([s,c])=>`<option value="${s}">${r(c)}</option>`).join("")}
          </select>
        </label>
        <ul class="cases" id="cases" aria-label="Cohort images"></ul>
      </div>
      <div>
        <div class="card" id="evidence" aria-live="polite"></div>
        <div class="controls" style="margin-top: 1rem">
          <label>Compare with
            <select id="compare">
              <option value="mean">Cohort mean</option>
              ${i.map(s=>`<option value="${s.file}">${r(s.class_name)}, ${r(v(s.file))}</option>`).join("")}
            </select>
          </label>
          <button type="button" id="export">Export case card (JSON)</button>
        </div>
        <figure class="chart" style="margin: 1.5rem 0 0">
          <figcaption><h3>D under zero fill and under blur fill, one line per image</h3></figcaption>
          <div id="chart"></div>
          <ul class="legend">
            <li><span class="key" style="border-color: var(--accent)"></span>Selected image</li>
            <li><span class="key" style="border-color: var(--text)"></span>Compared image</li>
            <li><span class="key" style="border-color: var(--line)"></span>Other cohort images</li>
          </ul>
        </figure>
      </div>
    </div>
  </section>

  <section aria-labelledby="more-h">
    <h2 id="more-h">Methods, checks and sources</h2>
    <details><summary>Scope and limits</summary><div>
      <p>${r(e("C11").text)}</p>
      <p>The interval on the change is wide, so its size is not pinned down; only its sign is.</p>
      <p>Blur deletion gives much higher scores for both methods, so part of the smaller gap may come from a compressed score range rather than from the fill matching the baseline. The sealed endpoint is an absolute difference; no relative measure was registered.</p>
    </div></details>
    <details><summary>Checks on these numbers</summary><div>
      <p>${r(e("C8").text)} Label: ${r(e("C8").label)}.</p>
      <p>${r(e("C9").text)} Label: ${r(e("C9").label)}.</p>
    </div></details>
    <details><summary>What failed</summary><div>
      <p>${r(e("C10").text)} It was kept unchanged and the run was repeated into a new folder under a written amendment.</p>
      <p>The protocol's time estimate was too low; the full run took about twice as long as planned.</p>
    </div></details>
    <details><summary>Evidence labels</summary><div>
      <ul>${t.claims.map(s=>`<li><span class="num">${r(s.id)}</span>: ${r(s.label)}</li>`).join("")}</ul>
    </div></details>
    <details><summary>Sources and licenses</summary><div>
      <ul>
        <li>Paper: <a href="https://arxiv.org/abs/2305.20052v2">Integrated Decision Gradients on arXiv</a>, published at AAAI.</li>
        <li>Code: <a href="https://github.com/chasewalker26/Integrated-Decision-Gradients">the authors' repository</a> at commit 2c53059, BSD 3-Clause; the IDG function is used unchanged and the deletion test is a fresh implementation of the same procedure.</li>
        <li>Data: <a href="https://github.com/fastai/imagenette">Imagenette</a> validation split (Apache 2.0); the images are an ImageNet subset under ImageNet terms, so none are shown here, only their file ids.</li>
        <li>Model: torchvision ResNet${a("C11",0)} weights, BSD 3-Clause.</li>
        <li>Deletion metric: <a href="https://arxiv.org/abs/1806.07421">RISE</a>.</li>
      </ul>
    </div></details>
  </section>`;const D=m.querySelector("#cases"),$=m.querySelector("#class-filter"),w=m.querySelector("#compare"),P=m.querySelector("#evidence"),R=m.querySelector("#chart");$.value=h.classFilter,w.value=h.compareTo;const g=Y(i),E=()=>w.value==="mean"?g:i.find(s=>s.file===w.value),M=()=>{const s=i.filter(c=>$.value==="all"||c.wnid===$.value);D.innerHTML=s.map(c=>`<li><button type="button" data-file="${c.file}" aria-pressed="${c===n}">
      <span>${r(c.class_name)}</span><span class="file">${r(v(c.file))}</span></button></li>`).join("")},z=(s,c,d)=>`<dt>${s}</dt><dd><span class="num">${c}</span> <span class="muted">against</span> <span class="num">${d}</span></dd>`,O=()=>{const s=E();P.innerHTML=`<h3 id="evidence-title">${r(n.class_name)}, <span class="file">${r(v(n.file))}</span></h3>
      ${N(n,"Deletion AUC of the selected image under each fill and method")}
      <p class="muted">Compared with ${s===g?"the cohort mean":`${r(s.class_name)}, <span class="file">${r(v(s.file))}</span>`}:</p>
      <dl class="facts" id="evidence-values">
        ${z("D, zero fill",u(f(n)),u(f(s)))}
        ${z("D, blur fill",u(b(n)),u(b(s)))}
        ${z("Change, zero minus blur",u(f(n)-b(n)),u(f(s)-b(s)))}
        <dt>Early logit rise</dt><dd>${n.early_rise_ge_0_8?"at least 80% of the rise by alpha 0.2":"below 80% of the rise by alpha 0.2"}</dd>
      </dl>`},q=()=>{const s=i.flatMap(p=>[f(p),b(p)]),c=Math.min(...s),d=Math.max(...s),U=640,y=360,S=24,T=40,_=140,C=500,x=p=>S+(d-p)/(d-c)*(y-S-T),L=(p,J)=>`<line class="${J}" x1="${_}" y1="${x(f(p)).toFixed(1)}" x2="${C}" y2="${x(b(p)).toFixed(1)}"/>`,G=E(),H=[c,0,d];R.innerHTML=`<svg viewBox="0 0 ${U} ${y}" role="img" aria-labelledby="chart-desc">
      <desc id="chart-desc">Slope chart of D for ${i.length} images, from zero fill on the left to blur fill on the right. Selected image ${r(v(n.file))} goes from ${u(f(n))} to ${u(b(n))}.</desc>
      <line class="axis" x1="${_}" y1="${S}" x2="${_}" y2="${y-T}"/><line class="axis" x1="${C}" y1="${S}" x2="${C}" y2="${y-T}"/>
      <line class="zero" x1="${_}" y1="${x(0)}" x2="${C}" y2="${x(0)}"/>
      ${H.map(p=>`<text x="${_-10}" y="${x(p)+4}" text-anchor="end">${u(p)}</text>`).join("")}
      ${i.filter(p=>p!==n&&p!==G).map(p=>L(p,"others")).join("")}
      ${G!==g&&G!==n?L(G,"compare"):G===g?L(g,"compare"):""}
      ${L(n,"selected")}
      <text class="end" x="${_}" y="${y-12}" text-anchor="middle">Zero fill</text>
      <text class="end" x="${C}" y="${y-12}" text-anchor="middle">Blur fill</text>
    </svg>`},k=()=>{M(),O(),q()},A=()=>V(j,{classFilter:$.value,compareTo:w.value});D.addEventListener("click",s=>{const c=s.target.closest("button[data-file]");c&&(n=i.find(d=>d.file===c.dataset.file),k(),D.querySelector(`button[data-file="${n.file}"]`)?.focus())}),$.addEventListener("change",()=>{A(),M()}),w.addEventListener("change",()=>{A(),O(),q()}),m.querySelector("#open-saved").addEventListener("click",()=>{n=l,$.value="all",A(),k(),document.querySelector("#bench-h").scrollIntoView(),D.querySelector(`button[data-file="${l.file}"]`)?.focus({preventScroll:!0})}),m.querySelector("#export").addEventListener("click",()=>{const s=d=>({file:d.file,wnid:d.wnid,class_name:d.class_name,rank:d.rank,del_zero_IG:d.del_zero_IG,del_zero_IDG:d.del_zero_IDG,del_blur_IG:d.del_blur_IG,del_blur_IDG:d.del_blur_IDG,D_zero:f(d),D_blur:b(d),change:f(d)-b(d)}),c=E();W(`idg-case-${v(n.file)}.json`,{kind:"idg substrate case card",case:s(n),compare:c===g?{cohort_mean:s(g)}:{case:s(c)}},t,["C1","C2","C3"])}),k()}async function B(){I.setAttribute("aria-busy","true"),I.textContent="Loading saved results",F.hidden=!0;try{const t=await Z();if(!Array.isArray(t.cases)||t.cases.length===0)throw new Error("no cases");Q(t),m.hidden=!1,m.setAttribute("data-ready",""),I.setAttribute("aria-busy","false"),I.textContent="Saved results loaded"}catch{I.setAttribute("aria-busy","false"),I.textContent="",F.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{B()});B();

import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { readPrefs, writePrefs } from "./prefs";

interface Case {
  file: string; wnid: string; class_name: string; rank: number;
  del_zero_IG: number; del_zero_IDG: number; del_blur_IG: number; del_blur_IDG: number;
  early_rise_ge_0_8: boolean;
}
interface Claim { id: string; text: string; label: string; display_values: string[] }
type Data = StudyData & { cases: Case[]; saved_case: string; claims: Claim[] };

const PREFS_KEY = "idg-substrate-bench";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
const f3 = (x: number) => x.toFixed(3);
const dZero = (c: Case) => c.del_zero_IG - c.del_zero_IDG;
const dBlur = (c: Case) => c.del_blur_IG - c.del_blur_IDG;
const shortId = (file: string) => file.replace(/\.JPEG$/, "");

function claimLookup(data: Data) {
  const byId = new Map(data.claims.map((c) => [c.id, c]));
  const get = (id: string) => { const c = byId.get(id); if (!c) throw new Error(`claim ${id} missing`); return c; };
  // v("C2", 0) is the first display value of claim C2, wrapped as a figure.
  const v = (id: string, i: number) => `<span class="num">${esc(get(id).display_values[i])}</span>`;
  return { get, v };
}

function strip(c: Case | null, label: string): string {
  if (!c) return "";
  const tiles: [string, number][] = [
    ["Zero fill, IG", c.del_zero_IG], ["Zero fill, IDG", c.del_zero_IDG],
    ["Blur fill, IG", c.del_blur_IG], ["Blur fill, IDG", c.del_blur_IDG],
  ];
  return `<ul class="strip" aria-label="${esc(label)}">${tiles.map(([name, auc]) => `
    <li class="tile"><span class="swatch" aria-hidden="true" style="background: rgba(var(--tile-deep), ${Math.max(0.06, Math.min(1, auc)).toFixed(3)})"></span>
    <span class="name">${name}</span><span class="num">${f3(auc)}</span></li>`).join("")}</ul>`;
}

function cohortMean(cases: Case[]): Case {
  const m = (k: keyof Case) => cases.reduce((s, c) => s + (c[k] as number), 0) / cases.length;
  return { file: "cohort mean", wnid: "", class_name: "all classes", rank: 0, del_zero_IG: m("del_zero_IG"), del_zero_IDG: m("del_zero_IDG"),
    del_blur_IG: m("del_blur_IG"), del_blur_IDG: m("del_blur_IDG"), early_rise_ge_0_8: cases.every((c) => c.early_rise_ge_0_8) };
}

function render(data: Data): void {
  const { get, v } = claimLookup(data);
  const cases = data.cases;
  const saved = cases.find((c) => c.file === data.saved_case)!;
  const classes = [...new Map(cases.map((c) => [c.wnid, c.class_name])).entries()];
  const prefs = readPrefs(PREFS_KEY, { classFilter: "all", compareTo: "mean" });
  if (prefs.classFilter !== "all" && !classes.some(([w]) => w === prefs.classFilter)) prefs.classFilter = "all";
  if (prefs.compareTo !== "mean" && !cases.some((c) => c.file === prefs.compareTo)) prefs.compareTo = "mean";
  let selected = saved;

  app.innerHTML = `
  <div class="hero">
    <div>
      <h1>Does the IDG deletion lead depend on what fills the deleted pixels?</h1>
      <p>Integrated Decision Gradients (IDG) is an attribution method for image classifiers. Its paper reports that it beats Integrated Gradients (IG) on the RISE deletion test, where the most important pixels are removed first and a lower area under the falling class score is better.</p>
      <h2>The paper's setup: zero fill</h2>
      <p>In the paper's Table 1, on ${v("C7", 5)} ImageNet images with ResNet${v("C11", 0)}, the mean deletion score is ${v("C7", 3)} for IG and ${v("C7", 4)} for IDG. Deleted pixels take the baseline colour, the same value the attribution path starts from.</p>
      <p class="muted">Our question: does that lead hold when deleted pixels are replaced by a blurred copy instead?</p>
    </div>
    <div class="card">
      <h2>Our cohort: zero fill against blur fill, ${v("C1", 0)} images</h2>
      <p class="lead">IDG's lead is smaller under blur by ${v("C1", 1)}</p>
      <p>Mean paired change in the IG minus IDG gap, ${v("C1", 2)}% interval ${v("C1", 3)} to ${v("C1", 4)}, on ${v("C1", 0)} of ${v("C1", 0)} images. IDG still leads under both fills.</p>
      <div class="scroll-region" role="region" aria-label="Control table, scrolls sideways" tabindex="0"><table>
        <caption>IG is the control: same model, images, baseline and steps. Mean deletion AUC, lower is better.</caption>
        <thead><tr><th scope="col">Fill</th><th scope="col" class="n">IG</th><th scope="col" class="n">IDG</th><th scope="col">IDG lower</th></tr></thead>
        <tbody>
          <tr><th scope="row">Zero fill</th><td class="num">${esc(get("C2").display_values[0])}</td><td class="num">${esc(get("C2").display_values[1])}</td><td>${v("C2", 2)} of ${v("C2", 3)}</td></tr>
          <tr><th scope="row">Blur fill</th><td class="num">${esc(get("C3").display_values[0])}</td><td class="num">${esc(get("C3").display_values[1])}</td><td>${v("C3", 2)} of ${v("C3", 3)}</td></tr>
        </tbody>
      </table></div>
      <h3>Saved example: ${esc(saved.class_name)}, <span class="file">${esc(shortId(saved.file))}</span></h3>
      ${strip(saved, "Deletion AUC of the saved example under each fill and method")}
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
        <p>Rank pixels by attribution, delete them in that order, and record the class score after each step. A good attribution makes the score fall fast, so the area under the curve is small. "Fill" is the value a deleted pixel takes: the paper uses ${v("C11", 2)} in normalised space, which is the ImageNet mean colour and also the attribution baseline.</p>
        <h3>Paper setup, zero fill, our ${v("C7", 0)} development images</h3>
        <p>Label: ${esc(get("C7").label)}.</p>
        <p>${esc(get("C7").text)}</p>
      </div>
      <div>
        <h2>Our study</h2>
        <p>Label for the four results below: ${esc(get("C1").label)}. A sealed run scored ${v("C1", 0)} images (seven per class, ten Imagenette classes) under both fills, then a separate validator recomputed every number from the per-image rows.</p>
        <h3>Zero fill, ${v("C2", 3)} images</h3>
        <p>${esc(get("C2").text)}</p>
        <h3>Blur fill, ${v("C3", 3)} images</h3>
        <p>${esc(get("C3").text)}</p>
        <h3>Change from zero fill to blur fill, ${v("C1", 0)} images</h3>
        <p>${esc(get("C1").text)}</p>
        <p>${esc(get("C4").text)}</p>
        <p class="muted">This is a difference in test setup, not a contradiction: under the paper's zero fill, the paper's ordering held here.</p>
        <h3>Mechanism check, ${v("C5", 0)} images</h3>
        <p>${esc(get("C5").text)}</p>
      </div>
    </div>
  </section>

  <section aria-labelledby="bench-h">
    <h2 id="bench-h">Image bench: the ${v("C1", 0)} cohort images under both fills</h2>
    <p>Choose an image to read its four deletion scores, compare it with another image or the cohort mean, and export a case card. Per-image scores come from the validated per-image rows. D is IG minus IDG, so a positive D means IDG did better.</p>
    <div class="bench">
      <div class="controls">
        <label>Class
          <select id="class-filter">
            <option value="all">All classes</option>
            ${classes.map(([w, n]) => `<option value="${w}">${esc(n)}</option>`).join("")}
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
              ${cases.map((c) => `<option value="${c.file}">${esc(c.class_name)}, ${esc(shortId(c.file))}</option>`).join("")}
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
      <p>${esc(get("C11").text)}</p>
      <p>The interval on the change is wide, so its size is not pinned down; only its sign is.</p>
      <p>Blur deletion gives much higher scores for both methods, so part of the smaller gap may come from a compressed score range rather than from the fill matching the baseline. The sealed endpoint is an absolute difference; no relative measure was registered.</p>
    </div></details>
    <details><summary>Checks on these numbers</summary><div>
      <p>${esc(get("C8").text)} Label: ${esc(get("C8").label)}.</p>
      <p>${esc(get("C9").text)} Label: ${esc(get("C9").label)}.</p>
    </div></details>
    <details><summary>What failed</summary><div>
      <p>${esc(get("C10").text)} It was kept unchanged and the run was repeated into a new folder under a written amendment.</p>
      <p>The protocol's time estimate was too low; the full run took about twice as long as planned.</p>
    </div></details>
    <details><summary>Evidence labels</summary><div>
      <ul>${data.claims.map((c) => `<li><span class="num">${esc(c.id)}</span>: ${esc(c.label)}</li>`).join("")}</ul>
    </div></details>
    <details><summary>Sources and licenses</summary><div>
      <ul>
        <li>Paper: <a href="https://arxiv.org/abs/2305.20052v2">Integrated Decision Gradients on arXiv</a>, published at AAAI.</li>
        <li>Code: <a href="https://github.com/chasewalker26/Integrated-Decision-Gradients">the authors' repository</a> at commit 2c53059, BSD 3-Clause; the IDG function is used unchanged and the deletion test is a fresh implementation of the same procedure.</li>
        <li>Data: <a href="https://github.com/fastai/imagenette">Imagenette</a> validation split (Apache 2.0); the images are an ImageNet subset under ImageNet terms, so none are shown here, only their file ids.</li>
        <li>Model: torchvision ResNet${v("C11", 0)} weights, BSD 3-Clause.</li>
        <li>Deletion metric: <a href="https://arxiv.org/abs/1806.07421">RISE</a>.</li>
      </ul>
    </div></details>
  </section>`;

  const listEl = app.querySelector<HTMLUListElement>("#cases")!;
  const filterEl = app.querySelector<HTMLSelectElement>("#class-filter")!;
  const compareEl = app.querySelector<HTMLSelectElement>("#compare")!;
  const evidenceEl = app.querySelector<HTMLElement>("#evidence")!;
  const chartEl = app.querySelector<HTMLElement>("#chart")!;
  filterEl.value = prefs.classFilter;
  compareEl.value = prefs.compareTo;
  const mean = cohortMean(cases);
  const compared = () => (compareEl.value === "mean" ? mean : cases.find((c) => c.file === compareEl.value)!);

  const drawList = () => {
    const shown = cases.filter((c) => filterEl.value === "all" || c.wnid === filterEl.value);
    listEl.innerHTML = shown.map((c) => `<li><button type="button" data-file="${c.file}" aria-pressed="${c === selected}">
      <span>${esc(c.class_name)}</span><span class="file">${esc(shortId(c.file))}</span></button></li>`).join("");
  };
  const row = (label: string, a: string, b: string) => `<dt>${label}</dt><dd><span class="num">${a}</span> <span class="muted">against</span> <span class="num">${b}</span></dd>`;
  const drawEvidence = () => {
    const o = compared();
    evidenceEl.innerHTML = `<h3 id="evidence-title">${esc(selected.class_name)}, <span class="file">${esc(shortId(selected.file))}</span></h3>
      ${strip(selected, "Deletion AUC of the selected image under each fill and method")}
      <p class="muted">Compared with ${o === mean ? "the cohort mean" : `${esc(o.class_name)}, <span class="file">${esc(shortId(o.file))}</span>`}:</p>
      <dl class="facts" id="evidence-values">
        ${row("D, zero fill", f3(dZero(selected)), f3(dZero(o)))}
        ${row("D, blur fill", f3(dBlur(selected)), f3(dBlur(o)))}
        ${row("Change, zero minus blur", f3(dZero(selected) - dBlur(selected)), f3(dZero(o) - dBlur(o)))}
        <dt>Early logit rise</dt><dd>${selected.early_rise_ge_0_8 ? "at least 80% of the rise by alpha 0.2" : "below 80% of the rise by alpha 0.2"}</dd>
      </dl>`;
  };
  const drawChart = () => {
    const all = cases.flatMap((c) => [dZero(c), dBlur(c)]);
    const lo = Math.min(...all), hi = Math.max(...all);
    const W = 640, H = 360, top = 24, bottom = 40, x0 = 140, x1 = 500;
    const y = (d: number) => top + ((hi - d) / (hi - lo)) * (H - top - bottom);
    const line = (c: Case, cls: string) => `<line class="${cls}" x1="${x0}" y1="${y(dZero(c)).toFixed(1)}" x2="${x1}" y2="${y(dBlur(c)).toFixed(1)}"/>`;
    const o = compared();
    const ticks = [lo, 0, hi];
    chartEl.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="chart-desc">
      <desc id="chart-desc">Slope chart of D for ${cases.length} images, from zero fill on the left to blur fill on the right. Selected image ${esc(shortId(selected.file))} goes from ${f3(dZero(selected))} to ${f3(dBlur(selected))}.</desc>
      <line class="axis" x1="${x0}" y1="${top}" x2="${x0}" y2="${H - bottom}"/><line class="axis" x1="${x1}" y1="${top}" x2="${x1}" y2="${H - bottom}"/>
      <line class="zero" x1="${x0}" y1="${y(0)}" x2="${x1}" y2="${y(0)}"/>
      ${ticks.map((t) => `<text x="${x0 - 10}" y="${y(t) + 4}" text-anchor="end">${f3(t)}</text>`).join("")}
      ${cases.filter((c) => c !== selected && c !== o).map((c) => line(c, "others")).join("")}
      ${o !== mean && o !== selected ? line(o, "compare") : o === mean ? line(mean, "compare") : ""}
      ${line(selected, "selected")}
      <text class="end" x="${x0}" y="${H - 12}" text-anchor="middle">Zero fill</text>
      <text class="end" x="${x1}" y="${H - 12}" text-anchor="middle">Blur fill</text>
    </svg>`;
  };
  const drawAll = () => { drawList(); drawEvidence(); drawChart(); };
  const save = () => writePrefs(PREFS_KEY, { classFilter: filterEl.value, compareTo: compareEl.value });

  listEl.addEventListener("click", (e) => {
    const b = (e.target as HTMLElement).closest<HTMLButtonElement>("button[data-file]");
    if (!b) return;
    selected = cases.find((c) => c.file === b.dataset.file)!;
    drawAll();
    listEl.querySelector<HTMLButtonElement>(`button[data-file="${selected.file}"]`)?.focus();
  });
  filterEl.addEventListener("change", () => { save(); drawList(); });
  compareEl.addEventListener("change", () => { save(); drawEvidence(); drawChart(); });
  app.querySelector("#open-saved")!.addEventListener("click", () => {
    selected = saved; filterEl.value = "all"; save(); drawAll();
    document.querySelector("#bench-h")!.scrollIntoView();
    listEl.querySelector<HTMLButtonElement>(`button[data-file="${saved.file}"]`)?.focus({ preventScroll: true });
  });
  app.querySelector("#export")!.addEventListener("click", () => {
    const card = (c: Case) => ({ file: c.file, wnid: c.wnid, class_name: c.class_name, rank: c.rank,
      del_zero_IG: c.del_zero_IG, del_zero_IDG: c.del_zero_IDG, del_blur_IG: c.del_blur_IG, del_blur_IDG: c.del_blur_IDG,
      D_zero: dZero(c), D_blur: dBlur(c), change: dZero(c) - dBlur(c) });
    const o = compared();
    downloadJson(`idg-case-${shortId(selected.file)}.json`, { kind: "idg substrate case card", case: card(selected),
      compare: o === mean ? { cohort_mean: card(mean) } : { case: card(o) } }, data, ["C1", "C2", "C3"]);
  });
  drawAll();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.cases) || data.cases.length === 0) throw new Error("no cases");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();

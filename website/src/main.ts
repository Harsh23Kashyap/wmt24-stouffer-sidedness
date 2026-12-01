import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface PairRec { pair: [string, string]; p_released: number; p_signed: number; sig_released: boolean; sig_signed: boolean; concordance: string; n_domains: number }
interface LpRec { lp: string; n_systems: number; n_pairs: number; n_flips: number; lost: number; gained: number; clusters_released: number; clusters_signed: number; pairs: PairRec[] }
type Data = StudyData & { lps: LpRec[]; alpha: number; per_lp_sha256: string };

const PREFS_KEY = "study-024-explorer";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const example = document.querySelector<HTMLElement>("#example")!;

const fmtP = (p: number) => (p < 0.001 ? p.toExponential(2) : p.toPrecision(3));
const changed = (r: PairRec) => r.sig_released !== r.sig_signed;
const key = (r: PairRec) => r.pair.join(" | ");

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text !== undefined) e.textContent = text;
  return e;
}

function rows(r: PairRec, separated: boolean, p: number): HTMLElement {
  const ul = el("ul", { class: "rows" });
  r.pair.forEach((name, i) => {
    if (i === 1 && separated) ul.append(el("li", { class: "rule", "aria-hidden": "true" }));
    const li = el("li", { class: i === 1 && !separated ? "same" : "" });
    li.append(el("span", { class: "sys" }, name));
    ul.append(li);
  });
  const meta = el("li", { class: "meta" });
  meta.append(el("span", {}, separated ? "Separated at 0.05" : "Not separated at 0.05"), el("span", { class: "num" }, `p = ${fmtP(p)}`));
  ul.append(meta);
  return ul;
}

function concordanceText(r: PairRec): string {
  return r.concordance === "discordant" ? `Domain mean differences point both ways (${r.n_domains} domains)` : `Domain mean differences point one way (${r.n_domains} domains)`;
}

function renderExample(data: Data): void {
  const lp = data.lps.find((x) => x.lp === "en-cs") ?? data.lps[0];
  const r = lp.pairs.find((x) => x.pair.includes("Claude-3.5") && x.sig_released && x.sig_signed) ?? lp.pairs[0];
  example.replaceChildren(el("p", { class: "note" }, `${lp.lp}, released step`), rows(r, r.sig_released, r.p_released));
}

function render(data: Data): void {
  renderExample(data);
  const prefs = readPrefs(PREFS_KEY, { lp: data.lps[0].lp, only: "changed" });
  if (!data.lps.some((x) => x.lp === prefs.lp)) prefs.lp = data.lps[0].lp;
  if (prefs.only !== "changed" && prefs.only !== "all") prefs.only = "changed";

  const controls = el("div", { class: "controls" });
  const lpWrap = el("div");
  const select = el("select", { id: "lp" });
  lpWrap.append(el("label", { for: "lp" }, "Language pair"), select);
  for (const x of data.lps) select.append(el("option", { value: x.lp }, x.lp));
  select.value = prefs.lp;
  const fs = el("fieldset");
  fs.append(el("legend", {}, "Show"));
  for (const [v, t] of [["changed", "Pairs whose decision changes"], ["all", "All pairs"]]) {
    const lab = el("label");
    const inp = el("input", { type: "radio", name: "only", value: v, id: `only-${v}` });
    if (prefs.only === v) inp.setAttribute("checked", "");
    lab.append(inp, document.createTextNode(t));
    fs.append(lab);
  }
  controls.append(lpWrap, fs);

  const summary = el("p", { class: "lp-summary", id: "lp-summary" });
  const grid = el("div", { class: "app-grid" });
  const listWrap = el("div", { class: "pair-scroll scroll-region", role: "region", "aria-label": "System pairs", tabindex: "0" });
  const list = el("ul", { class: "pair-list-buttons", id: "pairs" });
  listWrap.append(list);
  const caseBox = el("div", { class: "case", id: "case", "aria-live": "polite" });
  grid.append(listWrap, caseBox);

  const actions = el("div", { class: "case-actions" });
  const play = el("button", { type: "button", id: "play" }, "Step through changed pairs");
  const pause = el("button", { type: "button", id: "pause", disabled: "" }, "Pause");
  const playstate = el("span", { id: "playstate" }, "stopped");
  const exp = el("button", { type: "button", id: "export" }, "Export this pair as JSON");
  actions.append(exp, play, pause, playstate);
  if (reducedMotion.matches) { play.hidden = true; pause.hidden = true; playstate.hidden = true; }

  app.replaceChildren(controls, summary, grid, actions);

  let current: LpRec = data.lps[0];
  let shown: PairRec[] = [];
  let selected: PairRec | undefined;

  function showCase(r: PairRec): void {
    selected = r;
    list.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.key === key(r))));
    const h = el("h3", {}, `${r.pair[0]} vs ${r.pair[1]}`);
    const verdict = el("p", { class: "verdict", id: "verdict" }, changed(r)
      ? (r.sig_released ? "The two steps disagree: separated under the released step, not under the signed step." : "The two steps disagree: separated under the signed step, not under the released step.")
      : (r.sig_released ? "Both steps separate these systems." : "Neither step separates these systems."));
    const cmp = el("div", { class: "compare" });
    const a = el("div"); a.append(el("h4", {}, "Released step"), rows(r, r.sig_released, r.p_released));
    const b = el("div"); b.append(el("h4", {}, "Signed step"), rows(r, r.sig_signed, r.p_signed));
    cmp.append(a, b);
    caseBox.replaceChildren(h, verdict, cmp, el("p", { class: "note", id: "concordance" }, `${concordanceText(r)}. Language pair ${current.lp}.`));
  }

  function fill(): void {
    current = data.lps.find((x) => x.lp === select.value)!;
    const only = (app.querySelector<HTMLInputElement>("input[name=only]:checked")?.value ?? "changed") as "changed" | "all";
    writePrefs(PREFS_KEY, { lp: current.lp, only });
    shown = only === "changed" ? current.pairs.filter(changed) : current.pairs;
    summary.textContent = `${current.lp}: ${current.n_systems} systems, ${current.n_pairs} system pairs, ${current.n_flips} change (${current.lost} lose and ${current.gained} gain significance under the signed step). Clusters: ${current.clusters_released} released, ${current.clusters_signed} signed.`;
    list.replaceChildren(...shown.map((r) => {
      const li = el("li");
      const btn = el("button", { type: "button", "aria-pressed": "false" });
      btn.dataset.key = key(r);
      btn.append(el("span", {}, `${r.pair[0]} vs ${r.pair[1]}`), el("span", { class: "chg" }, changed(r) ? "changes" : "same"));
      btn.addEventListener("click", () => showCase(r));
      li.append(btn);
      return li;
    }));
    playback.reset();
    if (shown.length) showCase(shown[0]);
    else caseBox.replaceChildren(el("p", {}, "No system pair changes in this language pair."));
  }

  const changedPairs = () => shown.filter(changed);
  const playback = new Playback(1000, 1600, (i) => { const c = changedPairs(); if (c[i]) showCase(c[i]); }, (s) => {
    playstate.textContent = s === "playing" ? "playing" : s === "done" ? "done" : "paused";
    play.disabled = s === "playing"; pause.disabled = s !== "playing";
  });
  play.addEventListener("click", () => {
    const c = changedPairs();
    if (!c.length) return;
    playback.setSteps(c.length);
    playback.reset();
    playback.play();
  });
  pause.addEventListener("click", () => playback.pause());

  exp.addEventListener("click", () => {
    if (!selected) return;
    const r = selected;
    downloadJson(`study-024-${current.lp}-${r.pair.join("-vs-")}.json`.replace(/[^A-Za-z0-9._-]+/g, "_"), {
      artifact: "system pair decision", lp: current.lp, per_lp_sha256: data.per_lp_sha256, alpha: data.alpha,
      pair: r.pair, p_released: r.p_released, p_signed: r.p_signed, sig_released: r.sig_released, sig_signed: r.sig_signed,
      concordance: r.concordance, n_domains: r.n_domains, changes: changed(r),
    }, data, ["C1", "C4", "C5", "C11"]);
  });

  select.addEventListener("change", fill);
  fs.addEventListener("change", fill);
  fill();
  playstate.textContent = "stopped";
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.lps) || !data.lps.length) throw new Error("no language pairs");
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

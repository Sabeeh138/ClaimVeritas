import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";
import { createRequire, registerHooks } from "node:module";
import { createHash } from "node:crypto";

const require = createRequire(new URL("../frontend/package.json", import.meta.url));
const ts = require("typescript");
const React = require("react");
const { renderToStaticMarkup: render } = require("react-dom/server");
const base = new URL("../frontend/src/app/showcase/", import.meta.url);
registerHooks({
  resolve(specifier, context, next) {
    if (specifier === "next/link") return next("next/link.js", context);
    if (specifier.startsWith("@/")) {
      return {url:new URL("../frontend/src/" + specifier.slice(2) + ".tsx", import.meta.url).href,shortCircuit:true};
    }
    if (context.parentURL?.startsWith(base.href) && specifier.startsWith("./") && !specifier.endsWith(".css")) {
      return {url:new URL(specifier + (["./types","./logic","./content"].includes(specifier) ? ".ts" : ".tsx"),context.parentURL).href,shortCircuit:true};
    }
    return next(specifier,context);
  },
  load(url, context, next) {
    if (url.endsWith(".module.css")) return {source:"export default new Proxy({}, {get: (_,key) => key});",format:"module",shortCircuit:true};
    if (!url.endsWith(".ts") && !url.endsWith(".tsx")) return next(url,context);
    return {source:ts.transpileModule(readFileSync(new URL(url),"utf8"),{compilerOptions:{jsx:ts.JsxEmit.ReactJSX,module:ts.ModuleKind.ESNext}}).outputText,format:"module",shortCircuit:true};
  },
});
const data = JSON.parse(readFileSync(new URL("snapshot.json",base),"utf8"));
const summary = JSON.parse(readFileSync(new URL("../evaluation/results/admission-v3/summary.json",import.meta.url),"utf8"));
const {parseRun} = await import(new URL("../frontend/src/components/workspace.tsx",import.meta.url).href);
const {exactSpan,matchCase,fusedContribution} = await import(new URL("logic.ts",base).href);
const {architecture,questions,sections} = await import(new URL("content.ts",base).href);
const {Showcase} = await import(new URL("showcase.tsx",base).href);
const panels = {...await import(new URL("research-panels.tsx",base).href),...await import(new URL("system-panels.tsx",base).href),...await import(new URL("evaluation.tsx",base).href)};
const props = {data,selected:"CV-01",chooseCase:()=>{},navigate:()=>{}};
assert.equal(data.cases.length,20);
assert.equal(new Set(data.cases.map(c=>c.id)).size,20);
for (const [field,value] of Object.entries(data.summary)) assert.deepEqual(value,summary[field],field);
for (const [name,hash] of Object.entries(data.source_files)) {
  const original = readFileSync(new URL("../evaluation/results/admission-v3/"+name,import.meta.url));
  assert.equal(createHash("sha256").update(original).digest("hex"),hash);
}
let quotes = 0;
for (const c of data.cases) {
  const run = parseRun(data.runs[c.id]);
  assert.equal(run.run_id,c.run_id);
  assert.equal(run.assessment_mode,"hosted");
  assert.equal(run.model_id,"openai:gpt-6.1-sol");
  assert.equal(run.input_text,c.claim);
  assert.equal(run.status,"completed");
  for (const atom of run.atomic_results) for (const e of atom.evidence) {
    const source = data.sources[e.canonical_section_id];
    assert.equal(e.verified,true);
    assert.equal(Array.from(source.text).slice(e.start,e.end).join(""),e.quote);
    assert.ok(exactSpan(source.text,e.quote));
    assert.equal(exactSpan(source.text,e.quote+" Fabricated certification."),null);
    assert.match(e.source_url,/^https:\/\/eur-lex.europa.eu\//);
    quotes++;
  }
  for (const hit of data.retrieval[c.id]) assert.ok(Math.abs(hit.rrf_score-fusedContribution(hit.ranks.lexical,hit.ranks.semantic))<1e-12);
  assert.ok(run.trace.length>0);
  assert.ok(run.trace.every((e,i)=>e.sequence===i && typeof e.node==="string" && Array.isArray(e.paths)));
}
assert.equal(quotes,30);
assert.equal(data.cases.reduce((s,c)=>s+c.requests,0),64);
assert.equal(data.cases.reduce((s,c)=>s+c.known_input+c.known_output,0),63889);
assert.ok(Math.abs(data.cases.reduce((s,c)=>s+c.known_standard_usd,0)-.180826)<1e-10);
assert.equal(data.summary.quote_integrity.count,quotes);
assert.equal(Object.values(data.summary.confusion_matrix).flatMap(Object.values).reduce((a,b)=>a+b,0),20);
assert.deepEqual(data.journey.map(j=>j.verdicts),[1,9,20]);
assert.deepEqual(exactSpan("😀 A\u00a0“law”\ntext","“law”"),{start:4,end:9,quote:"“law”"});
assert.deepEqual(exactSpan("same same","same"),{start:0,end:4,quote:"same"});
assert.equal(exactSpan("text",""),null);
assert.equal(exactSpan("text","   "),null);
assert.equal(exactSpan("text","Text"),null);
assert.equal(exactSpan("law text","law  text"),null);
assert.equal(data.cases.filter(c=>matchCase(c,"","all","all")).length,20);
assert.equal(data.cases.filter(c=>matchCase(c,"cv-17","all","all")).length,1);
assert.equal(data.cases.filter(c=>matchCase(c,"","CONTRADICTED","all")).length,6);
assert.equal(data.cases.filter(c=>matchCase(c,"","all","multi_hop")).length,5);
for (const item of [...architecture.flatMap(a=>a.files),...questions.map(q=>q.file)]) assert.ok(existsSync(new URL("../"+item,import.meta.url)),item);
const html = render(React.createElement(Showcase,{data}));
for (const expected of ["ClaimVeritas","FAST-NUCES","Muhammad Abbas","Muhammad Sabeeh","Zaid bin Naveed","20 / 20","75%","100%","Skip to showcase content","Full screen"]) assert.ok(html.includes(expected),expected);
for (const [name,Panel] of Object.entries(panels)) {
  const output = render(React.createElement(Panel,props));
  assert.ok(output.length>300,name);
  assert.ok(!output.includes("C:\\Users") && !output.includes("gsk_") && !output.includes("sk-proj-"),name);
}
for (const id of ["CV-01","CV-07","CV-17","CV-13"]) {
  const output = render(React.createElement(panels.Demo,{...props,selected:id}));
  assert.ok(output.includes(data.cases.find(c=>c.id===id).prediction.replaceAll("_"," ")));
  assert.ok(output.includes("/?run="+data.runs[id].run_id));
  assert.ok(!output.includes("Save review") && !output.includes("Offline mock assessment"));
}
const evaluation = render(React.createElement(panels.Evaluation,props));
for (const item of data.cases) assert.ok(evaluation.includes(item.id));
for (const text of ["85.6%","77.3%","40%","0 / 5","25.371s","35.993s","63,889","0.180826","Unmet","not independently human-validated"]) assert.ok(evaluation.includes(text),text);
assert.equal(sections.length,10);
console.log("Showcase verification passed: 20 actual contracts, 30 exact quotations, all scorer fields/checksums/ranks, Unicode offsets, filters, 10 panels, four verdict archives and implementation references. No provider requests.");

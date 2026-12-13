# Offline explorer checks

From the project root, run `python3 research/explorer.py` with Python 3. The builder uses only the standard library. It checks unique storage and retrieval names, validates finite costs and verifies that the supplied byte total agrees with the sum of text and keys. It embeds 1,120 rows from `tables/report/systems.csv`. The HTML opens directly from disk without a server. The chart uses SVG and requires JavaScript. Its content security policy denies external requests.

On 13 December 2026 the following tests passed in this workspace. The study CSVs were read only. Duplicate numerical outcomes are legitimate. Separate method names remain separate settings. For example, the raw ce_lift and hylift32 rows share the same endpoint. The browser's frontier includes both. Only the default B = 256 view with Full protection and all filters clear directly corresponds to the two published storage frontiers. The other views recompute dominance after filtering.

## Local Chrome

The initial sandbox did not permit WSL interop. The approved headless invocation below read the local file and checked its rendered DOM. Output showed 1,121 circles including the selection ring, 21 table rows including the header, 1,120 settings, 17 frontier entries and a selected outcome of 64.08%. This checks execution and initial rendering. I did not inspect a screenshot or interact manually in Chrome. The launch path assumes this WSL distribution and a Windows Chrome installation.

```sh
timeout 15 '/mnt/c/Program Files/Google/Chrome/Application/chrome.exe' --headless --disable-gpu --disable-background-networking --disable-component-update --disable-sync --no-first-run --no-default-browser-check --host-resolver-rules='MAP * ~NOTFOUND' --dump-dom "file://wsl.localhost/Ubuntu$PWD/FRONTIER.html" | python3 -c "import re,sys;s=sys.stdin.read().split('<script>')[0];print(s.count('<circle'),s.count('<tr'),re.findall('<strong id=.counts.[^>]*>([^<]*)',s),re.findall('<div id=.score.>([^<]*)',s));assert s.count('<circle')==1121 and s.count('<tr')==21 and '1,120 matching · 17 on frontier' in s and '64.08%' in s"
```

## Node interaction checks

Node 22.23.2 executed the embedded script with a minimal DOM. Both default frontiers matched every setting name in the independent report outputs, 17 for text and 32 for bytes. Further checks covered all ten outcomes, cost changes, CE and representation filters, zero matches, pagination, point cycling, row selection, narrow width, linear scale and a synthetic duplicate tie. These checks exercise logic and do not simulate all browser layout behavior.

```sh
node <<'NODE'
const fs=require('fs'),vm=require('vm'),assert=require('assert').strict;
const html=fs.readFileSync('FRONTIER.html','utf8');
const nodes={};for(const [,id] of html.matchAll(/ id="(\w+)"/g))nodes[id]={value:'',dataset:{},clientWidth:810,clientHeight:342,setAttribute(){},getBoundingClientRect(){return {left:0,top:0}}};
const context=vm.createContext({document:{getElementById:k=>nodes[k]},window:{addEventListener(){}}});
const run=s=>vm.runInContext(s,context);
for(const k of ['cost','metric','sort'])nodes[k].value={cost:'tokens',metric:'b256',sort:'out'}[k];
nodes.protect.checked=nodes.log.checked=true;
run(html.match(/<script>([\s\S]*)<\/script>/)[1]);
function verify(ref){
 let real=fs.readFileSync('tables/report/frontier_'+ref+'.csv','utf8').trim().split('\n').slice(1).map(s=>s.split(',').slice(0,2).join(' / ')).sort();
 let actual=JSON.parse(run('JSON.stringify(data.filter(r=>front.has(r.id)).map(name).sort())'));
 assert.deepEqual(actual,real);console.log(ref,actual.length);
}
verify('text');assert.equal(run('shown.length'),1120);
nodes.cost.value='bytes';nodes.cost.oninput();verify('bytes');
nodes.only.checked=true;nodes.only.oninput();assert.equal(run('shown.length'),32);
nodes.next.onclick();assert.equal(run('page'),1);nodes.prev.onclick();assert.equal(run('page'),0);
nodes.reset.onclick();nodes.rep.value='Raw';nodes.ce.value='0';nodes.ce.oninput();assert(run("shown.length>0&&shown.every(r=>r.ce===0&&r.group==='Raw')"));
nodes.limit.value='1000';nodes.limit.oninput();assert(run('shown.every(r=>r.tokens<=1000)'));
nodes.query.value='nonsense';nodes.query.oninput();assert.equal(run('shown.length'),0);
nodes.reset.onclick();for(let k of 'full k1 k3 k5 k10 k20 b128 b256 b512 b1000'.split(' ')){
 nodes.metric.value=k;nodes.metric.oninput();assert.equal(run('pos.length'),1120);assert(!/NaN|Infinity|undefined/.test(nodes.plot.innerHTML));}
nodes.reset.onclick();let p=run("pos.find(t=>t.r.rank==='ce_lift'&&t.r.arm==='raw_all')");
let click={clientX:p.i,clientY:p.j};nodes.plot.onclick(click);let a=run('pick.id');nodes.plot.onclick(click);assert.notEqual(a,run('pick.id'));
nodes.rows.onclick({target:{dataset:{id:'0'}}});assert.equal(run('pick.id'),0);
nodes.protect.checked=false;nodes.protect.oninput();nodes.log.checked=false;nodes.log.oninput();
nodes.plot.clientWidth=290;run('plot()');assert(!/NaN|Infinity|undefined/.test(nodes.plot.innerHTML));
assert.equal(run("pareto([{id:0,t:1,s:2},{id:1,t:1,s:2},{id:2,t:2,s:2},{id:3,t:1,s:1}],'t','s',false).size"),2);
console.log('Explorer checks passed');
NODE
```

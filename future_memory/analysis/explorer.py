from lib9 import *
T=rows('results/transfer/means.csv')
C=rows('results/ranked.csv')
a=[]
for x in T:
    r=next(r for r in C if all(r[k]==x[k] for k in ['n','mode','d','k','t']))
    a.append([x[k] for k in ['n','d','mode','k','t','usable','estimate','act']]+[r['fixed_alt']])
template="""<!DOCTYPE html><html lang="en"><meta charset="UTF-8"><style>
body{font:16px/1.5 system-ui,sans-serif;color:#173847;margin:1.1em}h2{font:1.8em Georgia,serif}label{display:inline-block;margin:0 1em 1em 0}select{display:block;font:inherit;border:1px solid #98b9b6;border-radius:5px;background:white;padding:.3em}.panel{display:flex;flex-wrap:wrap;gap:1em}section{flex:1;min-width:300px}b{color:#00746c}p{max-width:76ch}svg{display:block;max-width:100%;font-size:13px}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}td,th{text-align:right;border-bottom:1px solid #cfe1df;padding:.38em;font-size:14px}th{background:#e7f2ef}.win{color:#036b68;font-weight:700}</style>
<h2>When does a description stop identifying one plan?</h2>
<p>Choose how often details change and how many a speaker supplies together. Each row averages ten synthetic streams. A reference is usable if it identifies exactly one owner. A correct refusal still leaves the intended plan unknown.</p>
<label>Plans<select id="n"><option>8</option><option>16</option></select></label>
<label>Values per field<select id="d"><option>9</option><option>5</option></select></label>
<label>Updates<select id="mode"><option value="local">Refresh one field</option><option value="iid">Refresh every field</option></select></label>
<label>Details in reference<select id="k"><option>2</option><option>3</option><option>1</option></select></label>
<div class="panel"><section><b>Usable references</b> · dashed line shows prediction
<svg id="plot" viewBox="0 0 450 275"></svg><p id="caption"></p></section><section><table><thead><tr><th>Versions</th><th>Usable</th><th>Predicted</th><th>Action B</th><th>Other B</th></tr></thead><tbody id="out"></tbody></table></section></div>
<p>Action B stores only enough to name one owner or reject a request. Other B is the smallest mean byte count among the fixed comparison codecs. Bold marks cheaper action storage. These are typed states. No language model is involved in the plotted results.</p>
<script>
const data=DATAHERE,el=id=>document.getElementById(id),pc=z=>(100*z).toFixed(1)+'%';
function render(){
 const a=data.filter(r=>['n','d','mode','k'].every((k,i)=>el(k).value===r[i])).sort((a,b)=>a[4]-b[4]);
 const x=i=>49+i*53,y=t=>220-195*t;
 let f='';
 for(let i=0;i<=4;i++)f+='<path stroke="#dce6e5" d="M45 '+y(i/4)+'h380"/><text x="4" y="'+(y(i/4)+5)+'">'+(25*i)+'%</text>';
 for(let j of [5,6])f+='<polyline fill="none" stroke="'+(j===5?'#00746c':'#b55d27')+'" stroke-width="2.5" stroke-dasharray="'+(j===5?'0':'5 4')+'" points="'+a.map((r,i)=>x(i)+','+y(r[j])).join(' ')+'"/>';
 a.forEach((r,i)=>f+='<circle r="4" fill="#00746c" cx="'+x(i)+'" cy="'+y(r[5])+'"/><text x="'+x(i)+'" y="244" text-anchor="middle">'+r[4]+'</text>');
 el('plot').innerHTML=f+'<text x="230" y="269" text-anchor="middle">Total versions across plans</text>';
 el('out').innerHTML=a.map(r=>'<tr><td>'+r[4]+'</td><td>'+pc(r[5])+'</td><td>'+pc(r[6])+'</td><td class="'+(+r[7]<+r[8]?'win':'')+'">'+(+r[7]).toFixed(1)+'</td><td>'+(+r[8]).toFixed(1)+'</td></tr>').join('');
 let b=a.find(r=>+r[7]<+r[8]);el('caption').textContent=b?'The first measured byte saving occurs at '+b[4]+' versions. Only '+pc(b[5])+' of historical references still identify a single plan.':'The action table never uses fewer bytes on these measured prefixes.';
}
document.querySelectorAll('select').forEach(e=>e.addEventListener('change',render));render();
</script></html>"""
assert len(a)==192
Path('EXPLORER.html').write_text(template.replace('DATAHERE',json.dumps(a)))

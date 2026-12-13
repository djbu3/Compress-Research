const {readFileSync}=require('fs'),vm=require('vm'),assert=require('assert'),html=readFileSync('EXPLORER.html','utf8');
const objs={},ctx={document:{getElementById:id=>objs[id]??={addEventListener(){}}}};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],ctx);
assert(objs.limits.innerHTML.includes('50.00%'));assert(objs.empirical.innerHTML.includes('73.96%'));
for(let b=40;b<=150;b++){ctx.setBudget(b);assert(!/NaN|undefined/.test(objs.limits.innerHTML+objs.empirical.innerHTML))}
ctx.setBudget(128);assert(objs.limits.innerHTML.includes('84.86%'));assert(objs.empirical.innerHTML.includes('86.04%'));
console.log('111 budget positions rendered. Checked 80 and 128.');

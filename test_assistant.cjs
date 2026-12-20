const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
class Element {
 constructor(txt='',val=''){this.children=[];this.value=val;this.textContent=txt;this.checked=false}
 append(...nodes){this.children.push(...nodes)}
 prepend(n){this.children.unshift(n)}
 replaceChildren(...n){this.children=n}
 add(n){this.append(n)}
 setAttribute(){}
}
const nodes={},get=id=>nodes[id]??=new Element();
const document={getElementById:get,querySelectorAll:()=>[],createElement:t=>new Element()};
const c=vm.createContext({document,Option:Element,assert,console,confirm:()=>true});
vm.runInContext(fs.readFileSync('alexa_local_bridge/interface.html','utf8').split('<script>')[1].split('</script>')[0],c)
const result=vm.runInContext(`
const rows=validate([
 {id:'light.a',name:'A',device_class:'-',origin:'zigbee',enabled:true,room:'Salon'},
 {id:'switch.b',name:'Lampe Salon',device_class:'outlet',origin:'tuya',enabled:true,room:'Bureau'},
 {id:'cover.c',name:'C',device_class:'garage',room:'Salon'}]);
const readings=new Map([['light.a',{capabilities:['Marche / arrêt'],state:'off'}]]);
install(rows,false,readings);
assert.equal(assess(rows[2],null,false).level,'blocked');
assert.equal(assess(rows[0],readings.get('light.a'),false).level,'candidate');
assert.equal(matrixFor(rows,readings,false).tuya.check,1);
assert.equal(scoped(rows,'rSalon','zigbee').length,1);
assert.equal(scoped(rows,'rSalon','tuya').length,0);
assert.equal(suggestName(rows[0],new Set(['lampe salon'])),'Lampe Salon 2');
$('scopeRoom').value='rSalon';setupView();
$('useName').onclick();assert.equal(items[0].name,'Lampe Salon 2');
$('deviceOrigin').value='tuya';$('deviceOrigin').onchange();
assert.equal(items[0].origin,'tuya');
$('clearRoom').onclick();
assert.equal(items[0].enabled,false);assert.equal(items[1].enabled,true);
items[0].enabled=true;items[0].name='Lampe : #1';
mergeInventory(rows.map(x=>({...x,origin:undefined})),false);
assert.equal(items[0].origin,'tuya');
assert.equal(recoverFields({entities:items},{entities:[{...items[0],origin:'zigbee'}]},{origin:true}).entities[0].origin,'zigbee');
$('format').value='fragment';update();const fragment=yaml;
$('format').value='section';update();const section=yaml;
assert.ok(section.startsWith('alexa:'));
assert.ok(!section.includes('cover.c'));
assert.ok(section.indexOf('switch.b')<section.indexOf('light.a'));
assert.ok(!section.includes('tuya'));
$('addEvents').checked=true;update();const events=yaml;
items[1].name=items[0].name;update();assert.equal(yaml,'');
JSON.stringify({fragment,section,events});
`,c);
console.log(process.argv.includes('--yaml')?result:'RC5 OK · assistant, origine, nom unique, filtre par pièce et formats YAML');

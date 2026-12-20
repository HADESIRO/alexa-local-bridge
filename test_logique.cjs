const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
class Element {
 constructor(tag,txt=''){this.children=[];this.value='';this.textContent=txt;this.checked=false}
 append(...nodes){this.children.push(...nodes)}
 prepend(n){this.children.unshift(n)}
 replaceChildren(...n){this.children=n}
 add(n){this.append(n)}
 setAttribute(){}
}
const nodes={},get=id=>nodes[id]??=new Element();
const document={getElementById:get,querySelectorAll:()=>[],createElement:t=>new Element(t)};
let c=vm.createContext({document,Option:Element,assert,console});
vm.runInContext(fs.readFileSync('alexa_local_bridge/interface.html','utf8').split('<script>')[1].split('</script>')[0],c)
vm.runInContext(`
assert.equal(items.length,6);assert.ok(yaml.includes('light.salon'));
$('raw').value='light.test | - | 0 | Test\\nswitch.bureau | - | 0 | Test\\nscene.soir | - | 0 | Soir';
$('apply').onclick();assert.equal(items.length,3);assert.equal(yaml,'');
items[0].enabled=items[1].enabled=true;update();assert.equal(yaml,'');
items[1].name='Bureau';update();assert.ok(yaml.includes('switch.bureau'));
items[2].enabled=true;update();assert.equal(yaml,'');
items[2].actions_reviewed=true;update();assert.ok(yaml.includes('scene.soir'));
$('example').onclick();assert.equal($('stats').children[3].children[0].textContent,4140);
assert.ok($('loglist').children[0].textContent.includes('403'));
report('bad','');assert.equal($('stats').children.length,0);
assert.throws(()=>parse('bad'));assert.throws(()=>parse('light.a | - | 0\\nlight.a | - | 0'));
install(parse('sensor.a | temperature | 0'),false);items[0].enabled=true;update();assert.equal(yaml,'');
$('events').checked=true;update();assert.ok(yaml.includes('sensor.a'));
console.log('Tests de logique OK');
`,c)
vm.runInContext(`
const actual=[{id:'sensor.a',name:'Temp',device_class:'temperature',state:'21',features:1},{id:'light.real',name:'Spot',device_class:'-',state:'on',features:0}];
items[0].name='Ma sonde';
mergeInventory(actual,false);
assert.equal(items[0].name,'Ma sonde');assert.equal(items[0].enabled,true);
assert.equal(items[1].enabled,false);assert.equal(snapshot.get('sensor.a').state,'21');
assert.ok(!JSON.stringify(items).includes('state'));
console.log('Fusion OK');
`,c)
Element.prototype.style={};
vm.runInContext(`
dashboard({items:[{name:'Lampe',state:'unavailable'},{state:'on'}],samples:[12,43],history:[{at:123,id:'light.test',old:'off',new:'on'}]});
assert.equal($('kpis').children[1].children[0].textContent,1);
assert.equal($('chart').children.length,2);
assert.equal($('changes').children.length,1);
assert.equal($('unavailable').textContent,'Lampe');
console.log('Suivi OK');
`,c)
vm.runInContext(`
items[0].room="Bureau";items[0].room_manual=true;
mergeInventory(actual,false);
assert.equal(items[0].room,"Bureau");
$('roomFilter').value="rBureau";render();
assert.equal($('rows').children.length,1);
assert.ok(matchesRoom(items[0]));assert.ok(!matchesRoom(items[1]));
assert.ok(!yaml.includes("Bureau"));
$('roomFilter').value='-';render();assert.equal($('rows').children.length,1);
assert.throws(()=>validate([{...items[0],room:"x".repeat(81)}]));
console.log("Pièces et fusion OK");
`,c)
vm.runInContext(`
install([],false);
const office=[{id:'light.bureau',name:'Lampe',device_class:'-',ha_room:'Bureau'}];
mergeInventory(office,false);
assert.equal(items[0].room,'Bureau');
syncRooms(new Map([['light.bureau',{ha_room:'Séjour'}]]));
assert.equal(items[0].room,'Séjour');
items[0].room_manual=true;
mergeInventory(office,false);
assert.equal(items[0].room,'Séjour');
items[0].room_manual=false;
syncRooms(new Map([['light.bureau',{ha_room:null}]]));
assert.equal(items[0].room,'Séjour');
syncRooms(new Map([['light.bureau',{ha_room:''}]]));
assert.equal(items[0].room,'');
$('example').onclick();
assert.ok($('suggestions').children[0].textContent.includes('Cloudflare'));
console.log("Synchronisation, retrait, priorité manuelle et diagnostic 403 OK");
`,c)

c.AbortSignal=AbortSignal;
vm.runInContext(`
(async()=>{
 const list=validate(parse('light.salon | - | 0 | Éclairage-Salon\\nswitch.coin | - | 0 | eclairage salon\\nlight.test | - | 0 | Éclairage salon'));
 list[0].enabled=list[1].enabled=true;
 const cache=new Map([['light.salon',{state:'unavailable'}],['switch.coin',{state:'unknown'}],['light.test',{state:'unavailable'}]]);
 const result=audit(list,cache);
 assert.equal(result.duplicates.length,1);
 assert.equal(result.duplicates[0].length,2);
 assert.equal(result.issues.length,2);
 cache.set('switch.coin',{state:'Absente de HA'});
 assert.match(audit(list,cache).issues[1][1],/Absente/);
 assert.equal(audit(list,new Map()).issues.length,0);
 assert.equal(voiceKey("L’entrée"),voiceKey("l entree"));
 install(list,false,cache);
 assert.ok(yaml);
 revision='r1';baseline=JSON.parse(JSON.stringify(currentProject()));
 review();assert.equal($('commit').disabled,true);
 const reverse={...baseline,entities:[...baseline.entities].reverse()};
 assert.equal(differences(baseline,reverse).length,0);
 items[0].room='Atelier';items[1].name='Coin';
 $('region').value='na';review();
 assert.equal($('delta').children.length,3);
 assert.equal($('commit').disabled,false);
 assert.equal(audit(items,cache).duplicates.length,0);
 assert.ok(differences(baseline,{...baseline,entities:[]}).some(x=>x.includes('auparavant')));
 assert.ok(differences(null,currentProject()).some(x=>x.startsWith('+ ')));
 console.log('RC3 OK · noms proches, sélection, états, ajouts, retraits, pièces et réglages');
 let calls=0;
 globalThis.fetch=async(path,opt)=>{
   calls++;assert.equal(path,'./project');assert.equal(JSON.parse(opt.body).revision,'r1');
   return {ok:false,json:async()=>({error:'Conflit'})};
 };
 items[0].name='Nouveau';await $('commit').onclick();
 assert.equal(calls,0);
 await $('commit').onclick();
 assert.equal(calls,1);assert.equal(revision,'r1');assert.match($('notice').textContent,/Conflit/);
 assert.notEqual(baseline.entities[0].name,items[0].name);
 globalThis.fetch=async()=>({ok:true,json:async()=>({revision:'r2'})});
 await $('commit').onclick();assert.equal(revision,'r2');assert.equal($('commit').disabled,true);
 assert.equal(baseline.entities[0].name,'Nouveau');
 items[0].name='Autre';assert.equal(baseline.entities[0].name,'Nouveau');
 const savedProject=JSON.parse(JSON.stringify(baseline));
 savedProject.entities[0].name='Depuis A';
 const savedB=JSON.parse(JSON.stringify(baseline));
 globalThis.fetch=async path=>({ok:true,json:async()=>path==='./history'?{entries:[{revision:'a'},{revision:'b'}],limit:5}:{revision:path.slice(-1),project:path.endsWith('a')?savedProject:savedB}});
 globalThis.confirm=()=>true;
 $('archiveTab').hidden=false;
 await loadHistory();
 assert.equal($('sourceA').children.length,2);
 $('sourceA').value='a';$('sourceB').value='b';
 await $('compareHistory').onclick();
 assert.equal($('historyDiff').children.length,1);
 $('takeNames').checked=true;
 following=false;
 await $('partial').onclick();
 assert.equal(items[0].name,'Depuis A');
 assert.equal(baseline.entities[0].name,'Nouveau');
 assert.equal(revision,'r2');
 assert.equal($('commit').disabled,false);
 console.log('RC4 OK · comparaison entre versions A et B et reprise sans écriture');
 console.log('RC3 OK · changement avant confirmation, conflit et sauvegarde simulée');
})()
`,c).catch(err=>{console.error(err);process.exitCode=1});

vm.runInContext(`
{
 const a={locale:'fr-FR',region:'eu',events_verified:true,addEvents:false,entities:[
 {id:'light.une',name:'Initial',room:'Entrée',room_manual:true,enabled:false},
 {id:'light.deux',name:'Privé',enabled:true}]};
 const b={locale:'en-US',region:'na',events_verified:true,addEvents:true,entities:[
 {id:'light.une',name:'Repris',room:'Salon',room_manual:false,enabled:true},
 {id:'light.trois',name:'Absent',enabled:true}]};
 const names=recoverFields(a,b,{names:true});
 assert.equal(names.entities.length,2);
 assert.equal(names.entities[0].name,'Repris');
 assert.equal(names.entities[0].enabled,false);
 assert.equal(names.entities[0].room,'Entrée');
 assert.equal(names.entities[1].name,'Privé');
 assert.equal(a.entities[0].name,'Initial');
 const other=recoverFields(a,b,{enabled:true,settings:true,rooms:true});
 assert.equal(other.entities[0].enabled,true);
 assert.equal(other.entities[0].room_manual,false);
 assert.equal(other.entities[0].room,'Salon');
 assert.equal(other.region,'na');
 assert.equal(other.events_verified,false);
 assert.equal(differences(a,a).length,0);
 assert.ok(differences(a,b).some(x=>x.startsWith('− ')));
 const clean=safeReport({status:'SECRET',areas:'SECRET',storage:'SECRET',name:'SECRET',ping:'SECRET',count:2,versions:4,revision:'SECRET',items:a.entities});
 assert.equal(clean.sauvegardes,4);
 assert.equal(clean.inventaire,2);
 assert.equal(clean.ping_ms,null);
 assert.doesNotMatch(JSON.stringify(clean),/SECRET|Privé|light|Entrée/);
 assert.equal(safeReport({status:'En direct'}).connexion,'active');
 console.log('RC4 OK · restauration par champ, comparaison et confidentialité du rapport');
}
`,c)
vm.runInContext(`
{
 const d={observed:'2026',rooms:{Bureau:{available:2,total:3,low:1}},origins:{},events:[],rows:[
 {id:'sensor.pile',name:'Pile',room:'Bureau',origin:'Non précisée',status:'Disponible',level:'12 %',low:true},
 {id:'light.bureau',status:'Indisponible',level:'—',low:false},
 {id:'switch.bureau',status:'Disponible',level:'—',low:false}
 ]};
 assert.equal(watchSummary(d.rooms)[0][2],'67 %');
 $('watchFilter').value='alert';drawMaintenance(d);
 assert.equal($('watchRows').children[0].children.length,3);
 $('watchFilter').value='battery';drawMaintenance(d);
 assert.equal($('watchRows').children[0].children.length,2);
 assert.equal($('watchKpi').children[3].children[0].textContent,1);
 console.log('RC6 OK · filtres de maintenance, alertes et disponibilité instantanée');
}
`,c)

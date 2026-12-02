const assert=require('node:assert/strict');const vm=require('node:vm');const fs=require('node:fs');const code=fs.readFileSync(require('node:path').join(__dirname,'../assets/locale.js'),'utf8');
function run({path='',query='',hash='',browser='en-US',saved=null,blocked=false}){const state={redirect:null,stored:saved};const url='https://junelegency.github.io/orbit-site/'+path+query+hash;const document={documentElement:{},addEventListener(){}};const window={location:{href:url,replace:x=>state.redirect=x},localStorage:{getItem(){if(blocked)throw Error();return saved},setItem(k,v){if(blocked)throw Error();state.stored=v}}};vm.runInNewContext(code,{URL,window,document,navigator:{languages:[browser],language:browser}});return {...state,lang:document.documentElement.lang};}
assert.match(run({browser:'en-US'}).redirect,/index.en.html$/);assert.equal(run({browser:'zh-CN'}).lang,'zh-CN');assert.equal(run({browser:'zh-TW'}).lang,'zh-CN');assert.match(run({browser:'fr-FR'}).redirect,/index.en.html$/);assert.equal(run({path:'index.en.html',saved:'en',browser:'zh-CN'}).lang,'en');assert.match(run({path:'evidence.html',query:'?lang=en',hash:'#playbooks',browser:'zh-CN',saved:'zh'}).redirect,/evidence.en.html\?lang=en#playbooks$/);assert.equal(run({query:'?lang=zh',browser:'en-US',blocked:true}).lang,'zh-CN');assert.match(run({query:'?lang=evil',browser:'en-US'}).redirect,/index.en.html\?lang=evil$/);assert.equal(run({path:'evidence.en.html',browser:'en-US'}).redirect,null);assert.match(run({path:'index.en.html',browser:'en-US',saved:'zh'}).redirect,/index.html$/);console.log('PASS: 10 language routing, preference, storage failure, and hash cases');

assert.match(run({path:'compatibility.html',browser:'en-US',hash:'#native-checklist'}).redirect,/compatibility.en.html#native-checklist$/);
assert.equal(run({path:'compatibility.en.html',query:'?lang=en',browser:'zh-CN'}).lang,'en');
assert.match(run({path:'compatibility.en.html',saved:'zh'}).redirect,/compatibility.html$/);
console.log('PASS: compatibility report locale routing');

assert.match(run({path:'capabilities.html',query:'?lang=en',hash:'#connectors',blocked:true}).redirect,/capabilities.en.html\?lang=en#connectors$/);
assert.equal(run({path:'capabilities.en.html',browser:'en-US'}).lang,'en');

assert.match(run({path:'display-modes.html',query:'?lang=en',hash:'#companion',blocked:true}).redirect,/display-modes.en.html\?lang=en#companion$/);
assert.equal(run({path:'display-modes.en.html',browser:'en-US'}).lang,'en');

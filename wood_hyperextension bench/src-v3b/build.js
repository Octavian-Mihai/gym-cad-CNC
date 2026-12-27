const fs=require('fs');
const b=fs.readFileSync(__dirname+'/out.js','utf8').replace(/<\/script>/g,'<\\/script>');
const t=fs.readFileSync(__dirname+'/template.html','utf8');
fs.writeFileSync(''+__dirname+'/../hyper-bench-v3b-3d.html',t.replace('/*BUNDLE*/',()=>b));
console.log('ok',b.length);

// Run from the release root with gltf-validator installed.
const fs = require('node:fs');
const validator = require('gltf-validator');
const summary = {validator:validator.version(),files:0,errors:0,warnings:0,issues:{}};
async function main(){
  for(const dir of ['.','levels','pieces','variants','planting']){
    for(const name of fs.readdirSync(dir).filter(f=>f.endsWith('.glb')).sort()){
      const file=dir+'/'+name;
      const {issues}=await validator.validateBytes(new Uint8Array(fs.readFileSync(file)), {uri:file,maxIssues:0});
      summary.files++;
      summary.errors+=issues.numErrors;
      summary.warnings+=issues.numWarnings;
      for(const m of issues.messages.filter(row=>row.severity<2)){
        const item=summary.issues[m.code]??={count:0,file,first:m};
        item.count++;
      }
    }
  }
  console.log(JSON.stringify(summary,null,2));
  if(summary.errors || summary.warnings)process.exitCode=1;
}
main().catch(err=>{console.error(err);process.exitCode=1;});

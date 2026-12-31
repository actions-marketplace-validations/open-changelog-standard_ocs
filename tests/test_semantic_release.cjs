'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs/promises'),os=require('node:os'),path=require('node:path');
const plugin=require('../integrations/semantic-release/index.cjs');
(async()=>{
 const cwd=await fs.mkdtemp(path.join(os.tmpdir(),'ocs-semantic-'));
 try{
   const context={cwd,nextRelease:{version:'1.2.0'},commits:[{message:'fix: Fixed duplicate emails.',author:{email:'must-not-expose@example.invalid'}}],releases:[{name:'fixture'}],logger:{log(){}}};
   await plugin.success({},context);
   const meta=JSON.parse(await fs.readFile(path.join(cwd,'ocs-release-input','release.json'),'utf8'));
   const commits=JSON.parse(await fs.readFile(path.join(cwd,'ocs-release-input','commits.json'),'utf8'));
   assert.deepEqual(meta,{published:true,version:'1.2.0'});assert.deepEqual(commits,['fix: Fixed duplicate emails.']);
   await assert.rejects(plugin.success({outputDir:'../bad'},context));
   await assert.rejects(plugin.success({},context));
   await assert.rejects(plugin.success({outputDir:'no-publish'},{...context,releases:[]}));
   await plugin.success({outputDir:'dry-run'},{...context,options:{dryRun:true}});
   await assert.rejects(fs.stat(path.join(cwd,'dry-run')));
   console.log('5 semantic-release hook checks passed');
 }finally{await fs.rm(cwd,{recursive:true,force:true});}
})().catch(e=>{console.error(e.message);process.exit(1);});

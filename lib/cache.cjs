// MIT. Original ZSH integration to the unchanged MIT SocialMediaScraper stdio client.
'use strict';
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),crypto=require('node:crypto');
const {execFileSync}=require('node:child_process');
const config=require('./__socialmediascraper_package.json');
const cache=path.resolve(process.env.SOCIALMEDIASCRAPER_ZSH_CACHE || path.join(process.env.XDG_CACHE_HOME || path.join(os.homedir(),'.cache'),'socialmediascraper-zsh','0.1.1-linux-x64'));
function sha(bytes){return crypto.createHash('sha256').update(bytes).digest('hex');}
function checkRuntime(){if(process.platform!=='linux'||process.arch!=='x64'||Number(process.versions.node.split('.')[0])<20)throw Error('Requires Linux x64 and Node >=20; no other platform is supported by this version');}
function verify(dir){
  for(const [name,hash] of Object.entries({...config.original13Hashes,...config.extraHashes})){
    if(sha(fs.readFileSync(path.join(dir,name)))!==hash)throw Error('Cached client integrity mismatch: '+name);
  }
  for(const [name,[version,license]] of Object.entries(config.dependencies)){
    const base=path.join(dir,'node_modules',name),p=JSON.parse(fs.readFileSync(path.join(base,'package.json'),'utf8'));
    if(p.version!==version||p.license!==license)throw Error('Dependency metadata mismatch: '+name);
    if(!fs.readdirSync(base).some(x=>/^licen[cs]e(?:\.|$)/i.test(x)&&fs.statSync(path.join(base,x)).size>0))throw Error('Missing dependency license: '+name);
  }
}
async function setup(){
  checkRuntime();
  if(fs.existsSync(cache)){verify(cache);return cache;}
  const parent=path.dirname(cache);fs.mkdirSync(parent,{recursive:true});
  const stage=fs.mkdtempSync(path.join(parent,'.socialmediascraper-stage-'));
  try{
    const response=await fetch(config.bundleURL,{signal:AbortSignal.timeout(60000)});
    if(!response.ok)throw Error('Public package download failed with HTTP '+response.status);
    let size=0;const chunks=[];
    for await(const chunk of response.body){size+=chunk.length;if(size>config.bundleBytes)throw Error('Package download exceeded its fixed size');chunks.push(chunk);}
    const bytes=Buffer.concat(chunks);
    if(size!==config.bundleBytes||sha(bytes)!==config.bundleSHA256)throw Error('Public package size/SHA256 mismatch');
    const archive=path.join(stage,'bundle.tar.gz');fs.writeFileSync(archive,bytes);
    const opts={encoding:'utf8',timeout:15000,killSignal:'SIGKILL',maxBuffer:4*1024*1024};
    const entries=execFileSync('tar',['-tzf',archive],opts).split('\n').filter(Boolean);
    if(!entries.length||entries.some(x=>x.startsWith('/')||x.split('/').includes('..')||!(x==='socialmediascraper-mcp'||x.startsWith('socialmediascraper-mcp/'))))throw Error('Unsafe archive path');
    const modes=execFileSync('tar',['-tvzf',archive],opts).split('\n').filter(Boolean);
    if(modes.some(x=>!['-','d'].includes(x[0])))throw Error('Archive links or special files are not supported');
    const dir=path.join(stage,'client');fs.mkdirSync(dir);
    execFileSync('tar',['-xzf',archive,'--strip-components=1','--no-same-owner','--no-same-permissions','-C',dir],opts);
    verify(dir);
    // Never replace an existing directory, including one created concurrently.
    if(fs.existsSync(cache))throw Error('Cache appeared during setup; refusing to replace it');
    fs.renameSync(dir,cache);return cache;
  }finally{fs.rmSync(stage,{recursive:true,force:true});}
}
module.exports={setup,verify,cache};

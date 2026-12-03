// MIT. Original file-driven CLI, ZSH wrapper, not a new provider SDK.
'use strict';
const fs=require('node:fs'),path=require('node:path');
const {setup}=require('./cache.cjs');
const {call}=require('./__socialmediascraper_rpc.cjs');
const help=`socialmediascraper: offline social-data request planning

Requires ZSH, Node >=20, tar, Linux x64.
  socialmediascraper setup
  socialmediascraper search --query TEXT [--limit 1..20]
  socialmediascraper inspect --operation ID
  socialmediascraper preview --operation ID --parameters-file JSON_FILE

JSON stdout, errors stderr/nonzero. Parameter files must be regular UTF-8 JSON
objects, <=64 KiB; symlinks are rejected. No execution command or API key input.
setup (also the first valid command) downloads one fixed public GitHub bundle;
later commands use the verified local cache. --help never starts setup.
The free MIT client uses a dated 197-operation snapshot; data service is separate
and paid. Preview sends no data request and is not an account billing cap.
Website: https://socialmediascraper.org/
Current docs: https://socialmediascraper.org/docs/
`;
function parse(argv){
  if(argv.length===0 || argv.length===1&&['help','--help','-h'].includes(argv[0]))return {help:true};
  const [command,...rest]=argv;
  if(command==='setup'&&rest.length===0)return {setup:true};
  const allowed={search:['query','limit'],inspect:['operation'],preview:['operation','parameters-file']}[command];
  if(!allowed)throw Error('Only setup, search, inspect and preview are available; use --help. Execution is not available.');
  const flags={};
  for(let i=0;i<rest.length;i+=2){
    const key=rest[i].startsWith('--')?rest[i].slice(2):'';
    if(!allowed.includes(key)||Object.hasOwn(flags,key)||rest[i+1]===undefined)throw Error('Unknown, repeated or incomplete flag; use --help');
    flags[key]=rest[i+1];
  }
  if(command==='search'){
    const limit=flags.limit===undefined?5:Number(flags.limit);
    if(!flags.query||!flags.query.trim()||flags.query.length>200||!Number.isInteger(limit)||limit<1||limit>20)throw Error('search requires --query (1..200 chars) and optional integer --limit 1..20');
    return {tool:'search_operations',args:{query:flags.query,limit}};
  }
  if(!flags.operation||flags.operation.length>200)throw Error('--operation must be an exact ID (1..200 chars)');
  if(command==='inspect')return {tool:'inspect_operation',args:{operation_id:flags.operation}};
  if(!flags['parameters-file'])throw Error('preview requires --parameters-file');
  const file=flags['parameters-file'];
  let fd,parameters;
  try{
    fd=fs.openSync(file,fs.constants.O_RDONLY|fs.constants.O_NOFOLLOW|fs.constants.O_NONBLOCK);
    const stat=fs.fstatSync(fd);
    if(!stat.isFile()||stat.size>65536)throw Error('Parameter file must be regular and <=64 KiB');
    const bytes=Buffer.alloc(65537),size=fs.readSync(fd,bytes,0,bytes.length,0);
    if(size>65536)throw Error('Parameter file grew beyond 64 KiB');
    try{parameters=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes.subarray(0,size)));}catch{throw Error('Parameter file must contain valid UTF-8 JSON');}
  }finally{if(fd!==undefined)fs.closeSync(fd);}
  if(!parameters||Array.isArray(parameters)||typeof parameters!=='object')throw Error('Parameter file must contain a JSON object');
  return {tool:'preview_request',args:{operation_id:flags.operation,parameters,idempotency_key:'zsh-local-preview-0001',request_count:1}};
}
async function main(argv){
  const input=parse(argv); // Reject invalid flags/files/execution before setup or network.
  if(input.help){process.stdout.write(help);return;}
  const cache=await setup();
  if(input.setup){console.log(JSON.stringify({ok:true,cache,archive_version:'0.1.1',server_info_version:'0.1.0',request_sent:false}));return;}
  console.log(JSON.stringify(await call(path.join(cache,'launcher.cjs'),input.tool,input.args)));
}
module.exports={main,parse};

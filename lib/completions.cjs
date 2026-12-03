// MIT. Read verified existing catalog only; never call setup/fetch/the backend.
'use strict';
const fs=require('node:fs'),path=require('node:path');
const {cache,verify}=require('./cache.cjs');
try {
  if(!fs.existsSync(cache))process.exit(0);
  verify(cache);
  const spec=JSON.parse(fs.readFileSync(path.join(cache,'catalog/openapi.json'),'utf8'));
  const ids=[];
  for(const item of Object.values(spec.paths||{}))for(const op of Object.values(item))if(op&&typeof op==='object'&&typeof op.operationId==='string'&&/^[A-Za-z0-9_]+$/.test(op.operationId))ids.push(op.operationId);
  process.stdout.write([...new Set(ids)].sort().join('\n')+(ids.length?'\n':''));
}catch { process.exitCode=0; } // Completion errors never download or replace cache.

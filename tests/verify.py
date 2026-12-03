import os,sys,pathlib,subprocess,json,hashlib,urllib.parse,shlex,select,time,pty,signal
ROOT=pathlib.Path(__file__).resolve().parents[1];T=pathlib.Path(os.environ['SMS_ZSH_TEST_DIR']);CLONE=T/'plugin with spaces';CACHE=T/'client';checks=[]
ENV=dict(os.environ)
for k in list(ENV):
 if k in ['NODE_OPTIONS','SOCIALMEDIASCRAPER_API_KEY','OPENAI_API_KEY','ANTHROPIC_API_KEY','GEMINI_API_KEY']:ENV.pop(k)
ENV.update(SOCIALMEDIASCRAPER_ZSH_CACHE=str(CACHE),SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS='false',SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD='0',XDG_CACHE_HOME=str(T/'xdg-cache'),ZDOTDIR=str(T/'zdot'))
ZSH=subprocess.check_output(['which','zsh'],text=True).strip();PLUGIN=CLONE/'socialmediascraper.plugin.zsh'
def check(n,x):
 if not x:raise AssertionError(n)
 checks.append(n);print('ZSH_CHECK '+n,flush=True)
def z(code,good=True):
 p=subprocess.run([ZSH,'-f','-c',code],env=ENV,text=True,capture_output=True,timeout=100)
 if good and p.returncode:raise AssertionError('ZSH command failed '+p.stderr[:1500])
 if not good and p.returncode==0:raise AssertionError('Invalid command unexpectedly succeeded')
 return p
SOURCE='source '+shlex.quote(str(PLUGIN))+'; '
CLEAN_FPATH='fpath=(/usr/share/zsh/functions/**/*(/N)); '
def cli(*args,good=True):return z(SOURCE+'socialmediascraper '+shlex.join(args),good)
def hashes():return {x:hashlib.sha256((CLONE/x).read_bytes()).hexdigest() for x in subprocess.check_output(['git','-C',str(CLONE),'ls-files'],text=True).splitlines()}
if sys.argv[1]=='online':
 assert not T.exists();T.mkdir();(T/'zdot').mkdir()
 subprocess.run(['git','clone','--quiet','https://github.com/shisan12323/zsh-socialmediascraper',str(CLONE)],check=True)
 subprocess.run(['git','-C',str(CLONE),'checkout','--quiet',os.environ['GITHUB_SHA']],check=True)
 check('actual public Git clone at CI tested source',subprocess.check_output(['git','-C',str(CLONE),'rev-parse','HEAD'],text=True).strip()==os.environ['GITHUB_SHA'])
 check('every native cloned tracked source byte matches CI checkout',all((ROOT/k).read_bytes()==(CLONE/k).read_bytes() for k in hashes()))
 for f in [PLUGIN,CLONE/'completions/_socialmediascraper']:subprocess.run([ZSH,'-n',str(f)],check=True)
 check('real ZSH syntax checks',True)
 p=z(SOURCE+'print -r -- LOADED');check('native plugin source has no cache preparation',p.stdout.strip()=='LOADED' and not CACHE.exists())
 p=cli('--help');check('native help has website and no setup','https://socialmediascraper.org/' in p.stdout and not CACHE.exists())
 p=z(SOURCE+SOURCE+'print -rl -- $fpath');check('repeated source does not duplicate fpath',p.stdout.splitlines().count(str(CLONE/'completions'))==1)
 p=z('socialmediascraper(){ print -r -- PRESERVED; }; '+SOURCE+'socialmediascraper');check('preexisting foreign function is not overwritten',p.stdout.strip()=='PRESERVED')
 files=[]
 for name,data in [('array.json',b'[1]'),('large.json',b' '*65537),('invalid.json',b'{"handle":"\xff"}')]:
  f=T/name;f.write_bytes(data);files.append(str(f))
 target=T/'object.json';target.write_text('{"handle":"example"}');symlink=T/'symlink.json';symlink.symlink_to(target);fifo=T/'fifo.json';os.mkfifo(fifo)
 invalid=[['execute'],['search','--query','x','--bogus','y'],['search','--query','x','--query','y']]+[['preview','--operation','tiktok_profile','--parameters-file',f] for f in files+[str(symlink),str(fifo)]]
 for args in invalid:cli(*args,good=False)
 check('eight invalid command/flags/file cases fail before setup',len(invalid)==8 and not CACHE.exists())
 p=subprocess.run(['node',str(CLONE/'lib/completions.cjs')],env=ENV,text=True,capture_output=True,check=True)
 check('operation completion before setup is empty without cache',p.stdout=='' and not CACHE.exists())
 CACHE.mkdir();sentinel=CACHE/'sentinel';sentinel.write_text('user data');cli('setup',good=False);check('unknown existing cache is retained',sentinel.read_text()=='user data');sentinel.unlink();CACHE.rmdir()
 p=cli('setup');check('native setup downloads and validates fixed public bundle',json.loads(p.stdout)['request_sent'] is False and (CACHE/'launcher.cjs').is_file())
 check('no setup staging remains',not list(T.glob('.socialmediascraper-stage-*')))
 (T/'source-hashes.json').write_text(json.dumps(hashes(),sort_keys=True))
 print('ZSH_ONLINE_VERIFIED '+json.dumps({'checks':checks,'zsh':subprocess.check_output([ZSH,'--version'],text=True).strip(),'node':subprocess.check_output(['node','--version'],text=True).strip(),'sourceCommit':os.environ['GITHUB_SHA']}),flush=True)
elif sys.argv[1]=='offline':
 check('real empty Linux network namespace',not any(x in pathlib.Path('/proc/net/dev').read_text() for x in ['eth0','ens3','enp']))
 p=cli('search','--query','instagram profile','--limit','3');check('native ZSH to actual offline MCP search',json.loads(p.stdout)['request_sent'] is False and 'instagram_search_profiles' in p.stdout)
 p=cli('inspect','--operation','tiktok_profile');check('native operation inspection',json.loads(p.stdout)['request_sent'] is False)
 f=T/'参数 with spaces.json';f.write_text(json.dumps({'handle':'例子🌱'},ensure_ascii=False));before=f.read_bytes()
 p=cli('preview','--operation','tiktok_profile','--parameters-file',str(f));d=json.loads(p.stdout)
 check('actual Unicode and spaces JSON-file round trip',d['request_sent'] is False and urllib.parse.parse_qs(urllib.parse.urlparse(d['url']).query).get('handle')==['例子🌱'] and f.read_bytes()==before)
 cli('inspect','--operation','not_a_real_operation',good=False);check('unknown operation refused without fallback',True)
 default=z(SOURCE+'autoload -Uz compinit; compinit -D; print -r -- ${_comps[socialmediascraper]-EMPTY}; autoload -Uz compaudit; compaudit || true');print('ZSH_DEFAULT_FPATH_DIAGNOSTIC '+json.dumps({'stdout':default.stdout,'stderr':default.stderr}),flush=True)
 p=z(CLEAN_FPATH+SOURCE+'autoload -Uz compinit; compinit -D; print -r -- ${_comps[socialmediascraper]}');check('native compinit with trusted distro fpath registers plugin completer',p.stdout.strip()=='_socialmediascraper')
 p=subprocess.run(['node',str(CLONE/'lib/completions.cjs')],env=ENV,text=True,capture_output=True,check=True);ids=p.stdout.splitlines();check('197 actual verified-cache operation completion candidates',len(ids)==197 and 'instagram_search_profiles' in ids)
 # Native interactive ZLE through a real PTY. No fake Tab, screenshots, or completion result stubs.
 pid,fd=pty.fork()
 if pid==0:os.execve(ZSH,[ZSH,'-f','-i'],ENV)
 def read_until(text,seconds=15):
  out=b'';deadline=time.monotonic()+seconds
  while time.monotonic()<deadline:
   if select.select([fd],[],[],0.2)[0]:
    try:out+=os.read(fd,65536)
    except OSError:break
    if text.encode() in out:return out
  raise AssertionError('Native ZSH PTY completion missing '+text+'; tail='+repr(out[-1200:]))
 try:
  os.write(fd,('unsetopt BEEP; PROMPT=""; '+CLEAN_FPATH+SOURCE+'autoload -Uz compinit; compinit -D; print ZSH_READY\n').encode());read_until('ZSH_READY\r\n')
  os.write(fd,b'socialmediascraper inspect --operation instagram_search_profil\t');read_until('instagram_search_profiles')
  check('actual native interactive ZLE Tab expands operation',True)
  os.write(fd,b'\x15exit\n')
 finally:
  try:os.killpg(pid,signal.SIGKILL)
  except ProcessLookupError:pass
  os.close(fd);os.waitpid(pid,0)
 original=CACHE/'src/cli.js';b=original.read_bytes();original.write_bytes(b+b'\n//tamper\n')
 try:
  p=cli('inspect','--operation','tiktok_profile',good=False)
  out=subprocess.check_output(['node',str(CLONE/'lib/completions.cjs')],env=ENV,text=True)
  check('tampered client refuses planning and suppresses completion','integrity mismatch' in p.stderr and out=='')
 finally:original.write_bytes(b)
 server=T/'server';server.write_text('#!/bin/sh\nexec env -i PATH="'+ENV['PATH']+'" LANG=C.UTF-8 SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0 node "'+str(CACHE/'launcher.cjs')+'" "$@"\n');server.chmod(0o755)
 p=subprocess.run(['node',str(CACHE/'smoke.cjs'),str(server)],env=ENV,text=True,capture_output=True,check=True,timeout=90);print(p.stdout,flush=True);check('separate original18 MCP assertions pass','HOMEBREW_MCP_PREVIEW_OK checks=18' in p.stdout)
 p=z(CLEAN_FPATH+'sms_unrelated(){ print RETAINED; }; '+SOURCE+'autoload -Uz compinit; compinit -D; socialmediascraper_unload; (( ! $+functions[socialmediascraper] && ! $+functions[socialmediascraper_unload] )); a=$?; [[ -z ${_comps[socialmediascraper]-} ]]; b=$?; print -r -- "$a $b"; print -rl -- $fpath; sms_unrelated')
 check('native unload removes functions completion and own fpath only',p.stdout.startswith('0 0\n') and str(CLONE/'completions') not in p.stdout.splitlines() and p.stdout.rstrip().endswith('RETAINED'))
 check('separate executable client cache intentionally remains',(CACHE/'launcher.cjs').exists())
 check('native load/completion/use/unload leaves source bytes unchanged',hashes()==json.loads((T/'source-hashes.json').read_text()))
 print('ZSH_OFFLINE_VERIFIED '+json.dumps({'checks':checks,'originalSdkAssertions':18,'providerCalls':0,'modelCalls':0,'paidCalls':0,'browserUsed':False,'platform':'Linux x64','pluginManagersVerified':False}),flush=True)
else:raise ValueError('phase')

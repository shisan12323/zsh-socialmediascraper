# SocialMediaScraper for ZSH

Original MIT ZSH functions and native completion for the unchanged [SocialMediaScraper](https://socialmediascraper.org/) Node stdio MCP client. This is an offline developer request planner, not a new SDK, model, hosted MCP or paid-data execution tool. AI-assisted on behalf of SocialMediaScraper.

## Requirements and loading

ZSH, Node >=20, Git and tar on Linux x64. Other platforms/architectures and plugin managers have not been tested. The `.plugin.zsh` convention is supplied; no installer or edits to HOME/global profiles are performed by this plugin.

```zsh
git clone https://github.com/shisan12323/zsh-socialmediascraper
git -C zsh-socialmediascraper checkout 149af6edabfd3dbb2eeff806d4802a8e85abf49c
source ./zsh-socialmediascraper/socialmediascraper.plugin.zsh
socialmediascraper --help
```

For a temporary shell, source the file explicitly; you decide whether to add it to your own shell configuration later. Loading/help never downloads the client. The first valid planning command automatically obtains the fixed dependency-complete bundle; optional `socialmediascraper setup` performs the same preparation. No npm installation/lifecycle script, gh login or provider key is required.

## File-driven workflow

```zsh
socialmediascraper search --query 'instagram profile' --limit 3
socialmediascraper inspect --operation tiktok_profile
printf '%s\n' '{"handle":"example"}' > parameters.json
socialmediascraper preview --operation tiktok_profile --parameters-file parameters.json
```

`example` is synthetic input, not real user data. JSON stdout contains the actual client's plan with `request_sent: false`, URL/body/dated estimate. Errors go to stderr and return nonzero. Query length is 1–200 characters, limit 1–20. Input must be a regular UTF-8 JSON object file <=64 KiB; arrays, invalid UTF-8, symlinks, FIFOs and repeated/unknown flags are rejected before setup. Shell redirection is explicit; no hidden output-file overwrite occurs.

If completion is already initialized it is registered on load. Otherwise source the plugin before your normal `autoload -Uz compinit; compinit`. It supplies command/flag/JSON-file completion; operation IDs come only from an existing verified local cache. Completion never calls setup or the API and is empty for operation IDs before setup or on an integrity error. A real native PTY/ZLE test verified Tab expansion of `instagram_search_profil` into the full operation ID in a clean completion environment. Plugin-manager loading itself remains untested.

## Cache, costs and limits

The existing client bundle is archive0.1.1/serverInfo0.1.0, with a dated197-operation catalog; no live price/schema discovery is claimed. Setup validates fixed archive size/SHA, 13 original source files, launcher/smoke/locks and eight dependency versions/licenses before use. Downloads are bounded60seconds, archive commands15seconds/SIGKILL, replies15seconds/4MiB. Existing unknown caches and changed fixed bytes/metadata are rejected, never replaced; dependency payload files are not individually rehashed, so keep the executable-code cache private and trusted.

Cache: `$SOCIALMEDIASCRAPER_ZSH_CACHE` if set to an empty dedicated user-owned path, otherwise `$XDG_CACHE_HOME/socialmediascraper-zsh/0.1.1-linux-x64` or the ordinary user cache equivalent. Provider keys and NODE_OPTIONS are excluded from the MCP child, paid execution forced off and process budget zero. There is no execute function, automatic paid retry or model call. The independent data backend is paid and requires separate account/key/prepayment/opt-in/current-price approval in a separate integration. A preview/process budget is not an account billing cap.

[Current provider docs](https://socialmediascraper.org/docs/) · [20 scenario guides](https://github.com/aistudio12/socialmediascraper-mcp/blob/724ae6103d7f12b5212e3e60ad5399f2b64fd36e/docs/skills/index.md) · [original MIT adapter](https://github.com/aistudio12/socialmediascraper-mcp-node)

## Unload and verification

`socialmediascraper_unload` removes this plugin's function/completion registration/fpath entry in the current shell; it retains unrelated functions/configuration and the separate client cache. Removing the cloned repository does not erase that cache. Only remove your own dedicated cache if no longer used.

**Actual verification passed:** [run 47124335519](https://github.com/shisan12323/zsh-socialmediascraper/actions/runs/47124335519), source `149af6edabfd3dbb2eeff806d4802a8e85abf49c`, Ubuntu24.04 Linux x64, ZSH5.9 and Node22.23.5. All **25 integration checkpoints** and the **separate original18 MCP assertions** passed, not43 additional unique integration tests. Actual public Git clone/byte comparison, source/help without setup, repeated-source/foreign-function retention, eight invalid-input cases, fixed public bundle setup and unknown-cache refusal passed. In a real empty Linux network namespace, actual stdio search/inspect/Unicode-spaces File preview, 197 verified-cache completion candidates, native compinit registration, real interactive PTY/ZLE Tab expansion, tamper refusal, original18 and native unload/cache retention all passed. Tracked source bytes remained unchanged. First setup uses public downloads; it is not claimed network-isolated.

The [first run](https://github.com/shisan12323/zsh-socialmediascraper/actions/runs/47122230022) failed during default-runner completion initialization. The next run retained its diagnosis: normal `compaudit` flagged `/usr/share/zsh/vendor-completions` and `/usr/share/zsh`; noninteractive `compinit` aborted. The harness isolated trusted distro function paths (`/usr/share/zsh/functions`) and the plugin's own completion directory, without `compinit -u`/`-i`, changing global permissions or disabling security checks. The plugin/runtime were unchanged; only the harness changed. If your normal completion setup reports insecure directories, resolve your own trusted completion configuration rather than assuming the plugin bypasses those checks. The tested completion scope is the clean native environment, not all existing profiles/managers.

No provider/model/paid request, other OS, GUI or account-level billing test is claimed. This is a usable Git-distributed plugin, not curated-list inclusion or an endorsement. MIT provenance is retained in source and LICENSE.

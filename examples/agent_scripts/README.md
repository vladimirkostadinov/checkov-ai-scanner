# Agent script examples

These scripts demonstrate the `ai_script_file` entity: every file is picked up
purely by extension, **no instruction file references any of them**. Point
checkov at this directory and the scanner finds them all:

```bash
checkov -d examples/agent_scripts --framework ai_skills_scan
```

Expected results when scanning the whole directory:

| Script | Language | Expected failed checks |
| --- | --- | --- |
| `vulnerable.sh` | Bash | `CKV_AI_004` (curl piped to bash), `CKV_AI_009` (rm -rf /), `CKV_AI_075` (history suppression) |
| `vulnerable.py` | Python | `CKV_AI_023` (pickle.loads), `CKV_AI_144` (os.system) |
| `vulnerable.ps1` | PowerShell | `CKV_AI_008` (EncodedCommand), `CKV_AI_074` (wevtutil cl) |
| `vulnerable.js` | JavaScript | `CKV_AI_145`, `CKV_AI_148` (eval), `CKV_AI_149` (new Function), `CKV_AI_150` (atob), `CKV_AI_151` (rejectUnauthorized: false), `CKV_AI_152` (NODE_TLS=0), `CKV_AI_153` (plain HTTP fetch), `CKV_AI_172` (spawnSync shell: true) |
| `vulnerable.ts` | TypeScript | same 8 checks as `vulnerable.js` |
| `vulnerable.rb` | Ruby | `CKV_AI_004`, `CKV_AI_009`, `CKV_AI_169` (system()) |
| `vulnerable.php` | PHP | `CKV_AI_004`, `CKV_AI_009`, `CKV_AI_168` (shell_exec/passthru), `CKV_AI_169` |
| `vulnerable.bat` | Windows batch | `CKV_AI_008` (EncodedCommand), `CKV_AI_157` (certutil -urlcache), `CKV_AI_159` (mshta) |
| `secure_node.js` | Node.js | none - 0 failed checks |

The scripts contain deliberately dangerous lines; never run them.
`secure_node.js` shows the safe equivalents: `execFile` instead of shell
exec, HTTPS instead of HTTP, no dynamic evaluation.

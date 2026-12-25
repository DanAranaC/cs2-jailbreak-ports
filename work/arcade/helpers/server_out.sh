#!/bin/bash
# Readable part of the last server test
grep -avE 'GetNumberOfConsole|PreloadLibrary|^(GAME|CONTENT|ADDONS|DEFAULT|EXEC|MOD|SHADER|PLATFORM|OFFICIAL)' /c/Joao/arcade_import/server_out.txt | sed '1,/Source2Init OK/d; s/C:.Program Files (x86).Steam.steamapps.common.Counter-Strike Global Offensive/CS2/g' | cut -c1-230 | awk '{k=$0; gsub(/[0-9]+/,"#",k); if(++s[k]<=2) print}'

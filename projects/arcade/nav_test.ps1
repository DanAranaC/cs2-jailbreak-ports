# Builds only world, physics and nav into an own folder; stops itself above a memory limit
param($Out='nav1',$MaxGB=5,$MaxMin=9)
$B="C:\Joao\arcade_import\$Out"; $env:TEMP="$B\tmp"; $env:TMP="$B\tmp"
$rc='C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\bin\win64\resourcecompiler.exe'
$a='-game C:\Joao\arcade_import\visgame\game\csgo -threads 9 -fshallow -maxtextureres 256 -quiet -unbufferedio -i C:\Joao\arcade_import\visgame\content\csgo_addons\jail_arcade\maps\jb_arcade_b6.vmap -noassert -world -skipauxfiles -phys -nav -retail -nop4 -outroot '+"$B\game"
$p=Start-Process $rc $a -NoNewWindow -PassThru -RedirectStandardOutput "$B\log.txt" -RedirectStandardError "$B\err.txt"; $null=$p.Handle; $peak=0; $t=Get-Date
while(-not $p.HasExited){ Start-Sleep 2; $p.Refresh(); $g=$p.WorkingSet64/1GB; if($g -gt $peak){$peak=$g}; if($g -gt $MaxGB -or ((Get-Date)-$t).TotalMinutes -gt $MaxMin){ "STOPPED at $([math]::Round($g,1)) GB"; $p.Kill(); break } }
"exit $($p.ExitCode), peak $([math]::Round($peak,1)) GB, $([math]::Round(((Get-Date)-$t).TotalMinutes,1)) min"

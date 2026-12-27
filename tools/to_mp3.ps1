# wav to mp3 with the encoder of Windows, nothing to install.   powershell -NoProfile -ExecutionPolicy Bypass -File tools/to_mp3.ps1 IN.wav OUT.mp3 [kbit]
# CS2's own compiler wants lame_enc.dll for mp3, and that file is not part of CS2.
param([string]$In, [string]$Out, [int]$Kbit = 192)
$ErrorActionPreference = "Stop"; Add-Type -AssemblyName System.Runtime.WindowsRuntime
foreach ($t in "Windows.Storage.StorageFile,Windows.Storage", "Windows.Storage.StorageFolder,Windows.Storage", "Windows.Media.Transcoding.MediaTranscoder,Windows.Media", "Windows.Media.MediaProperties.MediaEncodingProfile,Windows.Media") { [void][Type]::GetType("$t,ContentType=WindowsRuntime") }
$M = [System.WindowsRuntimeSystemExtensions].GetMethods()
$one = $M | Where-Object { $_.Name -eq "AsTask" -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } | Select-Object -First 1
$act = $M | Where-Object { $_.Name -eq "AsTask" -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncActionWithProgress`1' } | Select-Object -First 1
function Wait-Op($op, $type) { $t = $one.MakeGenericMethod($type).Invoke($null, @($op)); $t.Wait(); $t.Result }
$In = (Resolve-Path $In).Path; $Out = [IO.Path]::GetFullPath([IO.Path]::Combine((Get-Location).Path, $Out))
$src = Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync($In)) ([Windows.Storage.StorageFile])
$dir = Wait-Op ([Windows.Storage.StorageFolder]::GetFolderFromPathAsync((Split-Path $Out))) ([Windows.Storage.StorageFolder])
$dst = Wait-Op ($dir.CreateFileAsync((Split-Path $Out -Leaf), [Windows.Storage.CreationCollisionOption]::ReplaceExisting)) ([Windows.Storage.StorageFile])
$p = [Windows.Media.MediaProperties.MediaEncodingProfile]::CreateMp3([Windows.Media.MediaProperties.AudioEncodingQuality]::High); $p.Audio.Bitrate = $Kbit * 1000
$r = Wait-Op ((New-Object Windows.Media.Transcoding.MediaTranscoder).PrepareFileTranscodeAsync($src, $dst, $p)) ([Windows.Media.Transcoding.PrepareTranscodeResult])
if (-not $r.CanTranscode) { throw "can not convert: $($r.FailureReason)" }
$act.MakeGenericMethod([double]).Invoke($null, @($r.TranscodeAsync())).Wait(); "{0:n1} MB" -f ((Get-Item $Out).Length / 1e6)

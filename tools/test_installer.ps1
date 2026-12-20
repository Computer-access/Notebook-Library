# Installs and uninstalls the built installer both ways (only for me, everyone) and checks
# the folder, the Start menu, the desktop shortcut, starting with Windows, Settings > Apps,
# and that a copy installed the other way is removed. The GitHub build runs this on a fresh
# Windows machine (as an administrator). Do not run it on your own computer: it installs
# and removes Notebook Library there.
#
#   pwsh -File tools\test_installer.ps1
$ErrorActionPreference = 'Stop'

$setup = Get-ChildItem 'installer\output\NotebookLibrary-Setup-*.exe' | Select-Object -First 1
if (-not $setup) { throw 'No installer in installer\output' }
Write-Host "Testing $($setup.Name)"

$key      = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\NotebookLibrary'
$runKey   = 'Software\Microsoft\Windows\CurrentVersion\Run'
$userDir  = Join-Path $env:LOCALAPPDATA 'Programs\Notebook Library'
$allDir   = Join-Path $env:ProgramFiles 'Notebook Library'
$userMenu = Join-Path ([Environment]::GetFolderPath('Programs')) 'Notebook Library'
$allMenu  = Join-Path ([Environment]::GetFolderPath('CommonPrograms')) 'Notebook Library'
$userLnk  = Join-Path ([Environment]::GetFolderPath('Desktop')) 'Notebook Library.lnk'
$allLnk   = Join-Path ([Environment]::GetFolderPath('CommonDesktopDirectory')) 'Notebook Library.lnk'
$notes    = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NotebookLibrary\Installer test'

function Check($ok, $what) {
    if (-not $ok) { throw "FAILED: $what" }
    Write-Host "ok: $what"
}
function Location($hive) {
    (Get-ItemProperty -Path "${hive}:\$key" -ErrorAction SilentlyContinue).InstallLocation
}
function RunValue($hive) {
    (Get-ItemProperty -Path "${hive}:\$runKey" -ErrorAction SilentlyContinue).NotebookLibrary
}
function Install([string[]]$options) {
    $p = Start-Process -FilePath $setup.FullName -ArgumentList (@('/S') + $options) -Wait -PassThru
    Check ($p.ExitCode -eq 0) "setup $($options -join ' ') finished (exit code $($p.ExitCode))"
}
function Uninstall($dir) {
    # the uninstaller copies itself to TEMP and returns at once: wait until it is done
    Start-Process -FilePath (Join-Path $dir 'uninstall.exe') -ArgumentList '/S' -Wait
    for ($i = 0; $i -lt 60 -and (Test-Path (Join-Path $dir 'uninstall.exe')); $i++) { Start-Sleep -Milliseconds 500 }
    Start-Sleep -Seconds 1
}
function CheckInstalled($dir, $menu, $hive) {
    Check (Test-Path (Join-Path $dir 'NotebookLibrary.exe')) "program in $dir"
    Check (Test-Path (Join-Path $dir 'uninstall.exe')) "uninstaller in $dir"
    foreach ($code in 'en', 'hi', 'kn') {
        Check (Test-Path (Join-Path $dir "manuals\manual-$code.html")) "manual-$code.html"
    }
    $links = @(Get-ChildItem -Path $menu -Filter '*.lnk' -ErrorAction SilentlyContinue)
    Check ($links.Count -eq 5) "5 Start menu entries in $menu (found $($links.Count))"
    Check ((Location $hive) -eq $dir) "Settings > Apps entry in $hive points to $dir"
}

New-Item -ItemType Directory -Force -Path $notes | Out-Null
Set-Content -Path (Join-Path $notes 'note.txt') -Value 'keep me' -Encoding utf8

# 1. only for me
Install @('/CURRENTUSER')
CheckInstalled $userDir $userMenu 'HKCU'
Check (Test-Path $userLnk) 'desktop shortcut'
Check (-not (RunValue 'HKCU')) 'does not start with Windows unless asked'

# 2. again for everyone: the copy for me is removed
Install @('/ALLUSERS', '/NODESKTOP', '/AUTOSTART')
CheckInstalled $allDir $allMenu 'HKLM'
Check (-not (Test-Path (Join-Path $userDir 'NotebookLibrary.exe'))) 'the copy only for me was removed'
Check (-not (Location 'HKCU')) 'its Settings > Apps entry was removed'
Check (-not (Test-Path $userMenu)) 'its Start menu folder was removed'
Check (-not (Test-Path $userLnk)) 'its desktop shortcut was removed'
Check (-not (Test-Path $allLnk)) 'no desktop shortcut when /NODESKTOP'
Check ((RunValue 'HKLM') -like '*NotebookLibrary.exe*--minimized') 'starts with Windows for everyone'

# 3. an update in place keeps the way it was installed
Install @('/NODESKTOP', '/AUTOSTART')
CheckInstalled $allDir $allMenu 'HKLM'

# 4. uninstall for everyone
Uninstall $allDir
Check (-not (Test-Path (Join-Path $allDir 'NotebookLibrary.exe'))) 'program removed'
Check (-not (Test-Path $allDir)) 'program folder removed'
Check (-not (Location 'HKLM')) 'Settings > Apps entry removed'
Check (-not (Test-Path $allMenu)) 'Start menu folder removed'
Check (-not (RunValue 'HKLM')) 'no longer starts with Windows'

# 5. only for me again, then uninstall
Install @('/CURRENTUSER')
CheckInstalled $userDir $userMenu 'HKCU'
Uninstall $userDir
Check (-not (Test-Path $userDir)) 'program folder removed'
Check (-not (Location 'HKCU')) 'Settings > Apps entry removed'
Check (-not (Test-Path $userMenu)) 'Start menu folder removed'
Check (-not (Test-Path $userLnk)) 'desktop shortcut removed'

Check ((Get-Content (Join-Path $notes 'note.txt')) -eq 'keep me') 'notes were not touched'
Remove-Item -Recurse -Force $notes
Write-Host 'Installer test passed.'

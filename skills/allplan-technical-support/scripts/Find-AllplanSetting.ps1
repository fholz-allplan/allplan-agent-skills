<#
.SYNOPSIS
  Find which Allplan config/resource file holds a setting, list or string.

.DESCRIPTION
  Searches file CONTENTS (regex, case-insensitive) and optionally file NAMES under the Allplan
  Etc, Std and Usr folders. Skips binaries and drawing files, handles UTF-16 files via BOM detection,
  and prints the path, line number and a trimmed line preview. Read-only.

.PARAMETER Pattern
  Regex for file contents, e.g. '1:10\b' or '<Value>1:10</Value>'.
.PARAMETER NamePattern
  Optional regex for file names (e.g. 'scal|mass|mstw'). When given alone, only names are matched.
.PARAMETER Roots
  Folders to search. Default: the Allplan 2027 Etc, Std and Usr folders below.
.PARAMETER MaxSizeMB
  Skip files larger than this (default 5).
.PARAMETER MaxResults
  Stop after this many matching files (default 50).

.EXAMPLE
  .\Find-AllplanSetting.ps1 -Pattern '1:10\b'
  .\Find-AllplanSetting.ps1 -NamePattern 'scal|mass|mstw'
  .\Find-AllplanSetting.ps1 -Pattern 'PRJ_DEFAULT_SCALING' -Roots 'C:\Data\Allplan\Allplan 2027\Prj'

.NOTES
  Windows PowerShell 5.1+ or PowerShell 7. A full Etc+Std+Usr scan can take several minutes.
#>
[CmdletBinding()]
param(
    [string]$Pattern,
    [string]$NamePattern,
    [string[]]$Roots = @(
        'C:\ProgramData\Nemetschek\Allplan\2027\Etc',
        'C:\Data\Allplan\Allplan 2027\Std',
        "$env:USERPROFILE\Documents\Nemetschek\Allplan\2027\Usr"),
    [double]$MaxSizeMB = 5,
    [int]$MaxResults = 50
)
if (-not $Pattern -and -not $NamePattern) { throw 'Give -Pattern and/or -NamePattern.' }

$skipExt = '.dll','.pyd','.pyc','.exe','.png','.ico','.bmp','.jpg','.jpeg','.gif','.tif','.pdf','.svg',
           '.sym','.nem','.ndw','.npl','.bak','.db3','.surf','.zip','.7z','.ttf','.otf','.dwg','.dxf','.ifc','.glb'
$found = 0
foreach ($root in $Roots) {
    if (-not (Test-Path -LiteralPath $root)) { Write-Warning "Missing root: $root"; continue }
    foreach ($f in Get-ChildItem -LiteralPath $root -Recurse -File -ErrorAction SilentlyContinue) {
        if ($found -ge $MaxResults) { Write-Warning "Stopped at -MaxResults $MaxResults"; return }
        if ($NamePattern -and $f.Name -notmatch $NamePattern) { continue }
        if (-not $Pattern) { $found++; "{0}  ({1:N0} bytes)" -f $f.FullName, $f.Length; continue }
        if ($skipExt -contains $f.Extension.ToLower() -or $f.Length -gt $MaxSizeMB * 1MB) { continue }
        $m = Select-String -LiteralPath $f.FullName -Pattern $Pattern -List -ErrorAction SilentlyContinue
        if ($m) {
            $found++
            $line = $m.Line.Trim(); if ($line.Length -gt 120) { $line = $line.Substring(0, 120) + '...' }
            "{0}:{1}: {2}" -f $m.Path, $m.LineNumber, $line
        }
    }
}
if ($found -eq 0) { Write-Host 'No matches. Try a looser pattern, -MaxSizeMB, or other -Roots.' }

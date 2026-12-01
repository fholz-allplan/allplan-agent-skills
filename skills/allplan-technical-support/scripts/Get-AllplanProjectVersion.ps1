<#
.SYNOPSIS
  Report which Allplan version an Allplan project (.prj folder or backup ZIP) was last saved in.

.DESCRIPTION
  Reads the project's Project*.Dat.xml (<Version>, <Created>, <Host>, <Name>) and obj_kat.ver.
  Also reports the oldest and newest file dates, which hint at the project's history.
  Never extracts the ZIP to disk and never modifies the project.

.PARAMETER Path
  A project folder (e.g. ...\Prj\Name.prj) or a project backup ZIP.

.EXAMPLE
  .\Get-AllplanProjectVersion.ps1 -Path "C:\Users\me\Downloads\Beam Test_20261201_0742.zip"
  .\Get-AllplanProjectVersion.ps1 -Path "C:\Data\Allplan\Allplan 2027\Prj\Beam Test.prj"

.NOTES
  Requires Windows PowerShell 5.1+ or PowerShell 7. No external modules.
  Version -> release mapping: 36 = Allplan 2027 (verified), 35 = Allplan 2026 (inferred).
  Other values use release = 1991 + version (unverified).
#>
[CmdletBinding()]
param([Parameter(Mandatory)][string]$Path)

$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $Path)) { throw "Path not found: $Path" }

function Read-Text([byte[]]$bytes) {
    $sr = New-Object IO.StreamReader((New-Object IO.MemoryStream(,$bytes)), $true)  # BOM detection (UTF-16 XML)
    try { $sr.ReadToEnd() } finally { $sr.Dispose() }
}

$files = @{}   # leaf name -> bytes (top-level only)
$dates = @()
$item = Get-Item -LiteralPath $Path
if ($item.PSIsContainer) {
    foreach ($f in Get-ChildItem -LiteralPath $Path -File) {
        $dates += $f.LastWriteTime
        if ($f.Name -match '^(Project\d*\.Dat\.xml|obj_kat\.ver)$') { $files[$f.Name] = [IO.File]::ReadAllBytes($f.FullName) }
    }
} elseif ($item.Extension -ieq '.zip') {
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $zip = [IO.Compression.ZipFile]::OpenRead($item.FullName)
    try {
        foreach ($e in $zip.Entries) {
            if (-not $e.Name) { continue }
            $dates += $e.LastWriteTime.LocalDateTime
            if ($e.Name -match '^(Project\d*\.Dat\.xml|obj_kat\.ver)$' -and -not $files.ContainsKey($e.Name)) {
                $ms = New-Object IO.MemoryStream; $s = $e.Open(); $s.CopyTo($ms); $s.Dispose()
                $files[$e.Name] = $ms.ToArray()
            }
        }
    } finally { $zip.Dispose() }
} else { throw "Expected a .prj folder or a .zip file: $Path" }

$xmlName = $files.Keys | Where-Object { $_ -like 'Project*.Dat.xml' } | Sort-Object | Select-Object -First 1
if (-not $xmlName -and -not $files.ContainsKey('obj_kat.ver')) {
    throw "No Project*.Dat.xml or obj_kat.ver found - is this an Allplan project?"
}

$result = [ordered]@{ Source = $item.FullName }
if ($xmlName) {
    [xml]$x = Read-Text $files[$xmlName]
    $p = $x.AllplanProjectData.Project
    $result.ProjectName = $p.Name
    $result.DatXmlVersion = $p.Version
    if ($p.Created) { $result.CreatedStamp = [DateTimeOffset]::FromUnixTimeSeconds([long]$p.Created).LocalDateTime }
    $result.Host = $p.Host
}
if ($files.ContainsKey('obj_kat.ver')) {
    $result.ObjKatVer = ((Read-Text $files['obj_kat.ver']) -replace '[^\x20-\x7E]', '').Trim()
}
$v = if ($result.DatXmlVersion) { [int]$result.DatXmlVersion } else { [int][double]$result.ObjKatVer }
$result.AllplanRelease = switch ($v) {
    36 { 'Allplan 2027 (verified)' }
    35 { 'Allplan 2026 (inferred)' }
    default { "Allplan $(1991 + $v) (unverified mapping)" }
}
if ($dates) {
    $result.OldestFile = ($dates | Measure-Object -Minimum).Minimum
    $result.NewestFile = ($dates | Measure-Object -Maximum).Maximum
}
[pscustomobject]$result

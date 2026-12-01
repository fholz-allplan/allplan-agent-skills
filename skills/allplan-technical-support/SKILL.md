---
name: allplan-technical-support
description: Investigate and change Allplan's on-disk configuration and project data. It locates which Etc/Std/Usr/Prj file holds a setting or list (e.g. default layout scales), explains the file formats (stw settings, UTF-16 XML attribute catalogs, project.cfg), and reports which Allplan version a project or project backup ZIP was saved in. Use for "where is this Allplan setting stored", "change the default scale list", "what version was this project created in", project.cfg/mstw questions and other Allplan admin/CAD-manager troubleshooting. Not for modelling via MCP, PythonPart authoring, legends or reports. Maintained by Frank Holz at Allplan.
compatibility: Windows with Allplan installed (verified on Allplan 2027). Scripts use Windows PowerShell 5.1+ or PowerShell 7 and need no modules.
metadata:
  author: "Frank Holz (Allplan)"
  origin: "Distilled from an Allplan 2027 support session (scale list lookup, project version check)"
  version: "1.0"
---

# Allplan technical support (files, settings, project versions)

This skill helps the agent answer Allplan admin and CAD-manager questions by reading the real files on
disk instead of guessing. The agent searches, reads and reports. The user decides on edits and makes
them with Allplan closed.

## When to use
- "Where does Allplan store X?" Use it for default scales, attribute dropdowns, layer catalogs and settings.
- "Change the default/list values for X". Locate the file and explain the safe edit.
- "Which Allplan version was this project (folder or ZIP) created or saved in?"
- Questions about `project.cfg`, `*stw.std/usr/pjs` or `Project1.Dat.xml`.
- Don't use it for: modelling, or starting PythonParts in a running Allplan (use the Allplan MCP tools);
  writing PythonParts (`allplan-interactive-pythonparts`); legends (`allplan-legends`); and RDLC
  reports (`allplan-reports`).

## Prerequisites
- Allplan installed. The default 2027 paths are below, so confirm them on other machines or versions:
  - Etc: `C:\ProgramData\Nemetschek\Allplan\2027\Etc`
  - Std: office-specific, e.g. `C:\Data\Allplan\Allplan 2027\Std`
  - Usr: `%USERPROFILE%\Documents\Nemetschek\Allplan\2027\Usr`
- Read access outside the cwd. **Ask once to read the whole Etc, Std and Usr folders**, rather than
  many small reads, so the user gets fewer approval prompts.

## Inputs to confirm with the user
1. Allplan version and the Std path. Default: 2027, with Std from `project.cfg` or the user.
2. Which setting or value they mean. Take an example value they can see in the UI, e.g. `1:10`.
3. For version checks, the original ZIP/backup, **not** a copy already opened in a newer Allplan.

## Workflow
### 1. Locate a setting or list
Start with what's already known in [references/file-locations.md](references/file-locations.md).
If the setting isn't there, search contents and then file names:
```powershell
.\scripts\Find-AllplanSetting.ps1 -Pattern '1:10\b'                       # contents, all 3 roots
.\scripts\Find-AllplanSetting.ps1 -NamePattern 'scal|mass|mstw'            # file names (Massstab = scale)
.\scripts\Find-AllplanSetting.ps1 -Pattern '<Value>1:10</Value>' -Roots 'C:\ProgramData\Nemetschek\Allplan\2027\Etc\Xml'
```
- Run the full scans as long-running shell commands with `initial_wait` ≥ 300 s. The built-in grep
  times out on Etc.
- Expect XML rather than plain text. Search the bare literal, then read the surrounding block to
  identify the owner, e.g. `<Ifnr>376</Ifnr><Text>Scale</Text>`.
- Remember German names: Massstab/MSt = scale, Stift = pen, Strich = line, Werkstoff = material, stw = settings.

### 2. Explain or make an edit safely
- Back up the file first, and make sure Allplan is closed.
- Keep the original encoding. Many files are UTF-16 with a BOM.
- Etc is overwritten by updates. Tell the user the change has to be redone after each update, and
  prefer a Std/Usr equivalent if one exists.
- Attribute dropdowns are per language (`..._en.xml`, `..._deu.xml`). Edit the one the UI uses.
- Don't renumber existing `<Key>`s. Append new items instead (renumbering may remap saved values, **unverified**).

### 3. Report a project's Allplan version
```powershell
.\scripts\Get-AllplanProjectVersion.ps1 -Path "<project>.zip"     # or a <Name>.prj folder
```
- `DatXmlVersion`/`ObjKatVer` gives the release the project was **last saved** in (36 = 2027, 35 = 2026).
- `CreatedStamp` + `Host` show when and where the project was created or imported on that workgroup.
- `OldestFile` hints at when the project (or its template) really started.
- A local `.prj` that has been opened in a newer Allplan is already converted, so check the ZIP.

## Constraints (do not change)
- Work read-only unless the user asks for an edit, and back up before editing.
- Never extract or modify a user's project ZIP. Read entries in memory.
- Mark anything not seen on disk as **unverified** (e.g. the version mapping beyond 35/36).
- Use Windows backslash paths. Stop only processes you started.

## Validation checklist
- [ ] The answer names a concrete file path that was opened and shows the matching snippet.
- [ ] Version answers quote both `Project*.Dat.xml <Version>` and `obj_kat.ver`, and compare them to a known local project.
- [ ] Edit advice includes backup, encoding, Allplan-closed and update-overwrite notes.

## Common failure modes
See [references/troubleshooting.md](references/troubleshooting.md). It covers grep timeouts on Etc,
UTF-16 files, plain-text expectations, Etc being overwritten, and converted local copies.

## Deliverables
- A short answer naming the file(s), the relevant snippet and safe-edit notes, or the version table.

## Resources
- [references/file-locations.md](references/file-locations.md): folder roles, scale files, stw/project file formats, version map.
- [references/troubleshooting.md](references/troubleshooting.md): symptoms, causes and fixes.
- `scripts/Find-AllplanSetting.ps1`: content/name search across Etc, Std and Usr (skips binaries, handles UTF-16).
- `scripts/Get-AllplanProjectVersion.ps1`: version, created date, host and file-date range from a `.prj` folder or ZIP.

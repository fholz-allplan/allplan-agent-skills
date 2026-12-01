# Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `grep`/ripgrep over `C:\ProgramData\...\Etc` times out after 20 s | Etc is large (libraries, PythonParts, examples) | Use `scripts/Find-AllplanSetting.ps1` in a long-running shell (`initial_wait` 300), or narrow `-Roots` to e.g. `Etc\Xml` |
| A search for `^1:10$` finds nothing | The value is stored in XML (`<Value>1:10</Value>`) or as a plain number (`<ScaleValue>10`) | Search the bare literal (`1:10\b`) or a filename pattern (`scal|mass|mstw`), then inspect the context |
| Text in `Project1.Dat.xml` / `AllplanScales.xml` looks garbled, or a regex misses it | The files are UTF-16 | Use `Select-String`/`StreamReader` with BOM detection, and keep UTF-16 when saving edits |
| Edits to Etc files disappear | Allplan updates or repair installs overwrite Etc | Prefer Std/Usr overrides, and keep a backup plus a note so edits can be redone after updates |
| The version of a downloaded project is wrong after you open it locally | Opening it in a newer Allplan converts it, so the local `.prj` shows the new version | Read the version from the **original ZIP/backup** without extracting it (`Get-AllplanProjectVersion.ps1 -Path <zip>`) |
| The `Created` date looks recent for an old project | `<Created>` is when the project was created or imported on that host/workgroup | Use the oldest file dates in the ZIP as the history hint |
| Many approval prompts for reads outside cwd | Each folder is approved separately | Ask once for the whole Etc, Std and Usr folders |

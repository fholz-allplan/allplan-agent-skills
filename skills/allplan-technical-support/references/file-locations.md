# Allplan file locations and formats

Verified on an Allplan 2027 install (Windows) unless marked **unverified**. The paths are per-machine,
so confirm them with the user or with `Get-ItemProperty` / the Allplan "Service" app if they differ.

## Main folders
| Folder | Typical 2027 path | Holds | Overwritten by updates? |
|---|---|---|---|
| **Etc** | `C:\ProgramData\Nemetschek\Allplan\2027\Etc` | Program resources: XML attribute catalog, `layerbas.dat`, libraries, PythonParts framework | **Yes**, so treat it as read-only. |
| **Std** | Office standard, e.g. `C:\Data\Allplan\Allplan 2027\Std` (often on a server) | Office-wide settings, `XML\AllplanScales.xml`, `mstw.std`, legends | No |
| **Usr** | `%USERPROFILE%\Documents\Nemetschek\Allplan\2027\Usr\Local` | Per-user settings: `mstw.usr`, palettes, private library | No |
| **Prj** | `<Std parent>\Prj\<Name>.prj` | Project data: `Project1.Dat.xml`, `project.cfg`, `*.pjs`, `tb*.ndw` drawings, `pb*.npl` layouts | No |

`C:\Program Files\Allplan\Allplan 2027` holds only binaries. It contains no Etc folder.

## Scale lists (verified)
There is **no plain-text "1:1 / 1:10" scale file**. Scales are stored in two XML files:
1. **The layout / plan "Scale" attribute (Ifnr 376).** Its dropdown values live in
   `Etc\Xml\AttributeDefinitionCollectionAllplan_en.xml` (one file per UI language, `_en`, `_deu`, …):
   ```xml
   <AttributeDefinition><Ifnr>376</Ifnr><Text>Scale</Text> ...
     <ComboBox><Item><Key>3</Key><Value>1:10</Value></Item> ...
   ```
   Changing existing `Key` numbers can remap scales already saved in layouts **(unverified, but likely)**.
2. **The drawing-file reference scale list** is `Std\XML\AllplanScales.xml`, which is UTF-16:
   ```xml
   <Scale><ScaleValue>10</ScaleValue><IsDeletable>false</IsDeletable></Scale>
   ```

## Settings files (`*stw.*`)
- Naming: `<x>stw.std` (office), `<x>stw.usr` (user, in `Usr\Local`), `<x>stw.pjs` (project).
  Examples are `mstw` (general/scale-related), `astw`, `estw`, `ostw`, `qstw`, `rstw` and `dstw`.
- Format: these are plain text with sections `.INTEGER`, `.NEM_REAL_t` and `.TEXT`, ending with `.ENDE`.
  Each line looks like `#<id>  <value>`. The ids aren't documented here, so diff before/after changing
  a setting in the UI to learn what an id means.

## Project files
| File | Meaning |
|---|---|
| `Project1.Dat.xml` (UTF-16) | Name, Uuid, **`<Version>` = data version**, `<Created>` (Unix seconds), `<Host>` (server/workgroup) |
| `obj_kat.ver` | Data version as text, e.g. `36.0` |
| `project.cfg` | Which resources come from STD vs PRJ (`STIFT`, `LAYER`, `ATTR`, …), `PRJ_DEFAULT_SCALING_FACTOR`, `ENG_NORM_ID` |
| `layerdef.dat`, `grp2lay.dat` | Project layer definitions, used when `LAYER=PRJ` |
| `tb######.ndw` / `pb######.npl` | Drawing files and layouts, both binary |
| `RuleEngine.log` | Session start/end timestamps, a rough opening history |

### Data version → release
| Version | Release | Status |
|---|---|---|
| 36 | Allplan 2027 | verified (all local 2027 projects) |
| 35 | Allplan 2026 | inferred |
| other | `1991 + version` | **unverified** |

## Other text resources seen
- `Etc\layerbas.dat` is the base layer catalog (contains layer names such as `Text 1:10`).
- `Etc\Xml\AttributeDefinitionCollectionAllplan_<lang>.xml` is the full attribute catalog with its dropdown lists.

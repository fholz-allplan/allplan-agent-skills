# Allplan reports

Portable Agent Skill for Allplan 2027 engineering reports. Extract the ZIP and retain the complete `allplan-reports` folder when importing it into an Agent Skills-compatible host.

The package follows the `SKILL.md`, `scripts/`, `references/`, and `assets/` conventions in the [Agent Skills specification](https://agentskills.io/specification). Host-specific installation locations vary; this ZIP does not install or configure an agent automatically.

## Local Allplan inputs

The skill expects these user-provided paths on the user's Windows computer:

```text
XML definitions:
C:\ProgramData\Nemetschek\Allplan\2027\Etc\Xml

Stock report templates:
C:\ProgramData\Nemetschek\Allplan\2027\Etc\Reports
```

The installed XML and stock-report libraries are not copied into the ZIP. The tools read them in place and do not modify them.

## Quick start

From the extracted skill folder in PowerShell:

```powershell
py -3 scripts\allplan_report_tools.py paths
py -3 scripts\allplan_report_tools.py attributes 507
py -3 scripts\allplan_report_tools.py templates --match fixture
py -3 scripts\allplan_report_tools.py inspect "assets\reports\Reinforcement schedule - Release (Imperial).rdlc"
py -3 scripts\allplan_report_tools.py validate "assets\reports\Reinforcement schedule - Release (Imperial).rdlc"
```

Python 3.8+ is needed only for the helper. Allplan Report Viewer remains necessary for runtime testing; a remote agent cannot read your Windows folders unless its environment provides that access.

## Included reports and project state

The ZIP includes 26 RDLC files: the recovered final reinforcement schedule, seven user-confirmed series-5 tests, 15 legacy diagnostics, and the three supplied fixture/trench takeoff reports. See `references/report-catalog.md` and `assets/report-manifest.json` for exact contents, checksums, and status.

The Cast In and Ship Loose reports are retained byte-for-byte. The trench takeoff was renamed and its title text made generic for customer confidentiality; its query, grouping, filters, and calculations are unchanged. They cover the current Cast In, Ship Loose, and trench takeoff families; the original banded Cast In and no-job-line trench takeoff variants remain unavailable, and exact historical byte identity is not established for the uploaded files.

`SKILL.md` contains reusable execution instructions. Project-specific state and package review notes are kept outside this skill. Passing static checks does not imply an Allplan runtime test.

## Boundaries

This is a downloadable package, not an installation into a hosted skill library. It performs no automatic installation into Allplan and no writes to `ProgramData`.

No blanket open-source license is asserted for the bundled historical reports. Preserve applicable rights and permissions when sharing customized or vendor-derived templates.

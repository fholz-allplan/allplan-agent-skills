# Allplan Agent Skills

Allplan agent skills maintained by Frank Holz at Allplan.

This repository holds [Agent Skills](https://agentskills.io) for **Allplan 2027**, the BIM and CAD software for architecture, engineering, precast and infrastructure. AI coding agents such as GitHub Copilot CLI, Copilot in VS Code and Claude Code load these skills when a task involves Allplan. Each skill packages tested procedures, file-format notes and scripts for one area:

- PythonParts development (interactive input, palettes, library fixtures)
- Legends and bills of materials (`zleNNN.eng`)
- Report Designer RDL/RDLC reports, such as reinforcement schedules and MTOs
- CAD-manager and technical-support configuration (Etc/Std/Usr/Prj)

## Skills

| Skill | Use it for |
|---|---|
| [allplan-interactive-pythonparts](skills/allplan-interactive-pythonparts/SKILL.md) | Creating and debugging interactive Allplan PythonParts: wall-face selection, line and three-point-arc input, editable geometry, palette changes, linked library fixtures, quantity attributes, input-state bugs and deployment. Includes US Toolbox examples. |
| [allplan-legends](skills/allplan-legends/SKILL.md) | Reading, creating and editing Allplan legends (bills of materials and schedules) in `zleNNN.eng` files: slots, columns, filters, formulas, unit conversion and Row/Line cell regions. |
| [allplan-reports](skills/allplan-reports/SKILL.md) | Creating, inspecting and troubleshooting Allplan Engineering RDL/RDLC reports from model attributes: reinforcement (rebar) schedules, fixture MTOs (cast-in and ship-loose), precast takeoffs, grouping, sorting, totals and imperial ft-in formatting. |
| [allplan-technical-support](skills/allplan-technical-support/SKILL.md) | Finding which Etc/Std/Usr/Prj file holds a setting (for example the default layout scale list), explaining `.stw`, UTF-16 XML attribute catalogs and `project.cfg`, and reporting which Allplan version a project or backup ZIP was saved in. |

## Install

Copy the skill folders you want from `skills/` into a folder that your agent scans:

| Agent | Personal (all projects) | Per repository |
|---|---|---|
| GitHub Copilot CLI / VS Code | `~/.copilot/skills/` | `.github/skills/` |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |

Windows PowerShell example:

```powershell
git clone https://github.com/fholz-allplan/allplan-agent-skills.git
Copy-Item .\allplan-agent-skills\skills\* "$env:USERPROFILE\.copilot\skills\" -Recurse
```

Each skill is a self-contained folder: `SKILL.md` plus optional `references/`, `scripts/` and `assets/`. The agent reads the frontmatter `description` to decide when to load a skill.

## Requirements

- Windows with Allplan 2027. Some file-format knowledge also applies to earlier versions.
- Python 3.8+ for the bundled Python scripts. PowerShell 5.1+ or 7 for the `.ps1` scripts.
- PythonParts skills use the PythonParts framework that ships with Allplan.

Scripts that edit Allplan files write backups and support dry runs. Test changes on a copy of your Std/Usr data before using them on office standards.

## Disclaimer

These skills are maintained by Frank Holz at Allplan as practical, field-tested guidance. They come without warranty or a support commitment. Allplan and PythonParts are trademarks of Allplan GmbH.

## License

[MIT](LICENSE) © Allplan GmbH

Keywords: Allplan, Allplan 2027, Nemetschek, BIM, CAD, PythonParts, Python API, precast, reinforcement, rebar schedule, bill of materials, legends, Report Designer, RDLC, takeoff, MTO, CAD manager, agent skills, GitHub Copilot, Claude Code.

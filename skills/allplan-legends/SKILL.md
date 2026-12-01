---
name: allplan-legends
description: Read, create and modify Allplan legends (bill of materials / schedules) in private Usr\Local and office Std zleNNN.eng files - inspect slots, add/remove/reorder columns, change filters and formulas, convert units, and fix Row/Line cell regions. Use when the user asks to create, inspect or change an Allplan legend, legend column, or zle*.eng file. Maintained by Frank Holz at Allplan.
metadata:
  author: "Frank Holz (Allplan)"
---

# Editing Allplan legends (`zleNNN.eng`)

The connected MCP tools expose no general legend-file editor. This skill uses backed-up binary edits;
do not infer that every possible Allplan API lacks legend support. Full format and editing recipes:
[references/legend-format.md](references/legend-format.md).

## Location
- Office: `C:\Data\Allplan\Allplan 2027\Std\zle001.eng ...`.
- Private: `%USERPROFILE%\Documents\Nemetschek\Allplan\2027\Usr\Local\zle001.eng ...`.
- Each file holds numbered slots. "Private file 2 slot 2" means slot 2 inside private
  `zle002.eng`, not office `Std\zle002.eng`. Inspect occupancy before adding or replacing a slot.
- `zle000.eng` - table of contents (legend file titles), not a legend.
- Allplan writes `zleNNN.eng.bak` (previous version) on save.

## Rules
1. Writing to Std requires explicit user approval. A request to create a private legend does not authorize changing its office template. Back up every target file to the session `files` folder first and verify by hash.
2. Ask the user to close the legend dialog (or Allplan) before writing.
3. Dry-run to a temp copy and walk all records to stream offset `used+12`; trailing bytes need not be a zero terminator. Check packed row-cell counts and unique cell numbers before writing.
4. Generate from the backup, not from a previously edited file, so reruns are idempotent.
5. Ask for screenshots of the legend (preview + Modify legend dialog) to confirm results.
6. Re-read the live file before each operation and compare it with the prepared backup immediately before writing.
   Never overwrite a newer Allplan save with a stale candidate.

## Workflow
1. Parse container: header, index, FAT, slot titles (see reference). Print slot list.
2. Dump the target slot stream; walk records and print type, offset, length, decoded doubles and strings.
3. Plan the edit (shift geometry, add records), then rebuild FAT + index if slot size changes blocks.
4. Use [scripts/add_column.py](scripts/add_column.py) as a template: it inserts a column into zle002 slot 3
   (offsets are slot-specific; re-derive for other slots).
   [scripts/add_numeric_columns.py](scripts/add_numeric_columns.py) illustrates numeric text encoding.
   Both scripts read `ALLPLAN_LEGEND_SRC` (target file) and `ALLPLAN_LEGEND_BAK` (backup the edit is
   built from; created from the source if missing) and default to overwriting the live file:
   inspect/adapt them first, set the backup path to the session `files` folder, and always pass a
   temporary output path for a dry run.
5. To add a missing slot, append its block chain, expand the slot index and title table, update
   header counts and FAT, and compare every existing slot byte-for-byte. See the reference's
   private-slot recipe. Do not copy a whole office container over a private container.

## Text formulas and font matching: confirmed fixes
- For a calculated Yes/No field, clone a complete **native standalone text-formula wrapper and
  variable-text record**, not an attribute cell with a different formula string pasted into it.
- The attempted hybrid cell first displayed blank. Clearing its inherited attribute reference
  alone produced garbled characters. Only replacing the full definition with a native standalone
  text-formula cell made Yes/No display correctly; the user confirmed this.
- Preserve the target's row membership, cell number, identity and geometry when replacing a cell.
  Keep the native formula descriptor intact. See the reference for the working donor and encoding.
- A correct native formula cell can bring a different font. For the tested records, copying
  text-record bytes `[0xA8:0xB8]` from a working sibling changed only `+0xB6/+0xB7` and matched
  the font, confirmed by the user. Font-size doubles `[0xC8:0xD8]` already matched.
  Compare actual records first; do not treat these two bytes as a universal font-ID field.
- Keep font-only changes separate from formula repairs. Do not overwrite the working formula
  descriptor or width/string-length fields while matching appearance.

## Filters, units and column changes
- Inspect **current model objects** through MCP before choosing an attribute or filter. Names, UUIDs,
  object counts and available attributes can change between requests.
- `Name` (507) is a per-instance label; `PythonPart display name` (18229) identifies the Cast stone type.
  Use `@18229@="Cast stone"` so assigning Name values 1, 2, ... does not exclude those parts.
- Cast stone nominal depth/length/width are 18272/18271/18277, stored in mm; divide by 25.4 for inches.
- In the inspected Cast stone implementation, `Nominal_volume` (1130) stores `CalcMass` volume after cuts
  in mm3. Cubic feet: `@1130@/28316846.592`, format `F8.2`. Do not assume attribute 1130 always uses mm3:
  its XML definition specifies no unit; verify the producer and current values.
- Removing a column requires removing its header, variable-text wrapper/text pair, and redundant
  dividers, then shifting retained geometry and updating LISTE extents and all cell counts.
  Adding a replacement column also requires updating string lengths and wrapper record lengths.
- Keep unique cell numbers; if renumbering, update `COLUMNn` / `TOTAL(COLUMNn)` references.
  For the tested five-column layout, use Name=1, Depth=2, Length=3, Qty=4, Cubic feet=5.
- Preserve unrelated slots, filters and formulas. Report binary validation separately from UI confirmation.
  The five-column cubic-feet update was structurally validated and written; its UI result has not yet
  been confirmed by the user.

## Row vs Line: confirmed fix
The 16-bit little-endian word at +0x04 of the wrapper immediately before `LISTENZEILE`
packs the row-cell count: `count = word >> 7`, low seven bits are `0x64`.
Write `(word & 0x7f) | (new_count << 7)` when adding row cells.
The low byte `0xe4` is not a separate row flag: it is the low byte of an odd count.

Observed working counts: 2=`0x0164`, 3=`0x01e4`, 4=`0x0264`, 5=`0x02e4`, 6=`0x0364`.
Leaving this count at 5 with six cells caused Width to appear in Line, with cell numbers restricted
to 20-26. Changing the count to 6, Width's wrapper +0x24 from 22 to 6, and the outer LISTE
wrapper +0x24 from 22 to 6 fixed it; the user confirmed Width=6 Row and Depth/Length still Row.
No variable-text bytes, formulas, GUIDs, sample values or object IDs changed in that successful patch.

Keep three fields consistent: packed row-cell count, unique cell numbers at cell-wrapper +0x24,
and outer LISTE wrapper +0x24 (observed highest cell number). Also maintain LISTE's column-count byte.
Earlier claims that wrapper flags or matching a sample value to the cell number would fix the region
were not established. Do not invent IDs or recreate cells merely to repair this count.
The saved column scripts now update these counts, but remain slot-specific templates, not general editors.

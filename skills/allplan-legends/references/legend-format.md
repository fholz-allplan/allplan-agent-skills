# Allplan legend file format (`zleNNN.eng`) - decoded

## Container
- Header: `52 02 00 00 | u16 blocksize (0x1000; zle000 uses 0x400) | u16 2*(nslots+1) | u16 2*nblocks | 20 08`.
- Index at `nblocks*blocksize`: 14 zero bytes, `u16 slot_first_block[nslots]` (0 = empty), `i16 fat[nblocks]`,
  then `(nslots+1)*64` bytes of UTF-16 titles (32 chars; first entry blank).
- File length = index + 14 + 2*ns + 2*nb + 64*(ns+1).
- FAT: positive = next block; `<=0` = last block, value = -(bytes used in last block).
  Used = (blocks-1)*4096 + last; records end exactly at stream offset used+12 (bytes after may be stale, no zero terminator guaranteed).
- Slot stream: 0x6c byte header (slot GUID inside), then records ending at `used+12`; do not rely on a zero terminator.

## Adding a private slot without replacing existing legends
Private files use the same container format under `Usr\Local`, not `Std`. The tested insertion
added private `zle002.eng` slot 2 while preserving its existing slot 1 byte-for-byte.

1. Back up both the private target and any office donor. Confirm the destination slot is empty
   or absent; do not overwrite an occupied slot without approval.
2. Build the new slot from a verified donor's records, with new GUIDs for the cloned slot and
   records. The inspected slot-header GUID is at `[0x34:0x44]`; verify before using that offset.
3. Allocate enough blocks for the full stream, including its 12-byte accounting difference:
   `used = len(stream) - 12`, but allocate `ceil(len(stream) / blocksize)` blocks.
4. Preserve old data blocks and existing FAT entries. Append the new chain, update header
   slot/block counts, and rebuild the index at the new `nblocks * blocksize`.
   Include entries for any intervening empty slots, plus the blank title entry.
5. Set the terminal FAT value from `used`, not from the padded allocation. Each slot title
   occupies 64 bytes of UTF-16LE. Keep existing titles and streams unchanged.
6. Walk all populated streams, validate the index/file length and row-cell counts, and compare
   unaffected slots byte-for-byte before installation. Recheck the live target against its backup.

## Records
Each record: 4-byte flag dword H (`ea 08`, `7a 08`, `02 08`, `ca 08`...), type byte at +4, `58 65` at +6.

| type | size | notes |
|---|---|---|
| 0x64 / 0xe4 | 56 | group / wrapper; byte +0x11 = next record length/8; +0x24 = variable ID for var-text wrappers |
| 0xef | 8*k | named group (LISTE 608, LISTENKOPF / LISTENZEILE / ENDSUMME 144) |
| 0x82 | 88 | line; doubles x1,y1,x2,y2 at +0x38 |
| 0x8c / 0x8d | 168 + 8*byte[+0x11] | fixed text / variable text |

Common: +0x18 = group-member id (a9 0f header, aa 0f row, ab 0f list); +0x24 = group id; +0x28 = GUID (16 B).
Allplan renumbers ids and GUIDs on save.

LISTE record: outline polyline + extents doubles from +0x38 (must cover all columns); byte +0x1a5 (after `ad 07`)
= column count; UTF-16 filter field (80 chars).

## Packed row-cell count (confirmed in Allplan)
Read a **u16**, not just the type byte, at +0x04 of the wrapper immediately preceding
the `LISTENZEILE` definition. Its low seven bits are `0x64`; the remaining bits encode
the number of row cells: `count = word >> 7`.

| Row cells | Word | Bytes |
|---|---|---|
| 2 | 0x0164 | 64 01 |
| 3 | 0x01e4 | e4 01 |
| 4 | 0x0264 | 64 02 |
| 5 | 0x02e4 | e4 02 |
| 6 | 0x0364 | 64 03 |

Preserve the low bits and write `(word & 0x7f) | (count << 7)`. The apparent `0x64/0xe4`
type change is part of this count, not a boolean region flag.
In zle002 slot 3, six cell wrappers with a declared count of five caused Width to appear
as Line, restricted to cell numbers 20-26. The confirmed four-byte correction was:
- row wrapper at stream 0x0d1c: +0x04 `e4 02` -> `64 03`;
- Width wrapper at stream 0x15ac: +0x24 u32 22 -> 6;
- outer LISTE wrapper at stream 0x006c: +0x24 u32 22 -> 6 (observed highest cell number).

The user confirmed Width=6 Row and Depth/Length remained Row. Every variable-text record
remained byte-identical, including formula, sample, GUID and IDs. These offsets are specific
to that saved slot: locate wrappers structurally in other files.
Do not confuse the packed count with the separate LISTE column-count byte.

## Text records
- 14 doubles at +0x38: closed 5-point box + reference point twice; text centered in its cell.
  Box width = W * 5.29167 mm; W ≈ sum of Arial advance widths / 11.85 (trailing spaces ignored).
- Display width W occupies bits 13-23 of the dword at +0xBC in the tested records.
- +0xDA: `64 a0` + 3 bytes `(0x1f | n<<5 | W<<13)` + `00`.
- String at +0xE0: n UTF-16 chars padded to 8*ceil(n/4) bytes; tail `00 00 00` + (0x1fe000 | n<<5) 3 bytes + `00 00`.

## Variable text string
`&T<c>V01,M<fmt><attrLo><attrHi><c><c><c><c><align><len>A<w><c><c><exprLen>EXPR&T<sample>`
- attr = attribute number (507 Name, 508 Material, 1088 = 0x440 Panel type).
- Decode each attribute-number byte by replacing the record's filler character with zero.
  For example, `MI\xd7\x03` with filler `\x03` refers to Piece (215), not attribute 983.
- The char before the format length is the alignment: 1 = left, 2 = right, 3 = centre (not a "kind").
- Format `A<w>` text width w; I/F/M/G numeric. `<c>` = filler chars. Sample padded to width.
- Wrapper +0x24 variable ID is what `TOTAL(COLUMNn)` refers to (not positional).

## Allplan-made plain attribute cell (reference, from user's fix)
- String: `&T<1>V01,MC@<4><1><1><1><1><3><3>A16<1><1><1>&TPanel type______` (320 B record).
- Var record: H `ca 08`, marker `8d 00 58 65 00 00 2b`, +0x11 = 0x13, +0x14 = 0x1f.
- Wrapper: H `ca e0`, +0x0e = 01, +0x11 = 0x28, +0x16 = `98 c0`.
- Row-group word `64 01` -> `e4 01` increases the packed row-cell count from 2 to 3. Bitfield W = 680.

## Numeric (formula) cells, as made by Allplan
`&T<c>V01,MR<c>x6<align><fmtLen>F8.2<c><c><f32 hi><c><c><f32 hi><c>x11<exprLen>EXPR&T<sample>`
- Sample value stored twice as float32 bytes with zero bytes replaced by the filler (4.0 = `<c><c>\x80@`).
- Optional unit: replaces part of the 11 fillers, e.g. `<c>x8 \x05<c> lbs.<c><c>` (5 = unit length).
- Formats: `F8.2` decimal, `I4` integer, `A16` text, `G18.2` = imperial feet-inch output from an mm value.
- Unit conversion examples: `@97@/304.8` (ft), `@18272@/25.4` (in), `@220@*1000` with G format.
- [../scripts/add_numeric_columns.py](../scripts/add_numeric_columns.py) clones the Allplan-made Panel type cell into F8.2 inch columns.

### Imperial formulas: preserve the native format-specific prefix
The working `G18.2` donor was office `zle042.eng`, slot 2, containing `@199@*1000`.
Its prefix after `G18.2` contained 12 cached-value characters (an eight-byte value followed by
a four-byte value), unlike the eight characters in the inspected `F8.2` cells.
Do not construct a G cell by merely replacing `F8.2` with `G18.2` in an F-format string.
Clone the native G prefix, replace the expression and its length, and update the sample,
UTF-16 length/padding, record length and wrapper length. Re-find the donor structurally;
the listed slots are observed examples, not immutable templates.

## Standalone text formulas: confirmed Yes/No repair
The working expression was `_IF_(@55012@>0)"Yes"_ELSE_"No"` with alphanumeric output.
The conditional syntax itself was valid; the initial hybrid cell definition was not.

Failed approaches:
- Pasting a conditional string from a reinforcement cell into a Name attribute-cell record
  displayed blank. The donor string still bound attribute 761.
- Replacing just that bound attribute with zero/filler did not fix the definition: the user
  then saw garbled characters. Do not describe clearing the attribute alone as a proven fix.

Successful approach, confirmed by the user:
1. Clone the **entire wrapper and text record** of a native standalone text formula.
   The observed donor was office `zle001.eng` slot 3, found by its `@507@` formula and this string:
   `&T<1>V01,MC<1><1><1><1><1><1><3><3>A20<1><1><5>@507@&TDefined formula_____`.
2. Preserve the donor's formula metadata. Its wrapper had H `ca 00` and bytes
   `[0x0C:0x10] = 00 00 81 40`; the variable record had H `ca 10` and byte `+0x09 = 00`.
   These describe the tested donor, not a sufficient set of magic bytes to patch into other cells.
3. Replace the expression and expression-length character; keep `A20` and a 20-character
   padded sample. Rebuild text length, padding/tail, display-width bits, variable-record
   `+0x11`, and wrapper `+0x11`.
4. When repairing an existing cell, retain its wrapper/text identity and row membership
   (`[0x18:0x38]` in the tested pair), including wrapper cell number 5. Retain its geometry
   (`[0x38:0xA8]`) and size doubles (`[0xC8:0xD8]`). Do not reuse the broken descriptor.
5. Rebuild the stream and terminal FAT, leaving all other records and slots unchanged.
   Reload in Allplan and confirm the actual text, not just binary validity.

### Matching the repaired cell's font
The native standalone cell displayed Yes/No correctly but its font differed from its siblings.
Copying the text-record style span `[0xA8:0xB8]` from a working numeric sibling fixed this,
confirmed by the user. All three numeric siblings agreed on this span.

Only bytes `+0xB6/+0xB7` actually changed: `40 3a` became `c0 42`.
The size doubles `[0xC8:0xD8]` already matched and remained unchanged. The formula text,
wrapper, identity, geometry and all bytes from `+0xB8` onward remained byte-identical.
This is a tested style-copy recipe, not a complete decoding of font IDs. Do not copy an
entire sibling record: that would undo the standalone-formula repair. Preserve `+0xBC`
width bits and `+0xDC` string-length/width bits.

## Cell wrapper flags (observations, not a proven region selector)
The following byte patterns were observed in Allplan-created cells:
- Attribute ("entry") cell (Allplan-made Panel type): H `ca e0`, bytes +0x0c..0x0f `00 00 01 60`, +0x16..0x17 `98 c0`.
- Formula cell, Allplan-made: H `ca 08`, +0x0c..0x0f `00 00 80 40`, +0x16..0x17 `00 00` (Name/Qty: `ea 08`, `00 00 00 60`).
- Cell number = wrapper +0x24. Copying flags alone did not repair the region: the containing row's
  packed count was stale. The earlier claim that these flags caused the region failure was incorrect.
- Numeric samples happened to match cell numbers in user-created examples; this is not a required
  invariant. Width worked as cell 6 while retaining sample 4.00.

## Filter-only changes
In the inspected 608-byte LISTE definition, the filter is a fixed-width, space-padded UTF-16LE
field. Locate the existing expression and establish its capacity from that record; do not assume
every legend uses this exact layout.

For Cast stone, the live model distinguished:
- Name (507): per-instance mark, e.g. `"1"`;
- PythonPart display name (18229): `"Cast stone"`, independent of that mark.

Changing `@507@="Cast stone"` to `@18229@="Cast stone"` retained membership after numbering.
An MCP attribute filter on `PythonPart display name` matched the expected live objects.
`Smart symbol name` was not an accepted attribute label in this installation.

Encode the replacement expression and space padding into the same field width. A filter-only
edit must not resize the record, alter FAT, touch cell records or change other slots. Save a
verified backup and reject application if the live file has changed since preparation.

## Units and attribute discovery
Attribute definitions are in:
- `C:\ProgramData\Nemetschek\Allplan\2027\Etc\Xml\AttributeDefinitionCollectionAllplan_en.xml`
- `C:\ProgramData\Nemetschek\Allplan\2027\Etc\Xml\AttributeDefinitionCollectionAllplan2_en.xml`
- Project-imported attributes may instead be in
  `Prj\<project>.prj\Xml\AttributeDefinitionCollection_Import.xml`.
  Search the known project's XML first, not all project binaries recursively.

| Attribute | Meaning | Observed storage | Display formula |
|---|---|---|---|
| 18272 | Nominal depth | mm | `@18272@/25.4` |
| 18271 | Nominal length | mm | `@18271@/25.4` |
| 18277 | Nominal width | mm | `@18277@/25.4` |
| 1130 | Nominal_volume | mm3 in this Cast stone script | `@1130@/28316846.592` |
| 223 | Volume | m3 according to XML | `@223@*35.3146667214886` |

Use `F8.2` for decimal results with two places. `304.8**3 = 28316846.592` mm3 per ft3.
The live Cast stone objects initially reported attribute 223 as zero; do not silently use it,
or substitute a nominal bounding-box product, when net volume is requested.
The updated `USToolbox\CastStone\CastStone.py` obtains `volume` from `CalcMass(res.body)`
after cuts and assigns it to 1130 with `add_attribute_by_unit`. XML declares 1130 as a real
number without a unit. The live values matched mm3, so that producer requires division by
28316846.592, not multiplication by the m3 conversion factor. Recheck other producers.

## Removing/reordering columns and adding a calculated column
The tested edit changed
`Name | Panel type | Depth | Length | Width | Qty`
to `Name | Depth | Length | Qty | Cubic feet`.

1. Parse the live slot, identify header texts, vertical boundaries, LISTENZEILE and wrapper/text pairs.
2. Remove unwanted header texts and complete cell pairs. Remove redundant header/row dividers;
   shift retained cells as whole text boxes (all seven X coordinates), not just insertion points.
3. Keep Qty's original width; add the new volume column immediately after it.
   Update horizontal line endpoints, outer border and LISTE outline/extents.
   In this layout, rightmost LISTE X values are at record +0x48, +0x58, +0x118 and +0x138;
   verify their old values rather than overwriting arbitrary doubles.
4. Reuse an existing numeric cell as a template, replace its expression and update the
   expression-length character, UTF-16 string length, padding/tail, text width bits, text
   record length byte and wrapper +0x11 (`len(variable_record)/8`).
   GUIDs can remain unchanged when repurposing existing records; avoid duplicates when adding new ones.
5. Set row-cell count, LISTE column count and outer-wrapper highest cell number consistently.
   The five-column layout uses unique IDs 1-5 and packed row word `0x02e4`.
   Check for dependent `COLUMNn` references before renumbering.
6. Rebuild the slot stream, recalculate `used = end_of_records - 12`, and adjust the terminal FAT
   entry. If the slot still fits its existing block chain, retain that chain and zero-pad unused space.
   Otherwise rebuild allocation/index without changing unrelated slot streams.
7. Walk the candidate to its exact end, check every wrapper length, ensure headers and cells align
   within their column boundaries, preserve the filter, and compare untouched slots byte-for-byte.

The resulting file was structurally checked and installed; UI confirmation of this particular
column edit is still pending. The separate packed-row-count repair was confirmed in Allplan.

## Label formulas are independent of filter expressions
Changing the object-selection filter does not change the Name cell's display formula.
One inherited Name cell used `MID(@507@;2;LEN(@507@)-3)`, not a direct Name reference.
If short numeric marks appear blank or truncated, inspect that formula. Replace it with direct
Name display only when that change is requested/approved; do not silently modify unrelated formulas.

## Door schedule from imported window openings
In the inspected imported model, doors were window openings with `SillMetres = 0`.
The object-type filter returned both `Window opening` and `Window opening layer`; summing
both counted each physical opening twice. An attribute filter on `Object_name = "Window opening"`
and `SillMetres = 0` selected the layer objects once each. Verify this mapping on the live model.

The working legend filter was `@498@="Window opening"&@55010@=0`. IDs 55009-55012 below
were discovered in the project's import XML; they are project-specific, not universal IDs.

| Column | Verified source or formula | Format |
|---|---|---|
| Count | Piece (215), using a native quantity cell | I4 |
| Width | `@55009@*1000` (WidthMetres) | G18.2 |
| Total height | `(@55011@+@55012@-@55010@)*1000` (SpringMetres + ArchRiseMetres - SillMetres) | G18.2 |
| Arch rise | `@55012@*1000` | G18.2 |
| Arched | `_IF_(@55012@>0)"Yes"_ELSE_"No"` | A20 |

The user confirmed the four numeric columns, then the repaired Yes/No output and font match.
Do not reuse historical counts, UUIDs or these custom IDs without checking the current model
and attribute definitions. Zero arch rise displays as a zero dimension, not a dash.

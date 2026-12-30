# 1893 marriages — unverified drafts, not published

Working drafts of the Tarnów 1893 marriage register (Archiwum Narodowe w Krakowie, Oddział w Tarnowie, jednostka 5832176, "Księga małżeństw 1892-1898"), acts 1-66 so far.

1893 is its own year section and its own folder: the register numbers each year from act 1, so mixing years in one file would make the act numbers ambiguous. The 1892 drafts live in `_drafts/1892-marriages/` and end at act 94.

**Status: unverified. Nothing in this folder is a published transcription.** The files are the transcriber's current versions, stored as delivered so they are not lost and so the work is in git. They have not been checked against the scans in a second independent pass, and several readings inside them are marked uncertain by the transcriber's own notation (`[?]`, `X[?]/Y[?]`, `…[?]`).

They sit under `_drafts/`, which Jekyll does not build and which the sitemap and surname-index tools skip, so nothing here renders on the site, appears in a sitemap, or enters `search-index.json`. Publishing them means converting them into `tarnow/*/acts/**/*.md` pages through the normal verification and review path, not moving this folder.

## Files

| File | Acts |
| --- | --- |
| `1893_akty1-6-060d58fd.txt` | 1–6 (first full version, scan 13, DE copy x199 as control) |
| `1893_akty7-12-39d4f7ab.txt` | 7–12 (first full version, scan 14, DE copy x200 as control) |
| `1893_akty13-18-f3af7559.txt` | 13–18 (first full version, scan 15, DE copy x201 as control) |
| `1893_akty19-24-dd4c2356.txt` | 19–24 (first full version, scan 16, DE copy x202 as control; DE date column not read) |
| `1893_akty25-30-a5486b4a.txt` | 25–30 (first full version, scan 17, DE copy x203 as control; DE age column not read) |
| `1893_akty31-36-c41c1012.txt` | 31–36 (first full version, scan 18, DE copy x204 as control; DE age and marital-status columns read only sporadically) |
| `1893_akty37-42-08325864.txt` | 37–42 (first full version, scan 19, DE copy x205 as control; DE age column read sporadically) |
| `1893_akty43-48-79cfcbee.txt` | 43–48 (first full version, scan 20, DE copy x206 as control; DE Uwaga entries are shorter, not a literal equivalent) |
| `1893_akty49-54-92fb5b14.txt` | 49–54 (first full version, scan 21, DE copy x207 as control; PL and DE readings kept side by side where they differ) |
| `1893_akty55-60-5bcb1ffd.txt` | 55–60 (first full version, scan 22, DE copy x208 as control; acts 55 and 56 sit in opposite row order in the two copies) |
| `1893_akty61-66-0abad5f1.txt` | 61–66 (first full version, scan 23, DE copy x209 as control; act 61 is dated earlier than acts 55–57 and acts 64–66 share one date) |

The name suffix is the content hash from the transcriber's delivery; the files are kept byte for byte, with no edits here.

## Scan URL lists

The two lists below are the scan images the readings above were taken from, one public archive URL per line, line number = scan number. They are kept here byte for byte as delivered, so a reading can be checked against its own scan after an environment reset.

| File | Unit | Lines |
| --- | --- | --- |
| `scans_5832176_urls-5f8e697f.txt` | jedn. 5832176 (Polish copies, the base reading) | 124 |
| `scans_5832175_urls-95618c9d.txt` | jedn. 5832175 (German control copies) | 304 |

Both are plain lists: no header, no numbering column, nothing but the `_max` URL of each scan in order. They carry no personal data and no secrets, only the archive's own photo identifiers.

## Notes carried in the file

- p013 (the Polish copy, scan 13) is the first card of 1893: the act column restarts at 1 and every date on it is January 1893. The German copy (x199) has the same six acts under the same numbers, with "1893" in the Jahr column.
- The earlier "akty 95+" label for this card was wrong and is withdrawn; the year ends at 1892 act 94.
- Acts 7-12 (scan 14, `1893_akty7-12-39d4f7ab.txt`) continue the same year without a restart: p014 is a spread whose Polish copy is the base reading and whose German copy (x200, page stamps 376 and 379) is the control. 96 readings are marked uncertain there, and its own open-check list is at the end of that file.
- Acts 13-18 (scan 15, `1893_akty13-18-f3af7559.txt`) continue the year: the Polish copy p015 is the base reading and the German copy x201 is the control. 81 readings are marked uncertain there and its own list of 13 open checks is at the end of that file; the brackets and marks are kept exactly as delivered.
- Acts 19-24 (scan 16, `1893_akty19-24-dd4c2356.txt`) continue the year: the Polish copy p016 is the base reading and the German copy x202 is the control, though the German date column was not read for these acts. 61 readings are marked uncertain there and its own list of 15 open checks is at the end of that file; the brackets and marks are kept exactly as delivered.
- Acts 25-30 (scan 17, `1893_akty25-30-a5486b4a.txt`) continue the year: p017 is a spread whose Polish copy is the base reading and the German copy x203 is the control, though the German age column ("Geburt und Alter") was not read for these acts. 104 readings are marked uncertain there and its own list of 20 open checks is at the end of that file, including the pencil notes under the registrar's signature ("Nr 31/I 909. / L. 29/II 910.", "Nr 23/II 912.") whose meaning is not established. The brackets and marks are kept exactly as delivered.
- Acts 31-36 (scan 18, `1893_akty31-36-c41c1012.txt`) continue the year: p018 is a spread whose Polish copy is the base reading and the German copy x204 is the control, though the German "Geburt und Alter" and marital-status columns were read only sporadically, so the ages come from the Polish copy alone. 112 readings are marked uncertain there and its own list of 31 open checks is at the end of that file, the sharpest being the bride's surname in act 34 (PL "Margerz[?] Pariser[?]", DE "Harpin[?] Rauser[?]") and the unexplained word after the house number in acts 31, 34 and 36. The brackets and marks are kept exactly as delivered.
- Acts 37-42 (scan 19, `1893_akty37-42-08325864.txt`) continue the year: p019 is the base reading and the German copy x205 the control, with the German age column read only where the band was legible. 106 readings are marked uncertain there and its own list of 37 open checks is at the end of that file; the recurring ones are the column 7 annotations, read only in fragments in acts 40-42 because of the fold and a covered card edge, and the unexplained word after the house number in acts 37, 40, 41 and 42. The brackets and marks are kept exactly as delivered.
- Acts 43-48 (scan 20, `1893_akty43-48-79cfcbee.txt`) continue the year: p020 is the base reading and the German copy x206 the control, whose Uwaga column carries shorter entries that are not a literal equivalent of the Polish ones. 102 readings are marked uncertain there and its own list of 40 open checks is at the end of that file; the recurring ones are column 7 read only in fragments across all six acts and the unexplained word after the house number in acts 43, 44, 45, 47 and 48. The brackets and marks are kept exactly as delivered.
- Acts 49-54 (scan 21, `1893_akty49-54-92fb5b14.txt`) continue the year: p021 is a spread whose Polish copy is the base reading and the German copy x207 the control. 142 readings are marked uncertain there and its own list of 55 open checks is at the end of that file. Where the two copies disagree in a name, a trade, a place or a date both readings are recorded with the copy they come from, and neither was chosen; the file's open-check list is the place to settle them. The brackets and marks are kept exactly as delivered.
- Acts 55-60 (scan 22, `1893_akty55-60-5bcb1ffd.txt`) continue the year: p022 is the base reading and the German copy x208 the control. Acts 55 and 56 stand in opposite row order in the two copies, and the witnesses of 55, 56, 58 and 60 are listed in the reverse order too; the file follows the Polish numbering and records the German arrangement beside it rather than renumbering either. 127 readings are marked uncertain there and its own list of 55 open checks is at the end of that file, including the editor's decision on the row order. The brackets and marks are kept exactly as delivered.
- Acts 61-66 (scan 23, `1893_akty61-66-0abad5f1.txt`) continue the year: p023 is a spread whose Polish copy is the base reading and the German copy x209 (jednostka 5832175) the control, and the act column reads 61-66 the same way in both copies. Act 61's month is read as "lipca[?]", a shorter word than the "sierpnia" of acts 62-66, and its date falls before acts 55-57; the date order is recorded as found, not corrected. Acts 64-66 share the date 13 August, which the day column confirms under magnification in both copies. The German copy reverses the witness order of acts 61, 62 and 64, and the registrar's signature disagrees between the copies (PL "Jakub[?] Rapaport, zastepca Rabina w Tarnowie", DE "Saul Rapaport, Rabbinats-Verwalter in Tarnow"), which is the same open question as in the 49-54 batch. Column 7 is read only in fragments in the Polish copy while the German copy carries one stereotyped entry for all six acts. Two pencil notes in the registrar's column, "M. 14/2 917"[?] by act 65 and "M. 30/3 1921"[?] by act 66, are recorded with their meaning unresolved. 128 lines carry an uncertain mark (257 marks in all), and its own list of 63 open checks is at the end of that file. The brackets and marks are kept exactly as delivered.
- For acts 1-6 (scan 13, `1893_akty1-6-060d58fd.txt`), 73 readings are marked uncertain, and the file lists 11 open checks at the end, including a partly legible registrar's title in acts 2-5 and long, faint later annotations in the Uwaga column that need a better scan or an archival query.

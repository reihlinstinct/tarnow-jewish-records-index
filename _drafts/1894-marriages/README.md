# 1894 marriages — unverified drafts, not published

Working drafts of the Tarnów 1894 marriage register (Archiwum Narodowe w Krakowie, Oddział w Tarnowie, jednostka 5832176, "Księga małżeństw 1892-1898"), acts 1-18 so far.

1894 is its own year section and its own folder, for the same reason as the years before it: the register numbers each year from act 1, so mixing years in one folder would make the act numbers ambiguous. The 1892 drafts are in `_drafts/1892-marriages/` and the 1893 drafts in `_drafts/1893-marriages/`, which ends at act 104.

**Status: unverified. Nothing in this folder is a published transcription.** The files are the transcriber's current versions, stored as delivered so they are not lost and so the work is in git. They have not been checked against the scans in a second independent pass, and several readings inside them are marked uncertain by the transcriber's own notation (`[?]`).

They sit under `_drafts/`, which Jekyll does not build and which the sitemap and surname-index tools skip, so nothing here renders on the site, appears in a sitemap, or enters `search-index.json`. Publishing means converting these into `tarnow/*/acts/**/*.md` pages through the normal verification and review path, not moving this folder.

## Files

| File | Acts |
| --- | --- |
| `1894_akty1-6-22b93783.txt` | 1–6 (first reading, scan 30 right page; **superseded by the re-issued 1-6 below, which settles act 6**) |
| `1894_akty1-6-9e37f42a.txt` | 1–6 (re-issued with the addendum that settles act 6 from the act column of scan 31, German copies x217 and x218 as control) |
| `1894_akty7-12-a8c5a29e.txt` | 7–12 (first reading, scan 31 right page, February 1894, German copy x218 as control) |
| `1894_akty7-12_aneks-aa3d2939.txt` | 7–12 columns 4-7 (addendum read from the Polish copy, scan 33 left page; rows matched to the names page three ways) |
| `1894_akty13-18-a5112f88.txt` | 13–18 (version 1, **WITHDRAWN**: it took its dates, registrar and witnesses from the left page of scan 32, which belongs to acts 19-24, so its March dates are the wrong page's) |
| `1894_akty13-18-1860b996.txt` | 13–18 (version 2, current: scan 32 right page for columns 1-3 and scan 33 right page for columns 4-7, February 1894, German copy x219 as control) |

The name suffix is the content hash from the transcriber's delivery; the files are kept byte for byte, with no edits here. Where two deliveries cover the same acts, both are kept and the newer one is the current reading.

## Notes carried in the files

- The 1894 register opens on the right page of scan 30, the same scan whose left page closes 1893 with acts 103 and 104. Acts 1-6 are on that page; the series continues at act 7 on the right page of scan 31, and the next act after 12 (13) belongs on a later Polish page, probably scan 32.
- **The Polish copy is missing the date, registrar, witness and note columns for acts 1-12.** Scan 31's left page carries only one filled row, the columns 4-7 of 1893 act 103, and is blank below it. The dates, witnesses and registrar recorded here therefore come from the German copies (x217, x218) alone and still need confirmation from the Polish copy, and act 6's date is in neither copy at all: it can only be placed between act 5's 25 January 1894 and act 7's 7 February 1894.
- **Act 6 is settled.** The act column on the right page of scan 31 runs 7-12, with a readable 9, 11 and 12 further down and a damaged edge where the first two rows are; the number 6 therefore falls on the previous row, the unnumbered Bawon and Mendel row on the right page of scan 30. So 1894 act 6 is Mojżesz[?] Bawon[?] and Natha[?] Mendel, and act 7 is Markus Wildstein and Chane[?] Eleas[?].
- **On both pages the German copy runs one act behind the Polish.** The German copy numbers Wildstein as 6 and carries an extra pair at the end of its page that the Polish page does not have (Leiser Zang and Brendel Traube, 26 February, which the Polish copy places after act 12). Rows were therefore matched by surname, not by number or position, and the dates from the German copy are attached to the pairs rather than to the numbers.
- The registrar in the German copy reads as Naftali Rapaport, styled Rabbinats-Adjunkt, both names uncertain. That is the same open question as in 1893 (Josef, Jakob or Saul), and it is not unified across the book.
- The columns 4-7 of acts 7-12 are covered by a separate addendum (`1894_akty7-12_aneks-aa3d2939.txt`), read from the left page of scan 33, which carries no act column at all. The rows were therefore matched to the names page by three independent agreements per row — the date the German copy gives for that pair, the place the act itself implies, and the witness list the German copy gives for that pair — and the file shows that reasoning row by row. Rows 1, 3 and 5 agree on all three; rows 2, 4 and 6 rest on the date plus partial witnesses, and the file says so rather than presenting them as settled. Its own open checks include the pencil notes in the date column (four of them, dates from 1910 to 1915 whose meaning is unresolved) and a signature in act 10's note column whose surname is not legible. 37 lines carry an uncertain mark (51 marks in all), and its own list of 9 open checks is at the end of that file.
- Four surname clashes between the copies remain open and are flagged in the files rather than resolved.
- Acts 13-18 exist in two versions, and **version 1 is withdrawn, not merely superseded.** It assigned these acts March dates and the registrar and witnesses of the left page of scan 32; that page carries the columns 4-7 of acts 19-24, not of 13-18, so the whole of that half was the wrong page. Version 2 (`1894_akty13-18-1860b996.txt`) is the current reading and rests on the right page of scan 33 for those columns. It also states the layout rule the mistake exposed: a set's columns 1-3 sit on one scan's right page and its columns 4-7 on the next scan's right page, while the left pages carry the following set (31 right = acts 7-12, 33 left = their columns 4-7, 32 right = acts 13-18, 33 right = their columns 4-7, 32 left = columns 4-7 of acts 19-24). All six acts are February marriages, dated 20, 20, 20, 20, 20 and 25 February 1894. The German copy x219 holds the same pairs as acts 13-18 but in a different order, swapping the Polish 16 and 17, and its own act 13 (Chaim Nessler[?] and Rösel Rettig[?], 20 February) matches no Polish pair. 67 lines carry an uncertain mark (157 marks in all), and its own list of 15 open checks is at the end of that file.
- The acts 1-6 re-issue carries 74 lines with an uncertain mark (184 marks in all) and keeps its own list of 12 open checks; the 7-12 file carries 75 lines with a mark (239 marks in all) and also lists 12 open checks.
- The brackets and marks are kept exactly as delivered.

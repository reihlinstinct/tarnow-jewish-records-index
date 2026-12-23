# Tarnów Jewish records index (Tarnów / Tarnow, Galicia)

Searchable plain-text transcriptions of Jewish civil registry indexes from Tarnów, Poland (Austrian Galicia until 1918): birth, marriage and death indexes of the Israelite registry district of Tarnów, kept as Markdown tables so that search engines, scripts and genealogists can find a surname and an act number without opening the scans.

Browse: https://reihlinstinct.github.io/tarnow-jewish-records-index/ (the same pages are readable here on GitHub).

## Coverage

| Book | Archive reference | Years | Status |
|---|---|---|---|
| Deaths index (Indeks zgonów) | zespół 33/276, signature 79, unit 5832228 | 1877-1899, 174 scans | complete: scans 4-174 transcribed, 7,362 rows |

Source: Archiwum Narodowe w Krakowie, Oddział w Tarnowie, Akta stanu cywilnego Izraelickiego Okręgu Metrykalnego w Tarnowie (Tarnów collection: https://www.szukajwarchiwach.gov.pl/zespol/-/zespol/55222). Scans are public on szukajwarchiwach.gov.pl. Each file's header has the direct scan link and unit link. Related deaths books: 1887-1895 is unit 5832199, 1895-1898 is unit 5832200.

## Dukla certificates (1926)

[Dukla certificate protocol, scan 138](dukla/1164/acts/certyfikaty-przynaleznosci-1906-1927/scan-138.md). Partial transcription of exactly two 1926 citizenship/municipal-affiliation certificate entries (57–58), scan 138 of the 1906–1927 protocol. State Archives in Rzeszów, Sanok Branch; shelfmark 60/1164/0/1/2, unit 22557793. The excerpt is not included in surname search.

## Sanok birth register (1864–1873)

[Sanok birth register, archival unit 60/424/0/-/1](sanok/424/acts/births-1864-1873/README.md). Source-language transcription of 15 surviving retrospective birth entries on 14 numbered pages, plus a separate certification. The register is not a complete list of births in Sanok.

## Site features

The Pages site adds on top of the raw Markdown: a table guide on every scan and surname page giving the register's labels in the original language (Polish for this register, German for future German registers), English and Hebrew, with lang attributes for screen readers, and a client-side name search (search-index.json, generated, no external service).

## Surnames covered

The deaths index 1877-1899 is transcribed in full, letters A-Z: see the [surname index](surnames/index.md), which links every spelling as written to the scan rows where it appears. Spellings are not normalised, so one family can appear under several spellings (Rosenberg, Rozenberg, Rosenbluth, Rosenblut). Search for variants.

## File format

- One file per scan: `tarnow/<zespol>/indexes/<book>/scan-NNN.md`. Transcribed acts go in `tarnow/<zespol>/acts/`.
- YAML front matter: archive, zespol, signature, unit, book, scan number, index pages, direct scan URL, unit URL, letters, years.
- One Markdown table per index page. Columns follow the original: surname | given name or note | Rok (year) | karty (page of the register book) | pozycyj (act number).
- The act number plus year identifies the act in the register book, for example karty 191, pozycyj 193, year 1891 is act 193/1891.
- `[?]` marks an uncertain handwriting reading. Spellings are not normalised. "niezywa urodzone" means stillborn.
- Inference never goes in the data files. Readings only.

## What is not here

The project publishes historical archival records from Tarnów and other collections, including the limited Dukla excerpt above. Transcriptions may include names, dates and family relationships from the original records. We do not publish information about living people or reproduce material marked as withheld. Corrections welcome, see [CONTRIBUTING.md](CONTRIBUTING.md). To request removal of a record, use the private route in [SECURITY.md](SECURITY.md).

## Licence

Code and the transcription tables: MIT, see [LICENSE](LICENSE). The scans and the original registers belong to the archive; check its terms before reusing images.

Keywords: Tarnów, Tarnow, Jewish genealogy, Galicia, Poland, civil registry, akta stanu cywilnego, Izraelicki Okręg Metrykalny, deaths index, indeks zgonów, szukajwarchiwach, JRI-Poland, Rosenberg.

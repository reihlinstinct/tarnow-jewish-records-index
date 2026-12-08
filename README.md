# Tarnów Jewish records index (Tarnów / Tarnow, Galicia)

Searchable plain-text transcriptions of Jewish civil registry indexes from Tarnów, Poland (Austrian Galicia until 1918): birth, marriage and death indexes of the Israelite registry district of Tarnów, kept as Markdown tables so that search engines, scripts and genealogists can find a surname and an act number without opening the scans.

Browse: https://reihlinstinct.github.io/tarnow-jewish-records-index/ (the same pages are readable here on GitHub).

## Coverage

| Book | Archive reference | Years | Status |
|---|---|---|---|
| Deaths index (Indeks zgonów) | zespół 33/276, signature 79, unit 5832228 | 1877-1899, 174 scans | scans 120-122 done (letter R, 1889-1896) |

Source: Archiwum Narodowe w Krakowie, Oddział w Tarnowie, Akta stanu cywilnego Izraelickiego Okręgu Metrykalnego w Tarnowie (Tarnów collection: https://www.szukajwarchiwach.gov.pl/zespol/-/zespol/55222). Scans are public on szukajwarchiwach.gov.pl. Each file's header has the direct scan link and unit link. Related deaths books: 1887-1895 is unit 5832199, 1895-1898 is unit 5832200.

## Site features

The Pages site adds on top of the raw Markdown: a table guide on every scan and surname page giving the register's labels in the original language (Polish for this register, German for future German registers), English and Hebrew, with lang attributes for screen readers, and a client-side name search (search-index.json, generated, no external service).

## Surnames covered so far

Deaths 1889-1896, letter R: Nadranysta, Raach, Rabi, Rader, Raider, Rais, Raiser, Raiski, Rames, Rapaport, Rassner, Rauch, Raucher, Rauchwerth, Raude, Rauner, Reich, Reichberg, Reicher, Reider, Reier, Reies, Reifer, Reifert, Reinbrand, Reiner, Reinhand, Reinhold, Reis, Renn, Ressler, Rester, Rettich, Riblinger, Rieder, Riegel, Riemer, Rifer, Ring, Rister, Rose, Rosenberg, Rosenblath, Rosenblatt, Rosenblut, Rosenbluth, Rosenfeld, Rosenstok, Rosenstrauch, Rosenthal, Rosenzweig, Rossner, Rotenberg, Roth, Rother, Rothkopf, Rothstein, Rottenberg, Rotter, Rottstein, Rozenrop, Rubi czyli Rubin, Rubin, Ruch, Rudner, Rupner, Rutz, Ryst, Ryx, Stoff.

Spellings are as written in the index, so one family can appear under several spellings (Rosenberg, Rozenberg, Rosenbluth, Rosenblut). Search for variants.

## File format

- One file per scan: `tarnow/<zespol>/indexes/<book>/scan-NNN.md`. Transcribed acts go in `tarnow/<zespol>/acts/`.
- YAML front matter: archive, zespol, signature, unit, book, scan number, index pages, direct scan URL, unit URL, letters, years.
- One Markdown table per index page. Columns follow the original: surname | given name or note | Rok (year) | karty (page of the register book) | pozycyj (act number).
- The act number plus year identifies the act in the register book, for example karty 191, pozycyj 193, year 1891 is act 193/1891.
- `[?]` marks an uncertain handwriting reading. Spellings are not normalised. "niezywa urodzone" means stillborn.
- Inference never goes in the data files. Readings only.

## What is not here

No living people and no personal data. These are 19th-century archive records. Corrections welcome, see [CONTRIBUTING.md](CONTRIBUTING.md). To request removal of a record, use the private route in [SECURITY.md](SECURITY.md).

## Licence

Code and the transcription tables: MIT, see [LICENSE](LICENSE). The scans and the original registers belong to the archive; check its terms before reusing images.

Keywords: Tarnów, Tarnow, Jewish genealogy, Galicia, Poland, civil registry, akta stanu cywilnego, Izraelicki Okręg Metrykalny, deaths index, indeks zgonów, szukajwarchiwach, JRI-Poland, Rosenberg.

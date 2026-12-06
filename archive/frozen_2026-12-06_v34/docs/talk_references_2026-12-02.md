# References for the talk (2026-12-02)

For the author's use when writing the talk; not part of `release/`. Every reference was checked against a saved copy in `external/sources_2026-12-02_talk/pages/` (`manifest.csv` there gives the address, time, HTTP status, content type and SHA-256). Archive numbers below (001 to 029) are the numbers of those files. "v15" means `external/sources_2026-12-02_names/`. Bibliographic data come from the Crossref record or from the saved original; where the two differ, the difference is stated. In the quotations, line breaks, end-of-line hyphenation and ligatures of the PDF text are normalised; nothing else is changed (`out/checks/check_talk_references_2026-12-02.py` finds each quotation in its saved file).

## 1. Summary: the nine claims

| Claim | Result | Basis |
|---|---|---|
| C1 Grove Music Online has been used as a data source for quantitative research on composers | supported | items 1, 2, 3, 4 and 6 (full text); item 5 not retrieved |
| C2 In 2011 Grove was extracted automatically by a program; in 2016 to 2021 it was scraped | supported | items 1 and 3. Item 3 gives 2016-2021 as the date of its Grove reference; it does not say how the scraping was spread over those years |
| C3 Researchers who use Grove point out its bias themselves | partly supported | item 1 supports "country-specific bias" (hedged: "might suggest"). Item 6 has the figure "> 85%" European, but as a description of its own sample, which was chosen from Barlow and Morgenstern's dictionary of themes; it is not given as a bias of Grove. Items 3 and 4 have better wording (below) |
| C4 Coverage gaps of Grove: 742 composers, 76 without an entry, 20 with too little information, 646 left | supported, at second hand | item 7, note 2 (also item 2, note 2). Both report Scherer; Scherer's book was not retrieved. The 742 are composers listed in Schwann Opus, and "too sparse" means too sparse to track work locations |
| C5 Grove is organised mainly by single composers, which reflects a 'Great Composers' bias | not retrieved | item 10: HTTP 403 (bot check); the Crossref record has no abstract; the PDF was not supplied by 2026-12-03 (rounds v21 to v23) |
| C6 Conditions of use of Grove | partly supported | item 14 supports s.29A of the UK Act. Item 11 was saved, but the page it now leads to says nothing about text and data mining. Items 12 (404) and 13 (403) not retrieved |
| C7 Biographical dictionaries cover regions unevenly | not retrieved | item 8: HTTP 403 (bot check); no page could be read; the PDF was not supplied by 2026-12-03 (rounds v21 to v23) |
| C8 IMSLP is a common upstream source of several datasets | supported for GiantMIDI-Piano, PBSCR, Tsai and Ji 2020, and MusicScore; not retrieved for item 18 | v15 001, items 15 (full text), 16 and 17 (abstract only). Item 18: redirect to another site not followed; its Crossref record has no abstract |
| C9 In many historical music datasets the distribution of success follows a power law | supported by the abstract only | item 9 not retrieved (403); the abstract is in the Crossref record 026; the PDF was not supplied by 2026-12-03 (rounds v22 and v23) |

## 2. References

### Item 1 (archive 001)

Borowiecki, Karol J., and John W. O'Hagan. 2012. "Historical Patterns Based on Automatically Extracted Data: The Case of Classical Composers." *Historical Social Research* 37 (2): 298-314. DOI on the author's list: 10.12759/hsr.37.2012.2.298-314.

Crossref: no record (020, HTTP 404), so the citation is from the saved original. The DOI is not printed in the saved PDF, so it is not confirmed. The PDF is an extract of HSR issue 140 with its cover and contents; journal page = PDF page + 294.

- C1. Quote (p. 299, 001): "Grove Music Online is one of the leading online resources for music research and contains more than 50,000 signed articles and 30,000 biographies."
- C2. Quote (p. 299, 001): "In order to overcome this constraint we developed a purpose-built java application that automatically extracts and processes information, similar to that used in other contexts for example by newspapers. The purpose of the underlying application is a first attempt to automate information extraction from Grove Music Online."
- C2, date of access. Quote (p. 314, 001): "Grove Music Online. 2011. Oxford Music Online, <http://www.oxfordmusiconline.com> (accessed on 5-8 March 2011)."
- C3. Quote (p. 301, 001): "This might suggest a country-specific bias in Grove. The top 500+ were chosen on the basis of many musical sources (see Murray, 2003) from many different countries whereas the Grove is a British publication."
- C3. Quote (p. 303, 001): "This then would be a double bias; namely a disproportionate number of composers listed for Britain (compared to the top 500+ ranking based on multiple, international sources) and a higher word count per composer even though many of these might be considered less important."

The bias named here is towards Britain, compared with the top composers of Murray (2003). The next sentence on p. 301 says that this does not explain the whole picture.

### Item 2 (archive 002; Crossref 021)

O'Hagan, John, and Karol Jan Borowiecki. 2010. "Birth Location, Migration, and Clustering of Important Composers: Historical Patterns." *Historical Methods: A Journal of Quantitative and Interdisciplinary History* 43 (2): 81-90. DOI 10.1080/01615441003729945. Crossref and the saved original agree.

- C1. Quote (p. 81, abstract, 002): "This information is compiled from the large, Grove Music Online (2009) encyclopedia."
- C3, on single sources in general. Quote (p. 83, 002): "Figure 1 highlights the bias that can emerge from using just one source, a bias that is inevitably toward the country of origin of the source." The figure is about Gilder and Port's dictionary, not Grove.
- C4. Quote (p. 90, note 2, 002): "However, for 76 composers there was no entry in Grove and for another 20 the information in Grove was too sparse to track work locations, leaving 646 composers for study."

### Item 3 (archive 003; Crossref 023)

Borowiecki, Karol Jan, Nicholas Martin Ford, and Maria Marchenko. 2023. "Harmonious relations: quality transmission among composers in the very long run." *European Review of Economic History* 27 (3): 454-476. DOI 10.1093/ereh/head005. Published online 17 April 2023; Crossref gives 8 August 2023 for the print issue. Crossref and the saved original agree.

- C1. Quote (p. 454, 003): "First, we source composer biographies from Grove Music Online (2016–2021), an authoritative compendium which chronicles the artistic careers of musicians through history."
- C2. Quote (p. 458, 003): "Additional data on music composers is scraped from Grove Music Online (Grove), a digital reference which builds on and continues the printed volumes of the New Grove Dictionary of Music and Musicians."
- C2, dates. Quote (p. 475, 003): "Grove Music Online, Oxford Music Online, 2016–2021. URL: http://www.oxfordmusiconline.com."
- C3. Quote (p. 473, 003): "One bias relates to the geographic distribution of the composers in our dataset. We acknowledge there is a heavy weighting of European and US composers, which is likely disproportionate in the context of global music history." The dataset combines Grove and Pfitzinger (2017).

### Item 4 (archive 004; Crossref 024)

Borowiecki, Karol Jan, Martin Hørlyk Kristensen, and Marc T. Law. 2025. "Where are the female composers? Human capital and gender inequality in music history." *European Economic Review* 171: 104893. DOI 10.1016/j.euroecorev.2024.104893. The file name of the saved PDF says 2024; the original and Crossref give volume 171 (2025), and the original was available online on 12 November 2024.

- C1. Quote (p. 1, abstract, 004): "We use the length of a composer's biographical entry in Grove Music Online to measure composer prominence, and shed light on the determinants of the gender gap with a focus on the development of composers' human capital through families, teachers, and institutionalized music education."
- C1. Quote (p. 5, 004): "We obtain our primary source of data on composers by scraping the music encyclopedia Grove Music Online, an English-language encyclopedia covering music, musicians, and related topics."
- C3. Quote (p. 5, note 19, 004): "An often levied criticism of Grove is its over-emphasis on composers from English speaking countries (O'Hagan and Borowiecki, 2010)." The same note says that the over-representation of Anglophone composers is unlikely to introduce significant bias into their estimates.

### Item 5 (archive 005, not retrieved; Crossref 022)

Borowiecki, Karol Jan. 2022. "Good Reverberations? Teacher Influence in Music Composition since 1450." *Journal of Political Economy* 130 (4): 991-1090. DOI 10.1086/718370.

Not retrieved: HTTP 403, a page that asks for JavaScript and cookies (bot check). The Crossref record has no abstract. Item 6 is the working paper version.

### Item 6 (archive 006): working paper version of item 5

Borowiecki, Karol Jan. 2021. "Good Reverberation? Teacher Influence in Music Composition since 1450." Trinity Economics Papers (TEP) Working Paper No. 0521, June 2021, Trinity College Dublin.

Differences from Crossref 022 (item 5): the title has "Reverberation" (singular) in the working paper and "Reverberations" in the article; year 2021 against 2022. Page numbers below are those of the working paper, not of the article.

- C1. Quote (p. 11, 006): "Data on music composers is collected from the New Grove Dictionary of Music and Musicians (Grove), the leading encyclopedia for musicology offering comprehensive coverage of music and musicians."
- C3, only the figure. Quote (p. 2, 006): "The composers in our sample are overwhelmingly (> 85%) European, from all corners of the continent, and while some are household names today, many are less well-known."

What the original says: the sample is 349 composers with at least five themes in the dictionary of Barlow and Morgenstern (p. 11). The sentence describes that sample; the paper does not present it as a bias of Grove. On p. 12 the term "country-specific biases" is used for something else: Murray's index is said to mitigate that concern. The appendix (p. 13) adds that most biographical records from Grove were collected by hand and that a program collected the systematically available data.

### Item 7 (archive 007): working paper version of item 2

O'Hagan, John, and Karol Jan Borowiecki. 2015. "Birth Location, Migration and Clustering of Important Composers: Historical Patterns." Trinity Economics Papers (TEP) Working Paper No. 0115, February 2015, Trinity College Dublin. The article (item 2) appeared in 2010; this working paper is dated later.

- C4. Quote (p. 3, note 2, 007): "Scherer (2004) used the 742 composers listed in Schwann Opus. These are composers with extant recorded music during the time span 1650 to 1849."
- C4. Quote (p. 3, note 2, 007): "He then obtained biographical information from the New Grove Dictionary of Music and Musicians (1980). However, for 76 composers there was no entry in Grove and for another 20 the information in Grove was too sparse to track work locations, leaving 646 composers for study."

The work reported on (not retrieved; Crossref 025): Scherer, F. M. *Quarter Notes and Bank Notes: The Economics of Music Composition in the Eighteenth and Nineteenth Centuries*. Princeton: Princeton University Press. DOI 10.1515/9780691188096. Items 2 and 7 cite it as 2004; Crossref gives 31 December 2003 (print) and 2 November 2018 (online) and the type "edited-book". 742 - 76 - 20 = 646.

### Item 8 (archive 008): not retrieved

https://core.ac.uk/download/30274796.pdf: HTTP 403 (bot check). The document was not seen, so no citation is given, and pp. 35 and 42 could not be checked (C7). Nothing on the list gives a DOI for it.

### Item 9 (archive 009, not retrieved; Crossref 026): abstract only

Gustar, Andrew. 2020. "Fame, Obscurity and Power Laws in Music History." *Empirical Musicology Review* 14 (3-4): 186-215. DOI 10.18061/emr.v14i3-4.7003. Published online 6 July 2020 according to Crossref.

https://core.ac.uk/download/327071033.pdf: HTTP 403 (bot check). That this file is Gustar's article follows from the DOI on the author's list; it was not confirmed from the file.

- C9, abstract only. Quote (abstract in the Crossref record, 026): "It starts from the observation that the patterns of success, across many historical music datasets, follow a similar mathematical relationship known as a power law, often with an exponent approximately equal to two."

### Item 10 (archive 010, not retrieved; Crossref 027)

Rose, Stephen, and Sandra Tuppen. 2014. "Prospects for a Big Data History of Music." In *Proceedings of the 1st International Workshop on Digital Libraries for Musicology*, 1-3. ACM. DOI 10.1145/2660168.2660177.

Not retrieved: HTTP 403 (bot check); no abstract in Crossref. That the file on the Royal Holloway site is this paper follows from the DOI on the author's list and the workshop name in the address; it was not confirmed. C5 could not be checked.

### Item 11 (archive 011)

University of British Columbia Library. "Oxford Music Online." A-Z Databases. The address on the list (resources.library.ubc.ca/page.php?id=493) redirects to https://guides.library.ubc.ca/az/oxford-music-online, saved on 2026-12-02.

- C6: not supported by the saved page. It has no statement on text and data mining (the word "mining" does not occur) and no "No". It gives access information, for example quote (011): "UBC Login Required". An older version of the page may have had the statement; it was not looked for.

### Item 12 (archive 012): not retrieved

Montana State University Library, text and data mining page: HTTP 404, "The page you're looking for can't be found". C6 could not be checked with it.

### Item 13 (archive 013): not retrieved

Oxford Academic, "Contact us": HTTP 403 (bot check). The Text and Data Mining Reservation Policy (C6) could not be checked.

### Item 14 (archive 014)

The University of Sheffield, University Library. "TDM on Library Collections and Subscribed Resources." https://sheffield.ac.uk/library/research/text-and-data-mining-tdm/tdm-university-collections-and-subscribed-resources, saved on 2026-12-02.

- C6. Quote (014): "Remember that, under section 29A of the UK Copyright, Designs and Patents Act 1988, researchers at UK institutions have a legal right to carry out text and data mining (TDM) on lawfully accessed copyright works for the purpose of non-commercial research."
- C6, on OUP. Quote (014): "Non-commercial text and data mining is permitted on OUP journals that fall under the University of Sheffield's read and publish licence agreement."

The right is described for researchers at UK institutions. The sentence on OUP is about journals under Sheffield's licence; the page does not mention Grove Music Online.

### Item 15 (archives 015 and 016; Crossref 028)

Jain, Arhan, Alec Bunn, Austin Pham, and TJ Tsai. 2024. "PBSCR: The Piano Bootleg Score Composer Recognition Dataset." *Transactions of the International Society for Music Information Retrieval* 7 (1): 159-178. DOI 10.5334/tismir.185. Saved here: arXiv 2401.16803 v3 (5 August 2024), abstract page and full HTML text (no page numbers). The published article is archived in `external/sources_2026-11-30_docs/pages/001_PBSCR_paper_doi.html`. Crossref and arXiv agree on authors and title.

- C8. Quote (section 1, 016): "it uses solo piano sheet music images from IMSLP, extracts a previously proposed feature representation called a bootleg score, and presents the features in a compact and convenient format (binary 2D images)"
- C8. Quote (section 3.1, 016): "For each composer, we iterated through all of their works and downloaded all PDF sheet music scores and associated metadata."

### Item 16 (archive 017): abstract only

Tsai, TJ, and Kevin Ji. 2020. "Composer Style Classification of Piano Sheet Music Images Using Language Model Pretraining." arXiv 2007.14587 v1 (29 July 2020); according to the arXiv page, accepted at the International Society for Music Information Retrieval Conference (ISMIR) 2020. No Crossref record on the list; pages of the proceedings not given.

- C8, abstract only. Quote (abstract, 017): "We train AWD-LSTM, GPT-2, and RoBERTa language models on all piano sheet music images in IMSLP."

This is a set of models trained on IMSLP; item 15 describes itself as the extension of this work with a focus on the dataset.

### Item 17 (archive 018): abstract only

Lin, Yuheng, Zheqi Dai, and Qiuqiang Kong. 2024. "MusicScore: A Dataset for Music Score Modeling and Generation." arXiv 2406.11462 v1 (17 June 2024). No Crossref record on the list.

- C8, abstract only. Quote (abstract, 018): "In this work, we propose MusicScore, a large-scale music score dataset collected and processed from the International Music Score Library Project (IMSLP)."

### Item 18 (archive: manifest row 19, no file; Crossref 029): not retrieved

Pugin, Laurent, and Claudio Bacciagaluppi. 2020. "An Analysis of Musical Work Datasets and their Current Level of Linkage." In *7th International Conference on Digital Libraries for Musicology*, 32-39. ACM. DOI 10.1145/3424911.3425518.

The DOI address redirects to dl.acm.org, which is not on the list, so it was not followed. The Crossref record has no abstract. That the paper analyses IMSLP and MusicBrainz (C8) could not be checked.

### GiantMIDI-Piano (archived in v15)

Kong, Qiuqiang, Bochen Li, Jitong Chen, and Yuxuan Wang. 2022. "GiantMIDI-Piano: A Large-Scale MIDI Dataset for Classical Piano Music." *Transactions of the International Society for Music Information Retrieval* 5 (1). DOI 10.5334/tismir.80. Archive v15 001 (`external/sources_2026-12-02_names/pages/001_giantmidi_tismir_doi.html`); authors, volume and issue from the metadata of that page, page range not given there. No Crossref record on the list.

- C8. Quote (section 3.1, v15 001): "To begin with, we acquire the names of composers and the names of music works by parsing the web pages of the International Music Score Library Project, 4 the largest publicly available music library in the world."
- C8. Quote (section 3.1, v15 001): "We acquire 143,701 music works composed by 18,067 composers by parsing those web pages."

("4" in the first quotation is a footnote mark.)

## 3. Not retrieved

| Item | Archive | Result |
|---|---|---|
| 5 | 005 | HTTP 403, bot check ("Just a moment..."); working paper item 6 used |
| 8 | 008 | HTTP 403, bot check |
| 9 | 009 | HTTP 403, bot check; abstract in Crossref 026 |
| 10 | 010 | HTTP 403, bot check |
| 12 | 012 | HTTP 404 |
| 13 | 013 | HTTP 403, bot check |
| 18 | row 19, no file | redirect to dl.acm.org, not on the list, not followed |
| Crossref 10.12759/hsr.37.2012.2.298-314 | 020 | HTTP 404, "Resource not found." |

Redirects followed inside the same site: item 6 (tcd.ie to www.tcd.ie) and item 11 (resources.library.ubc.ca to guides.library.ubc.ca).

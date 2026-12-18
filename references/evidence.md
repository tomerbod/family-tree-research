# Evidence: grading, proof chains, names and dates

## Contents
1. The three grades, and family memory
2. What counts as a primary record
3. Proof chains ("is there official proof?")
4. Names: one person, many names
5. Dates and ages
6. Compiled trees: what goes wrong
7. Conflicts and negative results
8. When the search is enough

## 1. The three grades, and family memory

| Grade | Meaning | Typical basis |
|---|---|---|
| **Confirmed** (`ok`) | A primary record states the link. | A marriage register naming the bride's father; a death record naming the parents; a headstone "son of Yosef" whose dates fit. |
| **Strong** (`strong`) | Several independent sources agree, and no single one states the link. | A census household plus a marriage record that agree on names, ages and town. |
| **Lead** (`lead`) | Only a compiled tree, family memory, or one indirect source. | A Geni profile; "grandma always said…"; a same-named person in the right town. |

`status` grades the person's own records: that this is the right person, and the parent of the person below them. Their place in the tree also depends on everyone below them (next paragraph). The link to their parents can be weaker than the person's own grade: set `"link": "uncertain"` on the child (both sides) or, better, a `father` / `mother` claim with its own `status`, and the chart draws weak edges dashed.

**Nobody is more certain than the weakest link below them.** A person's place in the tree is reached through everyone between them and the starting person. So their place can't be more certain than the lowest grade on that path, and an unproven link holds everyone above it at Strong at most.

This holds however well documented the person is. A rabbi known from newspapers, books and a census is certainly real. But if his only tie to the family is a granddaughter graded Strong, his place in this tree is Strong.

When cousin marriage creates two paths to the same ancestor, grade each path on its own bottleneck. The page can show both routes; the person's displayed grade is the best path that still respects each path's weakest link. A directed cycle (A ancestor of A) is invalid; a shared ancestor reached twice is not.

Grade each person on their own records in `tree.json`. `build_tree.py` shows anyone above a weaker link at that link's grade, keeps `own_status` when it differs, and prints a `held` line per weak link. When the weak link is confirmed, everyone above it rises with it. `build_tree.py --plan` lists the weak links that hold back the most people: they are the best targets for the next round.

**Independence of sources.** Two websites or two trees that reproduce the same register entry count once. Prefer an `origin` key on sources that are copies, and never raise Strong on two mirrors of one record.

**Family memory** (`{family}`) is evidence, and often the only lead into a branch. Record who said it and when, in `research-log.md`. On the page, tag it and never phrase it as fact. When a record later confirms it, replace the tag with the link. When a record contradicts it, keep both and say so; families are often right about the person and wrong about the details.

**Deductions** are written as deductions: "so Rokhl and Rachel are very likely the same child: same parents, same year, and no other daughter appears". A strong deduction can justify Strong, but not Confirmed.

## 2. What counts as a primary record

A primary record was made at the time, by someone in a position to know, usually for official use. From most to least formal:

1. **Original registers**: civil or religious birth, marriage and death registers (the image, not only the index), and court and probate files.
2. **Government files about the person**: emigration and immigration files, passport applications (sometimes with certificates attached), naturalisation, population registers, ID cards that list parents' names, army records, and archive certificates issued from these.
3. **Burial society registers** (Chevra Kadisha): the burial date and plot, sometimes the father's name and the last address.
4. **Headstones**: primary for the death and usually reliable for the Hebrew father's name. Birth dates on stones are often wrong.
5. **Contemporary newspapers**: death and mourning notices, wedding announcements, official lists (marriage registrations, new lawyers or doctors, immigrants, donors), birthday greetings.
6. **Memorial testimony**, such as Yad Vashem Pages of Testimony. These are signed and close in time, and they give parents, spouses and maiden names. They are still one relative's memory: treat them as strong secondary evidence.
7. **Books**: memorial (yizkor) books, rabbinic biographies, community histories. Check whether their facts come from records.
8. **Compiled trees and family histories**: leads only, whoever wrote them.

An index or transcription points you to a record but is not the record itself. When an image exists, cite the image page and quote it. When only the index is available, say "index only; image not seen".

Keep the exact locator and the layer actually read in a source note; see [recording-evidence.md](recording-evidence.md). Check each claim separately: a confirmed parent link does not establish an uncited death date, occupation or migration route. In an indexed family or passenger record, identify whose role each name, date and place describes before assigning it to a person.

## 3. Proof chains ("is there official proof?")

When the user asks for proof that two names are one person, or that someone is someone's child, lay out the chain as a table, oldest record first. An invented example, proving that "Rokhl" in a 1910 birth register is the Rachel Katz who died in 1980:

| # | Record (link) | What it states | Link it makes |
|---|---|---|---|
| 1 | 1910 birth register, Town X | Rokhl, born to Moshe Levin and Dina | her parents |
| 2 | 1921 emigration file | Moshe and Dina Levin travel with a daughter Rachel, 11 | Rokhl = Rachel (same parents, age fits) |
| 3 | 1935 marriage register | Bride Rachel Levin, daughter of Moshe and Dina; groom Katz | her married name |
| 4 | 1980 burial register | Rachel Katz, father Moshe | her death |
| 5 | Her ID card (family copy; described, not linked) | Parents Moshe and Dina, born 1910 | steps 1 to 4 |

Then say plainly:

- which steps a record states, and which are deductions (here, Rokhl = Rachel rests on the same parents and a matching age);
- the weakest link, and why it is weak;
- the record that would close it, and where it is held (for example, the birth register for that town and year at the national historical archive), with an offer to draft the request.

Formality matters to users who need proof for official purposes, such as citizenship. For them, an archive's certified copy of an original register outweighs any number of headstones and trees.

## 4. Names: one person, many names

The same person is often written differently from one record to the next:

- **Hebrew name and everyday name.** Jews often had a Hebrew name for religious use and an everyday name in the local language, sometimes with the same meaning. Common pairs in Eastern Europe (Hebrew / Yiddish):

  | Men | Women |
  |---|---|
  | Zeev / Wolf | Feiga / Tzipora |
  | Dov / Ber | Golda / Zahava |
  | Aryeh / Leib | Shayna / Yaffa |
  | Tzvi / Hirsh | Rayzel / Shoshana |
  | Naftali / Hirsh | Gittel / Tova |
  | Ephraim / Fishel | |
  | Yehuda / Leib | |

  In French North Africa the civil name was often French (Hebrew / French):

  | Men | Women |
  |---|---|
  | Hayim / Aimé | Mas'uda / Messody, Fortunée |
  | Shalom / Charles | Penina / Perla |
  | Avraham / Albert | |
  | Yaakov / Jacques | |
  | Mordechai / Mardochée | |

  Messody and Fortunée are women's names. The man's name Mas'ud is spelled Messaoud or Massoud in French. One French name can stand for different Hebrew names in different families, so take the pairing from the family's own documents (ketubah, headstone, ID card) rather than from this table. Sephardi families also used Spanish forms, such as Vidal (men) and Vida (women) for Hayim. In Baghdad, women's names of Arabic origin (Farha, Mas'uda) were used beside Hebrew ones (Simha, Mazal).

  A headstone, ketubah or rabbinate record may use the Hebrew name, and a civil record the everyday one. Treat a pairing as evidence only together with matching parents, dates or places, and cite a source for the pairing itself when you rely on it.
- **Double names** ("Chaya Sara") get split: one document uses the first, another the second.
- **Transliteration.** Russian has no H, so Hirsh becomes Girsh and Hinda becomes Ginda. Polish sz is sh and cz is ch. German w is v. Hebrew has no vowels, so Goldstein, Goldshtein and Goldsztajn are one surname. French spellings of Hebrew and Arabic names use ou for u (Ouaknine, Ouhana), ch for sh (Chalom) and kh for the guttural (Makhlouf), and write Ben joined or apart (Bensoussan, Ben Soussan, Ben-Soussan); search each, since some indexes treat them as different names.
- **Grammar.** In Lithuanian, a woman's surname takes -aitė, -ytė or -iūtė when unmarried and -ienė when married. In Polish, -ski becomes -ska. In Russian, the patronymic carries the father's name (Movshovich means son of Movsha).
- **Hebraised surnames.** Many Israelis changed their surname in the 1940s to 1960s, especially civil servants, army officers and professionals. Look for both names in newspaper lists and Israel State Archives files.
- **Surnames.** Sephardi communities took surnames in the Middle Ages, long before the Austrian (1787) and Prussian (1812) surname laws, so a Sephardi surname can run back many generations. Even so, a shared surname alone does not make two people one family.
- **Same names in the next generation.** Naming customs differ, and they point in opposite directions, so know the family's custom before reading anything into a name.
  - Ashkenazi children were named after dead relatives. A child named after a living person is unusual among Ashkenazim, and suggests that person had already died.
  - Sephardi and most Mizrahi families, from North Africa and the Middle East, named children after *living* grandparents. The usual order was the first son after the father's father, the first daughter after the father's mother, then the mother's parents. So a grandchild's name says nothing about whether the grandparent had died. The eldest son's name usually gives his paternal grandfather's name, which is a Lead for the next generation up, not proof.

  When you use a name as a clue, write which custom you are applying and what it implies, for example: "named after his living grandfather, as was the Moroccan custom; this says nothing about when the grandfather died".

  Under both customs, cousins often share a full name. Use spouse, age and place to tell them apart.
- **Married names.** A wife's married surname is often written down as her maiden name. Check whether the "maiden name" equals her husband's surname.

## 5. Dates and ages

- The Russian Empire, including Lithuania, Latvia, Belarus, Ukraine and Congress Poland, used the Julian calendar until 1918. Add 12 days for dates in the 19th century and 13 days from 1900. Some records give both dates.
- Hebrew dates: convert them with a reliable converter (hebcal.com), and remember the day starts at sunset. Give both dates in the text when the record gives the Hebrew one. Ketubot and rabbinical-court records usually give only the Hebrew date.
- Ottoman lands (Turkey, the Levant, and Iraq until the First World War) used two other calendars. The Hijri (Islamic) calendar is lunar. The Rumi (Ottoman civil) calendar was adopted in 1840: it had Julian months with the year starting in March, and years counted from the Hijra, 584 years behind the Gregorian. Its days were aligned with the Gregorian calendar in February 1917. Convert both with the Turkish Historical Society's converter (ttk.gov.tr/tarih-cevirme-kilavuzu).
- Ages in censuses, death records and on headstones are often estimates; a range of one to three years is normal. Emigration papers sometimes changed ages on purpose, to fit a visa or certificate category.
- When documents disagree on a birth year (1910 against 1911, say), keep both, cite each, and prefer the earliest record made closest to the birth.

## 6. Compiled trees: what goes wrong

- Trees copy each other, so ten trees that agree count as one source.
- Two different people with the same name get merged, often a grandfather and a grandson.
- Rabbinic and noble descents are often legendary or unsourced. Record them as "a family tradition, per [tree]" and look for the book or record the tree relies on.
- Dates are often guessed ("c.1800"), and the guess gets copied as fact.
- Maiden and married names get swapped (see section 4).
- Still use trees: they hold the family's memory, and their profile notes, uploaded photos and documents can point to real records. Cite them as leads, with a link to the profile.

## 7. Conflicts and negative results

- **Conflicts.** A conflict about the link itself (which parents, or whether two names are one person) must be resolved before the link is Confirmed: explain why one record is right and the other wrong, or keep the person Strong. Put conflicts in the person's text, plainly: "The family dates her death to 1951; the burial register gives 3 March 1953." Use the record's date in the box, and add a question to `questions` if it matters.
- **Negative results.** Put them in `searched`, with the register, the years and the outcome. Distinguish "searched, not found" from "records not preserved for these years", and both from "not searched: the site blocked us". When an archive answers a request, cite its letter in `research-log.md`.
- **Coverage.** Record the actual issues, images or pages inspected and any inaccessible years, not only the date range typed into a search. A search of catalogue descriptions does not examine the names inside undigitised records. Keep rejected candidates and their mismatches in the log; see [recording-evidence.md](recording-evidence.md#search-coverage-and-rejected-identities).
- **Absence.** A missing record is weak evidence. Registers have gaps, people registered late or elsewhere, and births were sometimes registered in the mother's home town.

## 8. When the search is enough

Genealogists hold a conclusion to the Genealogical Proof Standard. Its first test is a "reasonably exhaustive" search. A search is reasonably exhaustive when:

- every source likely to hold the record has been searched: the registers, burial records, censuses, immigration files, newspapers and testimony for that place and period, not only the convenient databases;
- each was searched in every name form (section 4), for the person, their brothers and sisters, and their spouse;
- the records that should exist but weren't found are listed in `searched`, with the reason ("not preserved for 1880–1890", "not indexed; request from the archive");
- and new searches have stopped changing the answer.

Until then, a conclusion is provisional, and the page should say what is still to be searched. The other tests follow from the rest of this file: complete citations, correlation of the evidence, conflicts resolved (or the conclusion kept below Confirmed), and a written conclusion that explains the reasoning.

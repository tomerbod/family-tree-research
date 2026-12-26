# Recording evidence so another reader can check it

A working link is not enough: it must open the intended record and the record must support the particular claim. Use these notes alongside [evidence.md](evidence.md). They use the existing `sources`, `searched`, `questions` and text fields; they do not require a particular image viewer. Optional private scan annotations use the source-level `scan_pages` field described in [tree-json.md](tree-json.md#sources).

## Source notes for key records

For a record that carries a key or contested link (a proof chain, a conflict, a request for official proof), keep a Markdown note such as `docs/source-notes/MAR1921.md`, keyed to the source ID in `tree.json`. Other records need only the exact locator in the source's `title` and the claim check below. Use one note per record, with separate claim rows where it supports several people or facts. The following is a **fictional example**, not an archive finding:

```markdown
# MAR1921
Repository: Example Municipal Archive
Source URL: https://example.org/register/1921/marriages/14
Accessed: 2026-01-15
Archival locator: fonds X, series Y, register Z, folio 12 verso, entry 14
Viewer locator: image 27; PDF page 29 (1-based); printed page 12v
Layer actually read: original register image
Access: public image; no login
Preserved original: evidence/MAR1921.pdf, if the user keeps copies and copying is permitted
Excerpt: evidence/excerpts/MAR1921-row.png
Crop: source PDF page 29; x=80, y=410, width=900, height=180 pixels
Render: 150 dpi; page as originally oriented; no rotation or contrast change
Context: header excerpt retained from the same page at the same x range

| Claim | Words/fields read | Person's role | Assessment |
|---|---|---|---|
| Bride's father is Moshe | "daughter of Moshe" | bride | supports parent link |
| Groom's birth year | age 31 at marriage | groom | approximate; no exact birth date |

Link review: opened the cited URL; checked title, entry and relevant columns
Limit: no original birth entry examined
```

Omit inapplicable fields and explain unavailable locators; never invent them. Record PDF page position, printed page, image number and entry number separately. If using a zero-based page index, label it explicitly. Record coordinates in a stated unit and orientation; PDF points and rendered-image pixels are not interchangeable. Note redactions and other edits. An optional checksum can identify the preserved original used to make an excerpt.

Use the existing source `title` and `access` fields to expose the locator and access limitations to readers. Keep detailed notes outside the public deployment unless selected for publication. Do not add the note path as an unsupported source field and assume the builder displays it.

## Identify the source layer

Say which of these was examined: original image, index entry, catalogue description, edited transcription, compiled chart, testimony transcript or audiovisual recording. They are different forms of evidence.

- A catalogue can identify a register covering the right years without identifying the person in it.
- An edited transcription in a modern finding aid can quote an older petition. Cite both the finding-aid page and the original reference it gives, and say the manuscript was not seen.
- A testimony transcript does not establish that the recording was viewed. Preserve the speaker, interview/document reference and page or timestamp actually examined.
- An index's date or place may belong to another person in the record. Check whether the named person is the traveller, relative already at the destination, witness, parent or informant.

## Excerpts that preserve meaning

Where copying is permitted, retain an unedited source copy before making excerpts. An excerpt should be legible and include the entry number and enough surrounding context to identify the row.

For wide tables, retain the relevant headings separately at the same horizontal position as the row, and label both. A mark under the third marital-status column is interpretable only after its heading has been checked. Include marginal notes when they change the interpretation. Keep the full source reference beside the excerpt, with a link back to the original when possible.

For large bundles without reliable page links, give the reader the precise image/page/entry locator and, when appropriate, a permitted excerpt with its caption. Reopen the citation to check where it lands; some viewers ignore `#page=` fragments. Do not claim a catalogue page opens a scan when it does not.

Preserving a private research copy and publishing an image are separate decisions. Respect reproduction conditions and the living-person rules in SKILL.md. Do not deploy the entire research folder, identity documents, private correspondence or unrelated people's details with a public excerpt. If an image cannot be published, retain a permitted private copy or precise locator and explain what was read.

## Optional scan reading view for the family copy

When the user has asked to keep copies and sharing the record with the intended family is permitted, add a `scan_pages` entry to the source. Read the actual image, transcribe the relevant original words rather than treating OCR output as verified, and use `[illegible]` or a clearly marked uncertain reading when necessary. Keep translations and inference separate from transcription, in the source note or a cited research sentence.

For each fact, mark the precise name/relationship/date field with a short label and its transcription if useful. Use normalized image coordinates, measured on the exact image in the bundle. Do not paint marks over the original scan; the page draws the overlays on top of the image, letting the reader open the image itself without marks. Include a page/image/entry locator and link to the original record. For a table, include the headings or explanatory context, not only the highlighted row. Use multiple pages when context spans sheets. The family-copy build displays these entries; the normal published page omits them entirely. Review every image, transcription and annotation for permissions, correctness and living-person details before including them. Do not publish the bundle or send materials to OCR services without authorization.

## Check the claim as well as the link

1. Open the citation as a reader would. Confirm that its title/date and actual page or image match the note.
2. Read the passage and the person's role, not just a highlighted name or search snippet. Check what each date and place field refers to.
3. State whether it supports the claim, contradicts it, or supplies context only. A child's birth date can be established while a later death date remains unresolved; a person's `status` does not certify every sentence of their biography.
4. Record the check date and access limits. A login requirement or unavailable image must be visible in the source description.

HTTP status checks find broken links, not wrong evidence. Automated checks may also find missing files or malformed locators, but content verification still requires reading the record. Do not report an HTTP-only check as evidence verification.

## Search coverage and rejected identities

In `research-log.md`, record the collection, query and name forms, date and place filters, result count, pagination completed, source layer examined and actual image/page ranges read. Note missing years, access restrictions and whether a query searched descriptions rather than names inside images. Summarise this in the existing `searched` field; use `questions` for the record still needed.

For example: "Surname search, nominal range 1918–1933; only 1923 images were accessible; no match in the six pages read." This is not a search of all registers or newspapers for 1918–1933. Likewise, locating an undigitised court register is a lead for an archive request, not a search of its contents.

Keep rejected namesakes in the log with the mismatch that excludes or weakens them. A small candidate table with birth, parents, spouse, places, dated appearances, contradictions and decision helps prevent the next round from merging them again. Use the exact documented name variants; a possible nickname or name translation alone does not settle identity.

For missing-person cases, distinguish an announcement opening proceedings, a final death declaration, the death date assigned by a court and the actual death date. A spouse recorded as widowed supplies a limit on their recorded marital status, not a date or cause of the missing person's death.

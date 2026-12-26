# tree.json: the page's data

`build_tree.py` turns `tree.json` into the page. `assets/example-tree.json` uses every field below.

## Top level

| Field | Required | Meaning |
|---|---|---|
| `title` | yes | Page title, 2–4 words ("The Levin Family"). |
| `title_alt` | | The title in a second script, shown above it. |
| `subtitle` | | The small line above the title ("Paternal line of …, research of May 2026"). |
| `intro` | | One or two sentences under the title. Markup allowed. |
| `root` | yes | The id of the starting person, drawn at the bottom. |
| `root_label` | | Label for generation 1. Use the person's first name: the page is shared, so "You" reads wrong to relatives. Default: "Start". |
| `gen_labels` | | Override any generation label: `{"5": "2× great-grandparents"}`. |
| `highlight` | | `"paternal"` (default), `"maternal"` or `"none"`: which line is drawn thick. |
| `highlight_label` | | The legend text for that line ("Levin surname line"). |
| `start` | | The id of the person selected when the page opens. Default: the first ancestor up the line who is not living. |
| `facts` | | Up to four headline facts: `[{"big": "7 generations", "text": "back to …"}]`. |
| `access_notes` | | Sentences added to the legend ("FamilySearch links need a free account."). |
| `sources` | | `{KEY: {url, title, kind, access}}`. See "Sources" below. |
| `people` | yes | `{id: person}`. See "People" below. |
| `questions` | | `[{"q": "…", "detail": "…"}]`: open questions, and the record that would answer each. |
| `searched` | | `[{"what": "…", "result": "…"}]`: searches already made without result. |
| `versions` | | `[{"v": 3, "date": "…", "notes": "…"}]`: the change log, shown newest first. |
| `footer` | | The footer line. |

## People

| Field | Meaning |
|---|---|
| `name` | Box label. Keep it short (about 20 characters). |
| `full` | The full name for the detail panel ("Yosef son of Shlomo Levin"). |
| `alt` | The name in another script or language (the Hebrew name on an English page, say), shown under the name in the tree box and in the details. |
| `years` | The box's years line ("c.1850–1912"). |
| `place` | The box's place line ("Odessa → Haifa"). |
| `when` | The detail panel's life line ("born 3 Mar 1922, Town X; died 1990"). |
| `status` | `ok` (Confirmed), `strong` or `lead`: the grade of the person's own records. Leave it out for living people. The page shows the lower of this and the weakest link below them, with a line saying why. |
| `father`, `mother` | Ids of the parents. They drive the whole layout, so never position boxes by hand. |
| `link` | `"uncertain"`: the link from this person up to their parents is not proven, and is drawn dashed. Everyone above it is shown at Strong at most. When only one parent's link is unproven, grade that parent by it instead (the mother Strong, say) and explain in their text. |
| `living` | `true`: dashed box, with no place and no siblings. Give a living person only `name`, an optional birth `years`, parents, and a one-line `text`. |
| `rel` | Override the computed relationship ("Great-grandmother"). |
| `text` | What is known, with markup (below). |
| `siblings` | `[{"name", "years", "text", "half": true, "possible": true}]`, shown behind the "+" button and, in the Extended view, as boxes beside the person (dashed when `possible`). |
| `siblings_note` | A note under the siblings list, or the text shown when there are none. |

## Names and dates

- **Box `name`**: the name the person used, with the surname. Use a woman's maiden surname when known ("Tova Weiss"), and put the married form in `full` ("Tova Rosen, née Weiss"). If only a first name is known, use it alone ("Feiga").
- **Unknown or approximate years**: "c.1890", "1890?" or "c.1850–?". For Holocaust victims, use the year if known, or "–1941/44".
- **Places**: the name used at the time ("Wilno"), with the modern name in `text` if it differs ("now Vilnius, Lithuania").

## Who is drawn

Only ancestors of `root` are drawn. When relatives married each other (cousins, say), a person is reached through two lines: keep one entry with one ID, and give both children that ID as their parent. The chart draws the person on each line, selecting any copy shows the same person, and the details say why they appear more than once. Each person's grade follows their best-proven line. Someone who is their own ancestor is an error. Spouses who are not ancestors (second wives, for example) belong in `text` or `siblings_note`.

## Sources

```json
"MAR1921": {"url": "https://…", "title": "Town X Jewish marriages 1921, no. 14 (image)",
            "kind": "Civil and religious registers", "access": "free account"}
```

Add `"file": "evidence/<name>"` when the user keeps copies and this record is saved in the research folder. The path is relative to `tree.json`, and the build fails if the file is missing. Citations still open `url`; the page names the saved files only when built with `--link-copies`, for a zip that includes the `evidence/` folder. A record that is not online can have `file` without `url`: the page then cites it as plain text, "not online; a copy is kept with the research".

For a private family bundle, an optional `scan_pages` array on a source shows reviewed transcriptions and the exact image regions they came from. For example (fictional):

```json
"MAR1921": {
  "url": "https://example.org/register/1921/marriages/14",
  "title": "Town X marriages, entry 14",
  "kind": "Civil and religious registers",
  "scan_pages": [{
    "locator": "Image 27 · printed page 12v · entry 14",
    "file": "evidence/excerpts/MAR1921-page.png",
    "transcription": "14. Yosef, son of Shlomo; [illegible] ...",
    "regions": [{
      "label": "Groom's father",
      "box": [0.24, 0.42, 0.31, 0.08],
      "transcription": "son of Shlomo"
    }]
  }]
}
```

Each page needs a nonempty `locator` and either `file` (a local PNG, JPEG or WebP within `evidence/`) or `transcription` (plain text, in the language actually read). A region needs a label and `box: [x, y, width, height]`: fractions of that **exact displayed image's** width and height, measured from its top-left, within 0–1. For example, a rectangle at pixel x=240, y=420, width=310, height=80 on a 1000×1000 image is `[0.24, 0.42, 0.31, 0.08]`. Region transcripts are optional; a region requires an image. Use the final orientation/crop when measuring. Keep the unedited original and relevant context separately. The builder validates coordinates and image paths, but cannot validate readings or attribution.

The normal build removes all `scan_pages` data, including text and file paths, from the generated HTML. Only `--link-copies` adds a Document excerpts section to Records & sources, with numbered regions highlighted on hover, focus or click. A transcript without an image still works; no image is fetched or OCR service called. Citations continue to open the online original. Ship the private HTML with its `evidence/` folder only to the explicitly intended audience; avoid scans/transcripts of living people, identity documents or restricted material. See [Recording evidence](recording-evidence.md).

Keys use letters, digits and `_`. `kind` groups the Sources section; good groups are:

- Civil and religious registers
- Government files
- Censuses
- Burial registers and graves
- Newspapers
- Testimony
- Books
- Compiled trees (leads only)

## Markup in text fields

| Write | Shows |
|---|---|
| `[statement](KEY)` or `[statement](https://…)` | The statement, as a link to its record. |
| `<<KEY1,KEY2>>` | "(also: title · title)", supporting links. |
| `{family}` | A "per family" chip: family memory that no record states. |
| a newline (`\n`) | A line break. |

Hebrew and Arabic runs are isolated automatically, so mixed-direction text displays correctly.

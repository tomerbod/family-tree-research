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
| `link` | `"uncertain"`: both parent links are unproven, drawn dashed, and hold everyone above at Strong at most. Prefer per-parent `claims` when only one side is weak. |
| `claims` | Optional structured assessments: `{claimId: {type, text, status, sources, parent?, locator?, family?}}`. `type` is `father`, `mother`, `identity`, `birth`, `death`, `marriage` or another short label. Parent claims must name the matching parent id. See "Claims" below. |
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

Only ancestors of `root` are drawn. A person reached through more than one line (cousin marriage / pedigree collapse) is valid: keep one canonical id and both parent edges. The chart repeats a visual placement for each path; selecting any of them opens the same person. A real cycle (someone is their own ancestor) is still an error. Spouses who are not ancestors (second wives, for example) belong in `text` or `siblings_note`.

`build_tree.py` writes a `placements` array into the page data. Each placement is one box on one path, with its generation, parent placement indexes, path grade and the weak link that caps it. People kept below their own grade also get `own_status` so the page can show both.

## Claims

Use `claims` when a narrative paragraph is not enough to grade a specific fact:

```json
"father_link": {
  "type": "father", "parent": "shlomo", "status": "ok",
  "text": "The 1921 marriage register names the groom's father as Shlomo.",
  "sources": ["MAR1921"], "locator": "image 14, entry 3"
}
```

- Confirmed (`ok`) needs a non-compiled source. Strong needs two independent sources (`origin` on a source, else its `url`, groups copies of the same record).
- A Lead may use `"family": true` with no sources.
- A `father` / `mother` claim sets that edge's grade for the weakest-link rule. Without one, `"link": "uncertain"` makes both edges Strong; otherwise both are treated as Confirmed for path capping.
- Narrative `[citations](KEY)` still belong in `text`. They never replace a structured claim's `sources` list.

## Sources

```json
"MAR1921": {"url": "https://…", "title": "Town X Jewish marriages 1921, no. 14 (image)",
            "kind": "Civil and religious registers", "access": "free account",
            "origin": "optional-stable-id-for-the-same-record",
            "file": "evidence/mar1921_townx.jpg"}
```

Keys use letters, digits and `_`. Optional `origin` marks two source keys that are copies of one record. Add `"file": "evidence/<name>"` when a copy of the record is saved next to `tree.json`; citation links then open the saved copy and the Sources list still cites `url` as the online original. The build fails if the file is missing. A record that is not online can have `file` without `url`. `kind` groups the Sources section; good groups are:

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

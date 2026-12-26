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
| `link` | `"uncertain"`: the legacy fallback for unproven links from this person to their parents; held at Strong at most. Prefer a per-parent claim when only one side is weak. |
| `claims` | Optional object keyed by a claim ID. Each claim has `type`, `text`, `status`, `sources`, and optionally `parent`, `locator`, `family`. See "Claims" below. |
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

## Claims (optional)

For key facts, make the conclusion and its evidence explicit instead of relying on a single general profile grade. Add an object to the **child's** person entry for a parent claim:

```json
"claims": {
  "father_link": {
    "type": "father", "parent": "shlomo", "status": "ok",
    "text": "The 1921 marriage register names the groom's father as Shlomo.",
    "sources": ["MAR1921"], "locator": "image 14, entry 3"
  }
}
```

- A claim ID uses letters, digits, `_` or `-`. `type` is `father`, `mother`, `identity`, `birth`, `death`, `marriage`, or another meaningful label. `text` explains exactly what the evidence establishes, with the usual markup if useful. `locator` is optional plain text.
- For `father` and `mother`, `parent` must match the existing parent ID; at most one claim per role. The explicit claim sets only that edge's grade, including when `link` is `"uncertain"`. Without a claim the legacy rule applies: Strong for `"uncertain"`, otherwise no cap from the edge itself. A shared dashed line between parents and child means at least one edge is uncertain; the panel identifies which. The person's own `status` and the best-supported line of descent still apply.
- `sources` lists source keys directly. A Lead with only family memory can set `"family": true` without sources. Confirmed needs at least one non-compiled record that actually states the claim; Strong needs at least two independent records. The validator checks these minimum structural requirements, not the content or truth of a record. For copies of the same record, use an identical `origin` string on each source; otherwise the URL (or source ID for an offline record) identifies records for the count. Review real independence yourself.
- A Confirmed `identity` claim can supply the citation for a Confirmed profile instead of an inline citation in `text`. Birth/death claims cannot substitute for identity or parent evidence. A claim's inline narrative does not substitute for its explicit `sources` list.
- Keep claims about living people in private research notes. Claims appear on the page in **What proves this** in both the tree details and Records & sources, including relevant assessed parent links along one best-supported line. An unassessed link means no explicit claim, not that the relationship is disproven. Existing trees need no migration. The `--plan` output remains about the links that actually hold people back and unknown parents.

## Sources

```json
"MAR1921": {"url": "https://…", "title": "Town X Jewish marriages 1921, no. 14 (image)",
            "kind": "Civil and religious registers", "access": "free account"}
```

Add `"file": "evidence/<name>"` when the user keeps copies and this record is saved in the research folder. The path is relative to `tree.json`, and the build fails if the file is missing. Citations still open `url`; the page names the saved files only when built with `--link-copies`, for a zip that includes the `evidence/` folder. A record that is not online can have `file` without `url`: the page then cites it as plain text, "not online; a copy is kept with the research".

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

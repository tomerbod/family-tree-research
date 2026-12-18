# Subagents: briefs, results, verification

Research one branch per subagent. Branches are independent (a father's surname line, a mother's line, one country's archives), so they run well in parallel, and each subagent's long tool output stays out of your context. Start them in one message. Three to six at a time is usually right; more than that and the browser and the sites' rate limits become the bottleneck.

## Brief template

Write each brief to `agents/<branch>/brief.md` and pass it as the prompt. Fill in every section. A subagent knows nothing that you don't tell it.

```markdown
# Branch: <surname line or region>

## Goal
Find records that prove or disprove these links, and push the line back as far as records allow:
- <Person A> (b. c.1890, Town X) → parents? The family says <names> {family}.
- <Person B> ...
Most important first: <the single most valuable question>.
For each, the record that would settle it, and where such records are held: <...>.

## Climbing
When a record from the time proves a parent, carry on to that parent's parents in the same way, as long as time allows.
Climb only from a person you would grade Confirmed or Strong. A Lead gets one pass (a sweep of the likely sources)
aimed at confirming it; if that fails, stop there. Where the line splits, follow <the surname line>, and list the other parent in `frontier`.
Each finding says which earlier finding it builds on (`based_on`), so that a wrong step can be traced up the line.
Stop when the records run out (say which registers start when), when the evidence drops to a Lead with nothing left
to try, or after two passes that find nothing new while every likely source has been searched or listed as blocked.
Write the reason into `stopped_because`.

## What we already know (with sources)
- <fact> — <url>
- Name forms to search: <Hebrew>, <the forms used where they lived: Yiddish, Russian, Polish or Lithuanian; or French, Arabic, Italian or Spanish>, <married/maiden>.
- Towns: <town> (also <variants>), district <...>, country by period <...>.

## Already searched, nothing found (don't repeat)
- <register, years, result>

## Where to look, in this order
1. <source> — <what to search there>
2. ...
(see <skill>/references/sources.md for how to cite each site)

## Rules
- Read only. Never log in or out, buy anything, start trials, send messages, change settings or edit any tree.
- Use only tabs you open yourself (<skill>/scripts/browser_tab.mjs, CDP_PORT=<port>). Close them when done.
  Never touch the user's other tabs.
- CAPTCHA or bot check: don't try to solve it. Leave the tab open, append it to <research folder>/NEEDS_TICK.txt,
  and move on to another source.
- Living people: archival and published records only; no current addresses, phone numbers or ID numbers.
- Don't guess. Quote the record's exact words. A same-named person is a lead until the age, place and family fit.
- Keep source notes keyed to the proposed source IDs, with exact locators, the layer actually read and the person's role in the record. Preserve the context of excerpts and state the actual pages/results examined in negative searches; see <skill>/references/recording-evidence.md.
- Save a copy of each record you cite in <research folder>/evidence/ (the image at full resolution, otherwise a PDF
  or screenshot of the page), without asking, and give its path in `file`.
- Be gentle with sites: one search at a time, short pauses between searches.
- Stop after about <N> minutes, or earlier if you hit diminishing returns.

## Output
Write <research folder>/agents/<branch>/results.json in the format below, then reply with a 5-line summary.
```

## results.json

```json
{
  "branch": "maternal-line",
  "findings": [
    {
      "id": "f1",
      "based_on": null,
      "person": "yosef",
      "claim": "Married Lea, daughter of Moshe, 14 May 1921, Town X",
      "quote": "Josef Example, 31 ... Lea, Tochter des Moses ...",
      "url": "https://… (image page if possible)",
      "source_title": "Town X Jewish marriages 1921, no. 14 (image)",
      "kind": "register | government file | burial | headstone | newspaper | testimony | book | compiled tree",
      "image_seen": true,
      "file": "evidence/<site>-<record>-<year>_<Name>_<Place>.jpg (saved copy, or null and why)",
      "confidence": "certain | probable | possible",
      "why": "Ages and town match the 1897 census household"
    }
  ],
  "new_people": [
    {"suggested_id": "moshe", "name": "Moshe", "relation": "father of lea", "evidence": "same record as above"}
  ],
  "conflicts": ["The family says born 1890; the census implies 1889/1890; the headstone says 1888"],
  "searched_not_found": [{"what": "Town X births 1888–1892", "where": "FamilySearch catalog", "result": "not filmed"}],
  "leads": ["A 1938 newspaper notice may mention the family; access blocked by a CAPTCHA, see NEEDS_TICK"],
  "needs_user": ["CAPTCHA in tab <id> on <site>", "Record behind MyHeritage paywall: <url>"],
  "frontier": [
    {"person": "moshe", "grade": "strong", "next": "his parents: Town X births 1860–1866; his 1930 death record should name them"}
  ],
  "stopped_because": "Town X Jewish registers start in 1826; nothing earlier survives"
}
```

## When results come back

1. Read `results.json`. Open every finding that would change a grade, and check it yourself, starting with the findings nearest the starting person. If one fails, drop every finding `based_on` it: a climb built on a misread record is wrong all the way up. Subagents misread scripts and handwriting, merge namesakes, and are overconfident. In practice, a "certain" claim often turns out to be the same name with a different wife.
2. Merge the verified findings into `tree.json`, with each finding's `file` on its source. Write unverified findings into `research-log.md` as leads.
3. Add each subagent's `searched_not_found` to `tree.json` → `searched`, its `needs_user` items to your report, and its `stopped_because` to the round's entry in `research-log.md`, with the open question in `questions`.
4. Climb on. Each `frontier` person you have verified as Strong or Confirmed is the start of the next branch: their parents. Continue the same subagent when it is the same line (with SendMessage, if you have it), or brief a new one. A Lead in `frontier` gets one confirming round first. Keep to 3–6 subagents at a time, the reviewer included, the user's main line first, and list the branches still waiting in `research-log.md`.
5. Run `build_tree.py --plan`, review (the reviewer brief below), then build, check and publish a new version, and tell the user what changed.
6. Send follow-up subagents for the leads worth chasing. Continue a finished subagent rather than starting from zero when the follow-up is in the same branch.

## Reviewer brief

Use this before each version that raises a grade or adds a person (SKILL.md, step 7): for the people added or raised since the last review, and for the whole tree before the final report. Give it to a fresh subagent that took no part in the research. Its job is to disprove the tree, not to agree with it.

```markdown
# Review: <family> tree, version <N>

You are reviewing a family tree before it is published. Find what is wrong or overstated. Assume nothing is right
until a record shows it.

Read <research folder>/tree.json, and <skill>/references/evidence.md sections 1, 2, 4, 5 and 6.
Check <these people: ids> (or: everyone in the tree). Then:

1. Every person graded "ok" (Confirmed): open the records cited in their text. Check that a record from their own
   time states the link that puts them in the tree: that they are the child of the parents above them, or that two
   differently named people are one person. Quote the words that state it. A headstone that names only the father
   confirms the father, not the mother. A book written later, a compiled tree, or several sources that agree without
   any one stating the link is Strong, not Confirmed. A conflicting record that the text doesn't explain also makes
   the link Strong.
2. Every person graded "strong": check that the agreeing sources are independent (trees copying each other, or a
   book that relies on such a tree, count once) and that nothing in the cited records contradicts them.
3. Namesakes: for every person, check that age, place, spouse and children fit across every record cited for them.
4. Text: every claim is a link, a {family} tag or a stated deduction; conflicts between records are stated; living
   people have only a name, at most a birth year and a one-line text, with no addresses, ID numbers or scans.
5. Links: each citation opens the record itself, not a search page. Check the source note's exact locator, the
   source layer actually read, the person's role and the headings/context of any excerpt. A successful HTTP
   response alone does not verify the claim. List wrong destinations and overstated citations.

Rules:
- Read only. Never log in or out, buy anything, start trials, send messages, change settings or edit any tree.
  Don't edit tree.json.
- Use only tabs you open yourself (<skill>/scripts/browser_tab.mjs, CDP_PORT=<port>). Close them when done.
- CAPTCHA or bot check: don't solve it. Leave the tab open, append it to <research folder>/NEEDS_TICK.txt, move on.
- Be gentle with sites: one request at a time, short pauses. If a site blocks you, stop using it and say so.
- Stop after about <N> minutes.

Output: <research folder>/agents/review/review-v<N>.json in the format below, then a 5-line summary: how many people
you checked, how many findings, and the most serious one.
```

### review-vN.json

```json
{
  "version": 7,
  "checked": {"confirmed": 14, "strong": 9, "lead": 6},
  "findings": [
    {
      "person": "yosef",
      "kind": "grade | conflict | namesake | text | link | privacy",
      "severity": "high | medium | low",
      "problem": "Graded Strong on a Geni profile and a MyHeritage tree, but both copy the same 1990s family tree: one source, so a Lead",
      "evidence": "Both profiles cite “Example family tree, 1994” and repeat its typo “Shlomo Exampel”",
      "url": "https://…",
      "suggest": "Grade Lead until an independent record names his parents"
    }
  ],
  "ok_checked": ["lea: the 1921 marriage register states “Lea, daughter of Moshe” (url)"]
}
```

Treat the findings like any subagent's: open the record, decide, then change the grade or the text. Say in the version's change log what the review changed.

## Brief for inventorying a relative's earlier research

Use this when the user says a relative (often a late parent or grandparent) researched the family. Their mailbox or files are personal, so the pass is read-only and narrowly scoped. Get the user's explicit go-ahead for each mailbox or drive.

```markdown
Find and list the material about <relative>'s family-history research in <mailbox or drive>. Only list it:
don't download, repair or analyse anything yet.

Search, in every language the family used, with spelling variants:
- the surnames: <list, in every script>; first names of the key ancestors: <list>; the towns: <list, with variants>;
- words for genealogy: family tree, roots, genealogy, <the same words in the family's languages>;
- site names: MyHeritage, Geni, JewishGen, FamilySearch, Ancestry, Yad Vashem, archives;
- attachments (PDF, Word, images) with the names above; links to personal sites, Drive, Dropbox, WordPress, Wix;
- everything from or to <relative>'s own addresses (list each address you find).

Rules: read only. Don't send, reply, draft, label, archive, delete or mark as read. Open only threads that look
relevant, and don't summarise unrelated personal mail. Never copy passwords or login emails into your notes.

Output, one entry per thread, newest first: dates, subject, participants (names only), why it is relevant and
which branch, attachments (name, type, size), links, and the thread ID. Group the entries into: their own research;
genealogy services and archives; other family correspondence; unsure. End with: the sites they made (URLs), the main
files they produced, and anything that looks damaged or missing.
```

After the inventory, recover dead sites with `scripts/wayback_dump.py`. Extract the text of their PDFs into `docs/`, and compare their findings with `tree.json` (see "What's new in it?" in SKILL.md).

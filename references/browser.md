# Working in the user's browser

Many genealogy sites need a login, block plain scripts, or show bot checks. The way through is the user's own browser, logged in by the user, with you working in tabs you open yourself.

## Pick the browser tool

1. **A browser tool built into your environment**, such as Claude in Chrome or the desktop app's built-in browser. Use it if you have one: it is the simplest, and the user can watch.
2. **Chrome with remote debugging**, driven by `scripts/browser_tab.mjs` and `scripts/nli_press.mjs`. Use this for scripted searches and for subagents working in parallel, since each one opens its own tabs.

To set up option 2, ask the user to start a separate Chrome profile with a debugging port, then log in to the genealogy sites in that window:

```bash
# macOS
open -na "Google Chrome" --args --remote-debugging-port=9222 --user-data-dir="$HOME/.chrome-genealogy"
# Linux
google-chrome --remote-debugging-port=9222 --user-data-dir="$HOME/.chrome-genealogy" &
# Windows (PowerShell)
& "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="$env:USERPROFILE\chrome-genealogy"
```

Recent Chrome versions refuse a debugging port on the everyday profile, which is why a separate `--user-data-dir` is used. Logins there persist between sessions.

Tell the user, once, that while this window runs, programs on their computer can control it. They should use it only for genealogy sites and close it when the research is done. If they pick a port other than 9222, set `CDP_PORT`.

Check that it works: `node scripts/browser_tab.mjs list`.

## Rules, and why

- **Your own tabs only.** Open a new tab for each task and close it afterwards. The user's tabs may hold their email or bank.
- **The user logs in.** Never type a password. If one appears in the chat, don't write it to files, briefs or logs. The user can change it later; your files may last longer than they expect.
- **CAPTCHAs and bot checks are for the human.** Don't solve, bypass or farm them out. `browser_tab.mjs read` detects common ones and logs the tab to `NEEDS_TICK.txt`. Tell the user which tabs need a tick, keep working on other sources, and come back afterwards.
- **Blocked is not "not found".** Some sites refuse scripted browsers or extensions, and some search forms are simply broken. Don't count those as searched. Log each one in `NEEDS_TICK.txt` with the exact query (names in every spelling, years, place), so the user can run it by hand, and record "not searched (blocked)" in `searched` until they do.
- **No side effects.** No purchases, trials, messages to other members, tree edits, profile changes or "add to my tree" clicks. Ask the user if a record is paywalled or needs a message to a tree owner.
- **Be gentle.** Run one query at a time per site, and keep a few subagents rather than many. Geni and Google Books in particular start showing CAPTCHAs after bursts of searches.

## What worked where

Seen in November and December 2026. Blocks change, and depend on the network as well as the browser, so treat this as where to start, not as a rule. "Script" means a plain request such as `curl`. "Built-in" is a browser inside the desktop app. "User's Chrome" is Claude in Chrome, in the user's own browser. A dash means not tried.

| Site | Script | Built-in | User's Chrome |
|---|---|---|---|
| NLI newspapers | refused | bot check | works once the user has opened the site and the check has cleared |
| BillionGraves | refused | bot check keeps returning | works; the check cleared by itself |
| Find a Grave | refused | works at times, bot check at others | - |
| JewishGen, JRI-Poland search | pages load; results need the login | bot check keeps returning | works, with the user logged in |
| Geni, MyHeritage | front page only | bot check | bot check at times, for the user to tick |
| FamilySearch | refused | - | works, with the user logged in |
| Raduraksti (Latvia) | front page only | - | works, with the user logged in |
| Findmypast | refused | - | works, with the user logged in |
| HebrewBooks | refused | - | works |
| Gravez | refused | works | - |
| szukajwarchiwach.gov.pl | refused | refused | works on some networks, refused on others |
| The Gazette | works at times | refused | refused; the user can still open it by hand |
| Israel State Archives | refused | catalog.archives.gov.il refused | try the collections search on www.archives.gov.il |
| NYC Historical Vital Records, JDC Archives | refused | - | - |
| Arolsen Archives | front page only | search came back empty | did not load |
| Warsaw Jewish cemetery | pages load | search form fails | search form fails |
| Tidhar, kadishaj.com, Mount of Olives, FreeBMD, Geneteka, JCR-UK | works | - | - |

How to use it:

1. Start with the simplest route that works. Where a script is refused, use a browser.
2. If the built-in browser meets a bot check that keeps returning, move to Claude in Chrome. Don't keep retrying.
3. If Chrome is stopped too, ask the user to open the site there and pass the check. Then carry on in your own tab.
4. If it is refused outright, or a form is broken, the user searches by hand. Give them the address, the exact spellings, years and place, and what to send back: a screenshot, or the saved page or image. Log it in `NEEDS_TICK.txt`.

A refusal is the site's decision: don't disguise a script as a browser or change networks to get around it. An empty page or "no results" can also be a silent block, so test with a common name before writing "not found". When a site behaves differently from this table, update it.

## Useful techniques

- **Use the site's own data endpoints from inside the tab.** Many sites load search results as JSON or XML. Running `fetch()` inside your tab with `browser_tab.mjs eval` sends the user's cookies and passes the bot check. `nli_press.mjs` does this for the National Library of Israel.
- **Read the text, not screenshots**, wherever you can. Use screenshots for handwriting and images, and zoom in on the relevant entry.
- **Write down the exact record URL** while the record is open. Finding it again later costs far more.

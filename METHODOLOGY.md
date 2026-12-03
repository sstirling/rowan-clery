# Methodology

How this archive is built, what it can and cannot support, and what is wrong with the
source data. Read this before publishing anything derived from the archive.

## What the source is

Rowan University publishes its Clery Act daily crime log as monthly Google Sheets in a
public Google Drive folder, linked from
[sites.rowan.edu/publicsafety/clery/crimeandfire](https://sites.rowan.edu/publicsafety/clery/crimeandfire/):

<https://drive.google.com/drive/folders/1nYFW4qkOa-r9tCHyB5-lI1qin7giAD4p>

Each sheet has one tab, "Crime Log", a title banner row, a header row, then one row per
incident across eight columns: Case Number, Date/Time Reported, Date/Time Occurred,
Nature, Incident Narrative, Campus, Location, Disposition.

## Why an independent archive exists

**The folder is a rolling window, not an archive.** Rowan's
[annual security report](https://sites.rowan.edu/publicsafety/_docs/annual_security_report.pdf)
(p. 96) states that logs "for the most recent 90-day period are available for public
inspection online," with older logs available on request. When this archive began on
2026-10-01 the folder held only June through September 2026. Everything earlier was
already gone from the web.

**The source also changes under you.** At first capture, 18 of 186 rows carried inline
"Disposition updated" or "Nature updated" markers. One read:

> Domestic Violence; Simple Assault; False Imprisonment; Nature updated; Aggravated Assault-Strangulation

The sheet records *that* an entry was amended, but never *when*, or what it said before.
This archive captures both.

### The regulatory backdrop

Useful context for reporting, but note carefully which guidance is current.

- **The log itself.** 34 CFR 668.46(f)(1) requires institutions with a campus police or
  security department to maintain a daily crime log recording "by the date the crime was
  reported" the "nature, date, time, and general location of each crime" and "the
  disposition of the complaint, if known."
  ([eCFR](https://www.ecfr.gov/current/title-34/section-668.46))
- **Updates are required.** 668.46(f)(2) requires an entry "or an addition to an entry"
  within two business days. The statute is more explicit: 20 U.S.C. 1092(f)(4)(B)(ii)
  requires new information to be recorded "not later than two business days after the
  information becomes available."
  ([Cornell LII](https://www.law.cornell.edu/uscode/text/20/1092))
- **Required fields, in current post-2020 guidance.** Electronic Announcement
  [GENERAL-24-78](https://fsapartners.ed.gov/knowledge-center/library/electronic-announcements/2024-06-26/reminder-institution-responsibilities-under-clery-act)
  (June 26, 2024): "Log entries must include the offense type, date/time reported,
  date/time of the occurrence, general location, and the current disposition of the
  matter."
- **Deletion. Read this caveat carefully.** The instruction not to delete entries appears
  only in the Department of Education's *2016 Handbook for Campus Safety and Security
  Reporting*, which ED **rescinded on Oct. 9, 2020** and now stamps "Maintained for
  Historical Purposes Only." It said, at p. 5-6: "Do not delete an entry once it's been
  made; update the disposition instead," and at p. 3-54, on unfounded reports: "You may
  not delete the report from the crime log."
  ([2016 handbook](https://files.eric.ed.gov/fulltext/ED575475.pdf) ·
  [rescission notice](https://fsapartners.ed.gov/knowledge-center/library/electronic-announcements/2020-10-09/rescission-and-replacement-2016-handbook-campus-safety-and-security-reporting-updated-jan-19-2021))

  **Do not describe this as a current requirement.** The replacement guidance says
  nothing about deletion, retention, or updating dispositions. ED does still enforce the
  substance — its March 2024 Liberty University final program review determination
  faulted the university for failing to update log dispositions — but if you intend to
  write that deleting entries violates a rule, put the question to ED at Clery@ed.gov
  first and get it on the record.
- **Retention.** 34 CFR 668.46(f) contains **no retention period**. The widely cited
  "seven years" is ED's stated enforcement position, derived from keeping supporting
  records three years past the last annual security report that uses them. Attribute it
  to ED guidance, not to the regulation.
- **The law was renamed.** The Stop Campus Hazing Act (Pub. L. 118-173, Dec. 23, 2024)
  renamed the Clery Act the "Jeanne Clery Campus Safety Act." That is why Rowan's 2026
  report uses that title.

## What this page publishes

The page covers only the log as Rowan publishes it now: Google Sheets, from June 2026.

The pre-2026 record described in the next section is **archived but not shown**. Its
coverage is too uneven to present: 2021-22 holds twelve captured months, 2023-24 holds
one, and 2018-2020 and April-May 2026 were never captured. Any chart placing those side by
side implies a comparison the data cannot support.

The data is retained in full, under version control, because deleting an archive to tidy a
chart would defeat the point of keeping one. It is documented below so that anyone working
from it knows exactly what it is and is not.

## The pre-2026 backfill (archived, not published)

Rowan published the log through a PHP app at
`sites.rowan.edu/publicsafety/clery/crimeandfire/cleryapp/index.php?month=YYYY-MM` until
roughly March 2026. That app now returns an empty CMS shell for every month, so its last
decade survives only as Internet Archive captures.

84 captures across 40 months were harvested and cached under `data/raw/_wayback/`, then
replayed in capture order so the ordinary merge logic treats each as a dated observation.
That recovers **2,167 incidents and 48 substantive amendments** — 38 disposition changes,
6 offense reclassifications and 4 occurrence-time corrections — none of which Rowan
published a record of.

A further **67 edits were cosmetic**: the source reformats dates without changing them
(`02/13/22` to `02/13/2022`, including inside occurrence ranges). These are recorded in the
changelog, flagged `cosmetic`, and kept out of the change feed, where they would otherwise
outnumber and bury the amendments worth reading.

### What the captures prove, and what they do not

- **Rowan does not retroactively delete from closed months.** February 2021 was compared
  across captures in 2021, 2023 and 2025: 40 incidents, nothing added, nothing removed,
  nothing amended. Every apparent disappearance investigated turned out to be a corrected
  case number or a reformatted date. That is a useful documented baseline — it is what
  would make a future deletion significant rather than ambiguous.
- **Rowan does amend dispositions after publishing.** In September 2022, four changed
  between captures, including one that became **"Unfounded; Closed; Referred to Dean of
  Students"** and one where "Two subjects issued trespass warnings" became "Three".
- **Changes cannot be dated precisely.** Captures are irregular and often years apart, so
  the honest claim is usually "changed between capture A and capture B", not a date.
- **Coverage is uneven.** All of 2018-2020 and 2021-01 are absent. So are **April and May
  2026** — the handover between the two systems — which no capture covers and which are
  not recoverable from the web.

### Identity under source edits

The uid assumes the case number and reported date are never revised. That assumption was
written for the legacy era, where two distinct problems appeared — and it turned out to be
wrong about the live feed too, which is documented under
[Identity amendments in the live feed](#identity-amendments-in-the-live-feed) below.

1. **Cosmetic reformats.** In February 2022, 34 of 59 rows changed from `02/13/22 2:23` to
   `02/13/2022 2:23` with no other field touched anywhere in the month. Hashing the raw
   string forked one incident into two identities, so the uid now hashes a **canonicalized**
   timestamp. The reformats are still recorded in the changelog, marked `cosmetic` so they
   do not bury real amendments.
2. **Genuine identity amendments.** Four incidents were re-published with a fuller
   identity (`22-030093` to `22-030093/CSA on-line report`; a reported time added). These
   are linked by a reconciliation pass: the earlier row is kept in full, marked
   `superseded`, pointing at the row that replaced it.

A wider auto-merge rule — grouping on month, reported minute, nature and location — was
tested and **rejected**. It collapsed pairs like `GPD 25-034057` and `GPD 25-034052`, two
distinct Glassboro PD summonses issued in the same minute at the same spot. Merging those
would destroy records, which is a worse error than leaving a duplicate visible. Six
suspicious pairs are therefore **flagged for human review, never merged**.

### Legacy vocabulary

The pre-2026 `Nature` field has 622 distinct tokens against the 2026 format's 64, because
cells bundled the offense with its object and with non-crime police activity. The category
map gained three roles beyond `offense`:

- `object` — what was taken or damaged ("Bicycle", "Exit sign"). Real data, and how you
  would count bicycle thefts, but not an offense.
- `activity` — non-crime police activity ("Dispute" ×200, "Motor Vehicle Stop" ×118).
  Counting these as crimes would badly inflate the legacy era against the 2026 data.
- `channel` — the medium ("Cyber", "Texts", "via email").

Unknown tokens in the backfill are recorded as `unclassified` rather than failing the
build; the live 2026 feed stays strict. Every one of the 2,353 incidents carries an offense
category or is classed as non-crime activity.

## How the archive works

Three layers. Each is immutable with respect to the one below it, and the raw layer is
never rewritten.

### Layer 1 — raw capture

`data/raw/<file_id>/<date>.csv`, with a `.headers.json` sidecar recording the HTTP
status, content type, content disposition, byte length, sha256 and fetch time.

CSV, not XLSX, for two reasons. CSV exports are byte-stable across repeated identical
requests, so hashing detects real change; XLSX re-exports differ byte-for-byte even when
nothing changed. And CSV is text, so a removed row appears as a readable diff in GitHub —
a diff you can show someone is the point.

A new snapshot is written only when the content hash changes, so an unchanged month costs
nothing per day. `data/raw/_runs/<date>.json` records every run regardless, which is both
the proof that a check happened on a given date and what keeps GitHub from disabling the
schedule for inactivity.

### Layer 2 — the canonical archive

`data/archive/incidents.csv`. **Rows are never deleted or overwritten.**
`data/archive/changelog.jsonl` appends one event per observed change.

#### Identity

```
incident_uid = sha1(normalized_case_number | raw Date/Time Reported)[:16]
```

Chosen for **immutability**, not merely uniqueness:

- Case Number alone is not unique. `RUPD 26-026280` appears twice in the August sheet.
- `Date/Time Reported` is a clerical fact that has not been observed to change, and it
  parses for 100% of rows. Together these give 186 distinct ids for 186 rows.
- **Excluded:** Nature, Disposition, Narrative, Location — the fields Rowan actually
  amends. Keying on them would log every amendment as a deletion plus an unrelated
  insertion, destroying the audit trail.
- **Excluded:** `Date/Time Occurred`, which does get refined from "Unk." to a real time.
- **Excluded: the source file id.** If Rowan deletes a monthly sheet and re-uploads it,
  the file id changes. A file-scoped key would report every row in that month as withdrawn
  and an equal number as new — a fabricated mass deletion. File-independent identity
  records that correctly as a relocation.
- **Excluded: row position.** Any ordinal recomputed from the current snapshot is
  positional. If the first of a duplicate pair were deleted, the second's ordinal would
  shift, inventing an amendment and hiding the real deletion.

Once written, a uid is immutable for the life of the project.

#### Identity amendments in the live feed

The uid is derived from the case-number cell, and Rowan edits that cell. Almost always it
appends a Campus Security Authority reference once a CSA report is matched to a police
case — `RUPD 26-032705` becomes `RUPD 26-032705/ CSA 87668` — and sometimes a second RUPD
number lands mid-string: `RUPD 26-034005/ CSA 88071` becomes
`RUPD 26-034005, 26-034174/ CSA 88071`.

Every such edit changes the uid, so the archive sees one incident as a deleted row plus a
new row. Left unhandled this did real damage, found on 2026-10-25:

- Two incidents walked the three-run confirmation ladder and were published as
  `withdrawn` — the archive claiming Rowan removed records it never removed. One was a
  sexual assault report. A withdrawal is the most consequential thing this archive says,
  and both claims were false.
- A third was counted twice, inflating the Theft count and every total containing it.
- Three absences in one run crossed the shrink guard, quarantining the October sheet on
  every subsequent run.

**The rule.** Two rows are one incident when they share a source file, month and raw
`Date/Time Reported`, agree on `Date/Time Occurred`, `Nature`, `Campus` and `Location`,
and one names a strict **superset** of the other's numeric references, where a reference
is any `NN-NNNNNN` case core or bare `NNNN`–`NNNNNN` report id. The older row is then
marked `superseded` with `superseded_by` pointing at its replacement. Nothing is deleted:
it keeps its own case number, dates and narrative, so the old number still resolves, and
the page shows it tagged "Replaced by a corrected record".

Matching is on the reference **set**, not a string prefix. A prefix test — which is what
the legacy reconciliation uses — catches the appended-CSA case but misses the one where
the new reference lands mid-string, and the log writes the same pair in either order
(`CSA 12345/ RUPD 26-012345`). Validated against the archive, the rule links exactly the
three real forks with zero false positives, and correctly leaves alone the nine other
same-timestamp groups — Glassboro PD batch entries, up to 15 distinct cases filed under one
transcription timestamp, whose six-digit cores never nest.

**Limits.** The references have to nest. If Rowan *replaces* a case number outright the
sets will not overlap, the rule will not link it, and the row is flagged
`possible_duplicate_identity` for review rather than guessed at — the same choice as the
rejected auto-merge above, and for the same reason. Two candidate replacements likewise
links nothing. A superseded row that reappears under its own case number means both are
genuinely published and the link was wrong; it is flagged rather than silently restored.

A superseded row is excluded from every published count and chart, because it is the same
incident as the row that replaced it. It remains in `incidents.json`, in the table, in the
status filter and in the change feed as a `superseded_identity` event.

#### Statuses

| Status | Meaning |
|---|---|
| `active` | Present in the most recent successful fetch |
| `missing` | Absent from 1–2 successful fetches; not yet confirmed |
| `withdrawn` | Absent from 3+ successful fetches on distinct days, from a sheet that still exists |
| `source_removed` | Its entire monthly sheet is gone from Drive |
| `superseded` | Republished by Rowan under an amended case number; replaced, not removed |

`withdrawn` and `source_removed` are kept distinct: one row quietly dropped from a live
sheet is a different event from a whole month disappearing. In both cases every field is
preserved and remains readable.

**A file id can change which month it holds.** On 2026-11-02 the Drive file that had held
"July 2026 Daily Crime Log" since the archive began was renamed to "November 2026 Daily
Crime Log", its 23 July rows deleted and its banner row rewritten. Rowan reused the
container rather than publishing a new file, so one id now covers two months. The folder
listing showed four files and no separate July sheet.

July's 23 rows are `source_removed`, the same status June's 14 carry, and the changelog
records `removal_mechanism: file_repurposed_for_november_2026` on each so the two kinds of
loss stay distinguishable: June's sheet was locked behind HTTP 401, July's was overwritten
in place. **Thirty-seven rows of the 2026 live-era log now exist only in this archive.**

Row-level provenance survives the reuse because `parse.source_month()` reads each sheet's
banner rather than its file name, so rows captured before and after carry the right month.
Two interlocks did not survive it unaided, and both were changed:

- `_absent()` exempts `withdrawn` and `superseded` rows as absent by definition. A
  `source_removed` row belongs in that list and was not in it. Before the reuse the gap
  was unreachable — a removed file is one that stops fetching — but a reused id fetches
  perfectly well, so the ladder would have relabelled all 23 preserved rows `missing` and
  then `withdrawn`, publishing the claim that Rowan withdrew 23 records one at a time.
- The shrink guard scored a fetch against every prior row sharing the file id, so 23 July
  rows against a handful of November ones read as a catastrophic shrink: 0% retention,
  quarantined on every run, and because a reappearance resets the absence ladder it never
  cleared on its own. It is now scoped to the month the file currently banners, so rows
  from a month the file has stopped holding are out of the denominator from the first run.

**The pipeline retires a replaced month itself.** This was first fixed by hand, with
`scripts/retire_repurposed_july.py`, and the fix was lost twice: once in an uncommitted
working tree, and once to a merge that resolved `data/archive/incidents.csv` in favour of
CI's own regeneration of it. A correction that exists only as a committed data file cannot
survive a pipeline that rewrites that file twice a day. So the rule is computed, not
stored:

- Each run compares the month a file banners against the months its archived rows carry.
- A mismatch advances a per-file counter in the manifest. Two consecutive runs confirm it
  (`MONTH_CHANGE_CONFIRMATIONS`), because a banner is a cell Rowan types by hand and a typo
  corrected the next day should cost nothing. The counter resets if the banner goes back.
- On confirmation the old month's rows become `source_removed` with
  `removal_mechanism: file_repurposed`. Every field is preserved; only `status` and
  `missing_since` change.
- Until it confirms, those rows are held: not verified, not absent. The file has stopped
  speaking to them, so the archive records no observation either way.
- The corpus brake stays **armed** for this transition, unlike for a file-removal
  retirement. That one has already cleared a three-run absence ladder; this one rests on a
  single parsed line. July's 23 rows are under 1% of the corpus and pass. A reuse large
  enough to trip the brake stops the run instead of applying unattended.

Because every run recomputes it from the banner, losing the change to a merge costs at
most two runs rather than requiring the correction to be made again by hand.

**A case number can be replaced, not just appended.** The usual amendment adds a
reference — `RUPD 26-034005` becomes `RUPD 26-034005/ CSA 88071` — and the matcher linked
those by requiring the new cell to name a superset of the old one's references. On
2026-11-06 Rowan did something else: it had logged two November incidents under
`GEN 88955`, an 11:27 rape report and a 15:15 fondling report, and corrected the second to
`GEN 88975`. `{88955}` and `{88975}` do not overlap, so nothing could match, and the old
row was walking the confirmation ladder toward `withdrawn` — which would have published
the claim that Rowan pulled a sexual assault record from a sheet it still publishes.

A swapped reference is now accepted, but held to a higher standard than an appended one,
because nesting is evidence in itself and a swap carries none:

- **Appended** (the new set is a strict superset): linked on the existing terms — same
  file, same raw `Date/Time Reported`, agreement on every `IDENTITY_CORROBORANTS` field,
  exactly one candidate.
- **Swapped** (the sets differ without nesting): all of the above, **and** the exchange
  must be one-for-one in its bucket — exactly one row gone, exactly one row the archive
  had never seen. Rowan enters Glassboro PD cases in batches of up to 15 under a single
  transcription timestamp, and those share a reported time while being wholly distinct
  incidents. Many-for-many links nothing.
- A strict **subset** is never accepted. That is a reference being dropped, and a
  shortened case number is the shape most likely to collide with a different incident.

Run against the full archive and the live feed, this links exactly one pair and sends
nothing to review.

#### Safety interlocks

The archive's integrity rests on never mistaking a fetch failure for a deletion.

- A row moves toward `withdrawn` **only** when its file was fetched successfully,
  validated, and the row was genuinely absent. Absence of a file is never evidence of
  absence of its rows.
- Fetches must return HTTP 200 **and** `text/csv` — Google serves sign-in walls and quota
  pages with status 200 and an HTML body. Without this gate, losing access would parse as
  a file with zero rows.
- Every CSV fetch checks the tab name in the `Content-Disposition` header. A tab added
  ahead of the crime log would otherwise silently change what is being archived while
  still returning valid CSV. A conclusive tab census runs on change and weekly.
- File ids are pinned in `config/known_files.json` and fetched directly every run. The
  known set can grow from a folder listing but can never shrink because of one.
- A file losing more than 2 rows **or** more than 10% of its rows is **quarantined**: its
  raw snapshot is still written, the file becomes **absence-blind** — new and amended rows
  are still merged, but nothing it fails to mention is treated as missing — and the run
  exits non-zero for a human. Additions are never destructive; only inferred absence is,
  and discarding a quarantined file's observations outright once cost 9 December 2021
  incidents. Rows whose absence is already explained, currently the stale half of an
  identity amendment, are discounted before the thresholds are applied: this guard is for
  unexplained loss.
- If every file fails, the run aborts without diffing.
- The merged archive is assembled in memory and checked — no uid lost, no shrink, no
  rewritten identity or first-seen date — before anything is written.

### Layer 3 — derived

Regenerated from the archive every run; delete `data/processed/` and it rebuilds
identically.

- **Offenses** are mapped token-by-token via `config/category_map.csv` — 294 distinct
  tokens across both publication eras, resolving to 44 canonical categories as of
  2026-12-03. Expect both figures to climb: Rowan types these cells by hand, so new
  wordings arrive about monthly. An unmapped token **fails the build** rather than
  falling into a silent "Other" bucket. Dispositions work the same way through
  `config/disposition_map.csv` (131 tokens → 31 outcome flags).
- **Token lookup ignores capitalisation and spacing.** Rowan types these cells by hand,
  so the same offense arrives as `Improper Behavior` one month and `Improper behavior`
  the next. Tokens are folded (whitespace collapsed, lowercased, trailing period
  dropped) before lookup, in both maps. Without this, every new spelling of an
  already-mapped offense was a fatal build error: the scheduled run died on 8 October
  2026 for exactly that reason. The archive still stores the source's own spelling —
  only the lookup folds.
  Two spellings that fold together but map to **different** categories are themselves a
  fatal error, since that would make an incident's category depend on how the source
  happened to capitalise it. This caught a real contradiction in the map
  (`Lewd act` → Sex offense against `Lewd Act` → Lewdness); see below.
- **`Nature updated` is an audit marker, not an offense.** Tokens before it are superseded
  by those after. "Theft; Nature updated; Motor Vehicle Theft" is a motor vehicle theft;
  counting it as a theft would report the classification RUPD withdrew. The superseded
  value is retained and shown as a reclassification.
- **Dispositions** become a set of boolean flags via `config/disposition_map.csv`,
  because rows routinely carry several outcomes at once. The same
  supersession rule applies: "Open/Active; Disposition updated; Closed" is closed.
- **A marker mid-string can swallow a fact that was never withdrawn.** The split is
  positional — everything before the last marker is treated as superseded — and Rowan
  does not always put the marker where that reading holds. On 2026-11-09 a November
  sexual assault record (`GEN 88975/ RUPD 26-036498`) read:

  > Incident not reported to RUPD; Addressed by University Department; Disposition
  > updated; Closed; Incident was Unfounded by Detective

  The page shows that row as closed and unfounded. "Not reported to campus police" and
  "Referred to a university department" fall on the superseded side and disappear, even
  though neither is a disposition Rowan retracted: the first describes how the report
  arrived, and the second is a parallel university process, not a police outcome. The
  superseded flags **are** computed and kept in `normalize.disposition_flags`, but
  `build.py` does not carry them into the payload, so the page cannot show them either.
  Both halves of that are open. Until then the `Disposition` column on the site's record
  detail carries Rowan's full unedited string, which is the evidence.
- **The map never infers who a person is.** `juvenile_involved` is set only from a token
  that says so in Rowan's own words. "Subject issued one citation and notified a
  guardian" (2026-11-09) gets `guardian_notified` and no juvenile flag: Rowan notifies
  the parents of students under 21 for alcohol violations, which federal law provides
  for separately from juvenile status (20 U.S.C. 1232g(i)), and a juvenile is under 18.
  Reading "guardian" as "juvenile" would file college sophomores in the juvenile series.
- **Agencies** are derived from case-number prefixes (RUPD, CSA, GPD, GEN, LLEA), using
  the vocabulary Rowan publishes.

### What counts as a record being pulled from a live sheet

The site's one editorial finding is the claim that Rowan removed a record from a sheet it
still publishes. On **2026-11-11** that claim was wrong six times out of six. All six rows
had a counterpart in the live sheet at the same file and the same reported minute — three
of them sex offenses — and every one was an amendment the matcher had failed to recognise.
Four causes, all now closed:

1. **The matcher only landed on 2026-10-25.** Two records (a sex offense and a domestic
   violence case) completed the three-run ladder before it existed. Because the old half
   of a match had to be `active` or `missing`, a `withdrawn` row could never be re-tested
   and neither could ever heal. `MATCHABLE_AS_OLD` now includes `withdrawn`: a withdrawal
   is a claim this pipeline made, not an observation, and it has to stay revisable.
2. **The occurred date was a hard corroborant.** Rowan corrects it in the same edit that
   extends a case number — it rests on what a reporting party recalls, and for a delayed
   sex-offense report it is the least stable field in the row. It is now ignored **only
   for an appended number**, where the nesting is independent evidence. Measured across
   the whole archive, relaxing it for appends links exactly one extra pair; relaxing it
   for swaps as well links 76 more, nearly all Glassboro PD citations batched under one
   transcription timestamp. That asymmetry is the whole argument.
3. **An amendment marker read as a contradiction.** `Simple Assault` against
   `Simple Assault, Nature updated, Burglary` failed as opaque strings, so Rowan's own
   words for "I amended this row" counted as evidence that the rows were different
   incidents. `_amends_inline` now compares against the text before the marker.
4. **A seven-digit case core yielded no references at all.** `RUPD 26-0345653` (a typo for
   `RUPD 26-034653`) matched neither branch of `CASE_REFERENCE`, and the matcher bails on
   an empty set, so the row was invisible to every identity rule at once. The core now
   allows seven digits; over the whole archive that changes two cells and nothing else.

**And the finding is no longer published on suspicion.** A match that the rules cannot
confirm — a swapped number with an edited occurred date, say — is neither merged nor
laddered. The row is flagged `possible_duplicate_identity`, taken off the absence ladder,
listed under "Possible duplicate identities" on the Data & changes page, and **excluded
from the finding banner**. A `possible_renumbering` changelog event records the pair once,
on the run that first raises it, so a reviewer does not have to re-derive which live case
number the row might have become. Three records sit in that state as of 2026-11-11.

**A fifth cause, found 2026-11-24: the source deleting its own duplicate.** From
2026-10-31 the October sheet carried `GPD 26-037028` twice, byte-identical but for the
reported minute (10:25 and 11:15). On 2026-11-19 Rowan deleted the 11:15 copy and, in the
same edit, widened the survivor from "a non-student" to "two non-student" and from
`Subject issued summons` to `Subjects issued summons` — one row now accounting for both
people. The deletion was real; the removal was not, and the absent row had already
completed the withdrawal ladder and was being published as a compliance finding.

None of the four rules above can catch it, because this is not an identity fork at all:
the case number is *identical*, only the reported minute differs, so the two rows sit in
different `(file, reported-time)` buckets and the matcher never compares them. The test is
simpler. A withdrawn row whose case number still appears on a **live row in the same
source file** is not a confirmed removal: the incident is still in the log. Such a row is
flagged `number_still_published`, excluded from the finding banner, and listed under
"Absent, but the case number is still published" on the Data & changes page. The flag is
derived at build time, not stored, because it is an inference about the row that has to
change the moment its twin's status changes. Measured over the whole archive the rule
catches two rows, and only one of them was being published as a finding.

Quarantine still overrides all of it. A supersession is an inference from absence, and a
quarantined file's absences are what this archive refuses to read anything into, so
confirmed matches, unconfirmed ones and ambiguity flags are all dropped for it.

## Known problems in the source

Surfaced on the site's Data & changes page rather than silently cleaned.

| Problem | Count at first capture | Note |
|---|---|---|
| Impossible date | 1 | `9/31/26 11:30` — September 31 does not exist |
| Occurred after reported | 1 | Occurrence timestamp later than the report |
| Imprecise occurrence time | 13 | `Unknown`, `6/30/26 Unk.`, `10/2025 Unk.`, `2021 Unknown`, `Since 5/13/26 Unk.` |
| Possible duplicate records | 2 | `RUPD 26-026280` — same case number, identical narrative, disposition and location, different dates |
| Offenses reclassified | 2 | Marked inline with "Nature updated" |
| Inconsistent capitalisation | — | `Criminal Mischief` / `Criminal mischief`, `Subject Arrested` / `Subject arrested`, `Improper Behavior` / `Improper behavior`. Handled by folding tokens before lookup |

### Lewdness is not counted as a sex offense

Nine legacy incidents carry `Lewdness`, `Lewd act`, `Lewd behavior`, `Lewd photo` or
`Immoral conduct`. These map to a **Lewdness** category of their own, not to **Sex
offense**, which is reserved for the Clery sexual-assault classifications (rape,
fondling, sexual exploitation). Folding public lewdness in with rape and fondling would
have overstated sex offenses by nine — a figure a reporter would have published. All
nine are in the pre-2026 era, so no published count changed when this was corrected.

Dates are never coerced to a single timestamp. Each carries a precision
(`minute`/`day`/`month`/`year`/`range_start`/`unknown`/`invalid`) and the original string.
Anything binned on occurrence date must report how many incidents it could not place.

## School years, not calendar years

Incidents are grouped into academic years running **August to July**. Campus crime tracks
the academic calendar, not the calendar year: a 14-incident June and a 107-incident
September are the same campus with and without students on it. Grouping Aug-Jul keeps a
year's population cycle intact so year-over-year comparison means something.

Coverage per year is deeply uneven and **must** be read alongside any count:

| School year | Incidents | Months captured |
|---|---|---|
| 2017-18 | 67 | 1 of 12 |
| 2020-21 | 165 | 6 of 12 |
| 2021-22 | 539 | **12 of 12** |
| 2022-23 | 322 | 5 of 12 |
| 2023-24 | 76 | 1 of 12 |
| 2024-25 | 370 | 7 of 12 |
| 2025-26 | 665 | 10 of 12 |
| 2026-27 | 149 | 2 of 12 (in progress) |

**2021-22 is the only complete year.** 2023-24's 76 incidents are a single captured month,
not a quiet year.

Because of that, **the pre-2026 record is not charted at all.** It is archived in full,
searchable in full, and documented here — but putting a 1-month year beside a 12-month
year on the same axis invites a comparison the coverage cannot support, and no amount of
annotation reliably stops a reader making it. Charts cover the current publication format
(June 2026 onward); the school-year table above is the honest way to see the older
record's shape.

## Counting by when an incident happened

The monthly charts count each incident under **the month it occurred**, not the month
Rowan published it. The binning is switchable on the page; occurrence is the default.

This matters because the two are not the same question, and for Glassboro they are far
apart. Measured across the live feed on 2026-10-09, campus police log same-day — a median
lag of **0.0 days**, with 88.8% of RUPD incidents reported within 24 hours. Glassboro
police report on a median lag of about **two weeks** (15.4 days), and under 2% of GPD
incidents reach the log the day they happen. The published month and the month of the
event differ for roughly a third of incidents.

Every figure in this section moves as reports arrive. The ones rendered on the page are
recomputed at each build; the ones written here are a snapshot for orientation, not
constants.

So a chart binned on the publication month answers "what did Rowan disclose, and when."
Only a chart binned on occurrence answers "when was there crime."

### What that costs, and what the page says about it

Occurrence dates are usable here but not perfect, and the page states both limits
rather than smoothing them over. The exact figures are computed at build time and
rendered into the note under the chart, so they cannot drift from the bars.

**Incidents with no month.** `Date/Time Occurred` is the messiest field in the source
(see *Known problems*). A handful of rows carry no date precise enough to place in a
month — bare `Unknown`, an impossible `9/31/26`, or a year alone (`2021 Unknown`). A
year is a real date and still cannot name a month, so these are counted in the note and
charted nowhere. They are never assigned a guessed month.

**Incidents from before the window.** Charts begin at **June 2026**, the first sheet
Rowan published in this format. A few rows are late reports of older incidents, running
from spring 2026 back to October 2025. Their occurrence months predate anything the log
covers, so charting them would plant one-incident bars across empty history. They are
counted in the note instead.

**Recent months are incomplete.** This is the real limitation and it is not fixable.
Because reports arrive late, a month's occurrence count keeps rising after the month
ends — about 98% of incidents are reported within 30 days and over 99% within 60, so a
month is roughly settled after two months and short before then. The newest month always
reads low. Nothing is dropped or shaded to hide this; the note says plainly that the
latest month will rise, and names Glassboro's median lag as the reason.

### The scope selector follows the binning

Switching the binning also regroups the school-year selector, because an academic year
is itself a range of months. A scope whose months came from publication dates while its
bars came from occurrence dates could draw a bar outside its own August-to-July window.
Both groupings are built in `build.py` and carried in the payload as `school_years` and
`school_years_occurred`.

One consequence worth knowing: the scope filter governs the whole page, so switching the
binning shifts which incidents appear in every chart and in the table, not only in the
two monthly charts. The table's **Month** column always shows the *sheet* month, because
that is the provenance needed to check a row against Rowan's own file.

## The two formats are not comparable

| | pre-2026 (`cleryapp`) | 2026- (Drive) |
|---|---|---|
| Incident narrative | absent | present |
| Student / non-student flag | present (~70% of rows) | **absent** |
| Non-crime police activity | recorded | not recorded |
| Campus | prefix inside "General Location" | own column |
| Occurrence time | often a range | single value |
| Case numbers | `22-026152` | `RUPD 26-026152` |

Case numbers are left exactly as published. Adding an `RUPD` prefix the source never wrote
would be fabrication, and the eras do not overlap, so nothing depends on reconciling them.

**There is no month present in both formats**, so the schema mapping cannot be validated
against a known-good overlap. Any cross-era comparison rests on an unverifiable join and
should be presented as such.

## Limits on what the data supports

- **This is a count of logged incidents, not of crime.** Reporting rates, Campus Security
  Authority referrals and the academic calendar move these numbers independently of
  underlying crime.
- **Four months is not a trend line.** June holds 14 incidents and September 107. That is
  a campus filling up for the semester, not a crime wave. Seasonal and year-over-year
  claims are out of reach until the archive is deeper.
- **Do not write "campus police handled N incidents."** Of the first 186 incidents, 142
  carry an RUPD reference, 33 a Glassboro municipal police reference and 41 a Campus
  Security Authority reference. CSA-only rows had no police response.
- **The archive cannot attest to the past.** `first_seen_by_archive` is the date this
  project (or the Internet Archive) first saw a row, not the date Rowan published it. For
  backfilled rows it is the capture date, which may be months after publication.
- **Rowan dropped the student/non-student flag in 2026.** It appeared on ~70% of pre-2026
  rows and zero times in the 2026 sheets. It partly survives as prose inside the new
  narrative column — "non-student" appears 87 times across the four 2026 sheets — but it
  stopped being a field you can filter or count. Any trend in student vs non-student
  involvement stops at the format change.
- **Camden appears only in the legacy data.** The pre-2026 log records incidents at both
  Cooper Medical School (CMSRU) and the Camden Academic Building; the 2026 sheets contain
  none. Whether that reflects reality or a gap in what is published is a question for
  Rowan, not something to infer from this data.
- **Campus coverage is uneven.** Of the first 186 incidents, 178 are Glassboro, 5
  Rowan-Virtua SOM (Stratford) and 3 West. Camden has none, although Rowan's annual
  security report documents security offices at CMSRU and the Camden Academic Building.
  Whether that reflects reality or a gap in what is published is an open question for
  Rowan, not something to infer from this data.

## Reproducing it

```bash
python3 -m venv .venv && .venv/bin/pip install pytest
.venv/bin/python run.py all      # fetch, archive and rebuild the page
.venv/bin/python run.py backfill # replay the Internet Archive captures (one-off)
.venv/bin/python run.py rebuild  # reconstruct the archive from raw snapshots, offline
.venv/bin/python -m pytest       # 103 tests
```

The pipeline uses only the Python standard library. `pytest` is needed for the tests.

Tests run against byte-exact copies of the real monthly sheets in `tests/fixtures/`, so
they exercise the actual mess rather than tidy synthetic data, plus hostile fixtures for
HTML error pages served as 200, truncated bodies, drifted listing markup and wrong-tab
exports.

Those copies come in two sets, and the split matters. `REAL_SHEETS` holds the **closed**
months, whose row counts are final and so can be asserted exactly as golden totals.
`CURRENT_SHEETS` holds the months **still being revised**, with no pinned count because
they grow. The vocabulary-coverage tests run against both, via the `live_sheets`
fixture: Rowan appends to the recent months, so those sheets are where a new wording
first appears. While the fixtures stopped at the last closed month, the suite passed
locally and the scheduled run was left to discover new tokens in production — which is
how the 2026-10-09 run died on "Offensive Language", and again on 2026-12-03 when the
fixtures still stopped at October while Rowan posted a December batch.

`CURRENT_SHEETS` is keyed by **fixture basename, not file id**, because Rowan recycles
the ids: the id that served July 2026 now serves November, and the one that served
August now serves December. `live_sheets` merges the two dicts, so keying the open
months by id would collide with the frozen July and August entries and silently evict a
month from the only test that stands in for the scheduled run. The same trap waits for
whoever closes November and moves it into `REAL_SHEETS`.

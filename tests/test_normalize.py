"""Normalization tests, including the audit-marker handling that the raw data demands."""

from __future__ import annotations

import csv
import io
import pathlib
import re

import pytest

from rowan_clery import normalize, parse

CONFIG = pathlib.Path(__file__).parent.parent / "config"


@pytest.fixture(scope="module")
def maps():
    return normalize.load_maps(CONFIG)


@pytest.fixture(scope="module")
def category_map(maps):
    return maps[0]


@pytest.fixture(scope="module")
def disposition_map(maps):
    return maps[1]


# ---- the reclassification bug this module exists to prevent --------------------


def test_nature_updated_supersedes_the_withdrawn_classification(category_map):
    """'Theft; Nature updated; Motor Vehicle Theft' is a motor vehicle theft.

    Counting it as a theft would report the classification RUPD explicitly withdrew.
    """
    result = normalize.categorize("Theft; Nature updated; Motor Vehicle Theft", category_map)
    assert result["categories"] == ["Motor vehicle theft"]
    assert result["reclassified_from"] == ["Theft"]
    assert result["was_reclassified"] is True


def test_assault_escalation_is_not_double_counted(category_map):
    """The September strangulation case must not count as a simple assault too."""
    raw = "Domestic Violence; Simple Assault; False Imprisonment; Nature updated; Aggravated Assault-Strangulation"
    result = normalize.categorize(raw, category_map)
    assert result["categories"] == ["Aggravated assault"]
    assert "Simple assault" in result["reclassified_from"]
    assert "Simple assault" not in result["categories"]


def test_audit_marker_never_becomes_a_category(category_map):
    """A naive split would mint a category literally named 'Nature updated'."""
    result = normalize.categorize("Theft; Nature updated; Motor Vehicle Theft", category_map)
    assert "Nature updated" not in result["categories"]


def test_multi_offense_rows_keep_every_offense(category_map):
    result = normalize.categorize("Theft; Criminal Mischief", category_map)
    assert result["categories"] == ["Theft", "Criminal mischief"]
    assert result["was_reclassified"] is False


def test_comma_containing_token_is_not_split(category_map):
    """Splitting on commas would corrupt tokens that legitimately contain them."""
    result = normalize.categorize("Alcohol Violations (Open Container in Vehicle, DWI)", category_map)
    assert result["categories"] == ["Alcohol violation", "DWI"]


def test_synonyms_collapse(category_map):
    for raw in ("Trespassing", "Defiant Trespassing", "Trespassing (Defiant)"):
        assert normalize.categorize(raw, category_map)["categories"] == ["Trespassing"]
    for raw in ("Criminal Mischief", "Criminal mischief", "Criminal Mischief- Graffiti"):
        assert normalize.categorize(raw, category_map)["categories"] == ["Criminal mischief"]


def test_unmapped_nature_token_fails_loudly(category_map):
    with pytest.raises(normalize.MappingError, match="Unmapped Nature token"):
        normalize.categorize("Interdimensional Trespass", category_map)


# ---- dispositions --------------------------------------------------------------


def test_disposition_update_supersedes_earlier_state(disposition_map):
    """'Open/Active; Disposition updated; Closed' is closed, not both."""
    result = normalize.disposition_flags("Open/Active; Disposition updated; Closed", disposition_map)
    assert "closed" in result["flags"]
    assert "open_active" not in result["flags"]
    assert result["disposition_amended"] is True


def test_update_marker_is_recognised_whatever_punctuation_rowan_used(disposition_map):
    """The daily run died on RUPD 26-032267, which wrote the marker with a colon.

    Rowan punctuates this marker four ways now -- "Disposition updated", "Disposition
    updated- Closed", "Updated- Closed" and "Disposition updated: Closed". The variants
    cannot be collapsed in the tokenizer, because this column also uses "/" inside
    single tokens ("Open/Active") and as a separator ("Disposition updated/Inactive"),
    so a rule general enough to catch the colon would split tokens that must stay whole.
    Each spelling is therefore its own row, and this test pins the set.

    The assertion is on the resolved flags rather than on not raising: the marker's job
    is to supersede, so a row mapped with the right flags but the wrong role would still
    report this case as simultaneously open and closed.
    """
    variants = [
        "Open/Active; Disposition updated; Closed",
        "Open/Active; Disposition updated- Closed",
        "Open/Active; Updated- Closed",
        "Open/Active; Disposition updated: Closed",
    ]
    for raw in variants:
        result = normalize.disposition_flags(raw, disposition_map)
        assert "closed" in result["flags"], raw
        assert "open_active" not in result["flags"], raw
        assert result["disposition_amended"] is True, raw


def test_the_row_that_broke_the_2026_10_12_run_resolves_to_both_outcomes(disposition_map):
    """RUPD 26-032267, verbatim: an unfounded case closed after being left open.

    The outcome that matters journalistically is `unfounded` -- the officer concluded no
    crime occurred -- and it sits AFTER the marker, so it must survive supersession
    while "Open/Active" before the marker does not.
    """
    result = normalize.disposition_flags(
        "Open/Active; Disposition updated: Closed; Unfounded by officer", disposition_map
    )
    assert set(result["flags"]) == {"closed", "unfounded"}
    assert result["superseded_flags"] == ["open_active"]


def test_multiple_outcomes_are_all_kept(disposition_map):
    result = normalize.disposition_flags("Closed; Subject arrested; Trespass notice issued", disposition_map)
    assert set(result["flags"]) == {"closed", "arrested", "trespass_notice"}


def test_disposition_matching_is_case_insensitive(disposition_map):
    upper = normalize.disposition_flags("Closed; Subject Issued Summons", disposition_map)
    lower = normalize.disposition_flags("Closed; Subject issued summons", disposition_map)
    assert upper["flags"] == lower["flags"] == ["closed", "summons_issued"]


def test_unmapped_disposition_token_fails_loudly(disposition_map):
    with pytest.raises(normalize.MappingError, match="Unmapped Disposition token"):
        normalize.disposition_flags("Closed; Subject teleported", disposition_map)


def test_the_four_tokens_that_broke_the_2026_10_15_run(category_map, disposition_map):
    """All four new wordings from that run, as the rows Rowan actually published.

    The build reports only the first unmapped token it reaches, so a one-token fix just
    moves the crash to the next row. These are asserted together for that reason.

    Every one is a new spelling of a concept the maps already carried, so each is
    checked against the flag or category its existing synonyms produce -- a new token
    quietly given a flag of its own would split one real-world outcome across two
    series and undercount both.
    """
    # RUPD 26-033387 -- a third spelling of an offense already in the map.
    assault = normalize.categorize(
        "DWI; Possession of open container of alcohol in vehicle; Assault on a police officer",
        category_map,
    )
    assert "Assault on an officer" in assault["categories"]
    assert assault["categories"] == normalize.categorize(
        "DWI; Possession of open container of alcohol in vehicle; Assault on Officer",
        category_map,
    )["categories"], "a spelling variant must not create a second category"
    assert not assault["unclassified"]

    # RUPD 26-031065 -- the sixth spelling of the reporting party declining.
    declined = normalize.disposition_flags(
        "Open/Active; Closed; Reporting party declined to pursue; Property recovered",
        disposition_map,
    )
    # Rowan wrote both Open/Active and Closed in this one cell with no "Disposition
    # updated" between them. Supersession fires only at an explicit marker, so both
    # survive -- deciding which one was meant would be guessing, and the archive's job
    # is to report the source's contradiction, not to resolve it.
    assert set(declined["flags"]) == {
        "open_active", "closed", "rp_declined", "property_recovered",
    }
    assert declined["disposition_amended"] is False, "no marker, so nothing was superseded"

    # RUPD 26-033221 -- "located" is the same finding as "recovered"; splitting them
    # would halve any count of recovered property.
    located = normalize.disposition_flags(
        "Open/Active; Closed; Property located; Unfounded by officer", disposition_map
    )
    assert "property_recovered" in located["flags"]
    assert "unfounded" in located["flags"]

    # RUPD 26-033855 -- plural of "TRO issued".
    tros = normalize.disposition_flags("Closed; Subjects issued TROs", disposition_map)
    assert set(tros["flags"]) == {"closed", "tro_issued"}
    assert tros["flags"] == normalize.disposition_flags(
        "Closed; TRO issued", disposition_map
    )["flags"], "plural must land on the same flag as the singular"


def test_an_open_container_of_cds_is_a_drug_offense_not_an_alcohol_violation(category_map):
    """RUPD 26-032130, the token that broke the 2026-10-16 run.

    The trap is that it reads like the alcohol open-container violation, which has its
    own eight spellings in the map. CDS is New Jersey's "controlled dangerous
    substance" -- this row's narrative says cannabis -- and the FBI's UCR definitions
    that Clery reporting is built on count liquor and drug violations separately. Filing
    it as an alcohol violation would inflate one series and undercount the other.

    It is the sixth spelling of a token already in the map, differing only by a missing
    "of" and "a", so it is checked against that sibling rather than a literal.
    """
    result = normalize.categorize(
        "DWI; Possession of open container CDS (prohibited drug) in vehicle", category_map
    )
    assert set(result["categories"]) == {"DWI", "Drug offense"}
    assert "Alcohol violation" not in result["categories"]
    assert not result["unclassified"]
    assert result["categories"] == normalize.categorize(
        "DWI; Possession of open container of CDS (Prohibited Drug) in a vehicle", category_map
    )["categories"], "the filler-word variant must land on the same category"


# ---- every real token is covered ----------------------------------------------


def test_every_live_nature_string_maps(live_sheets, category_map):
    for file_id, body in live_sheets.items():
        for record in parse.parse_and_key(body, file_id):
            normalize.categorize(record["Nature"], category_map)  # must not raise


def test_every_live_disposition_string_maps(live_sheets, disposition_map):
    for file_id, body in live_sheets.items():
        for record in parse.parse_and_key(body, file_id):
            normalize.disposition_flags(record["Disposition"], disposition_map)  # must not raise


def test_config_maps_cover_every_live_token(live_sheets, category_map, disposition_map):
    """Every token in the CURRENT feed must be mapped.

    The maps also carry pre-2026 tokens that no 2026 sheet contains, so this checks
    coverage rather than exact equality: the live vocabulary must be a subset.

    Runs against `live_sheets`, which includes the month in progress. That matters: this
    is the test that stands in for the scheduled run, and a new wording only ever lands
    in the open month, so pointing it at closed months alone would make it decorative.
    """
    nature_tokens, disposition_tokens = set(), set()
    for file_id, body in live_sheets.items():
        for record in parse.parse_and_key(body, file_id):
            nature_tokens.update(
                normalize.fold_token(t)
                for t in re.split(r"\s*;\s*", record["Nature"].strip())
                if normalize.fold_token(t)
            )
            disposition_tokens.update(
                normalize.normalize_disposition_token(t)
                for t in re.split(r"\s*;\s*", record["Disposition"].strip())
                if normalize.normalize_disposition_token(t)
            )
    assert nature_tokens <= set(category_map), f"unmapped: {nature_tokens - set(category_map)}"
    assert disposition_tokens <= set(disposition_map), f"unmapped: {disposition_tokens - set(disposition_map)}"


def test_config_maps_are_well_formed():
    """A stray unquoted comma would silently shift every later column."""
    for name in ("category_map.csv", "disposition_map.csv"):
        lines = [ln for ln in (CONFIG / name).read_text().splitlines() if not ln.lstrip().startswith("#")]
        for row in csv.DictReader(io.StringIO("\n".join(lines))):
            assert None not in row, f"{name}: ragged row {row}"
            assert row["role"] in (
                "offense", "audit_marker", "outcome", "activity", "object", "channel"
            ), f"{name}: bad role {row['role']!r}"


# ---- dates ---------------------------------------------------------------------


@pytest.mark.parametrize(
    "raw,precision,value",
    [
        ("9/1/26 23:20", "minute", "2026-09-01T23:20:00"),
        ("6/30/26 Unk.", "day", "2026-06-30"),
        ("6/29/2026 Unk.", "day", "2026-06-29"),  # four-digit-year variant
        ("10/2025 Unk.", "month", "2025-10"),
        ("2021 Unknown", "year", "2021"),
        ("Unknown", "unknown", None),
        ("", "unknown", None),
        ("9/31/26 11:30", "invalid", None),  # September 31 does not exist
    ],
)
def test_date_precision_ladder(raw, precision, value):
    result = normalize.parse_datetime(raw)
    assert result["precision"] == precision
    assert result["value"] == value
    assert result["raw"] == raw


def test_ongoing_range_is_marked_not_discarded():
    result = normalize.parse_datetime("Since 5/13/26 Unk.")
    assert result["ongoing"] is True
    assert result["precision"] == "range_start"
    assert result["value"] == "2026-05-13"


def test_impossible_date_is_surfaced_not_silently_dropped(all_sheets):
    """The live August sheet contains 9/31/26. It must be reported, not swallowed."""
    found = []
    for file_id, body in all_sheets.items():
        for record in parse.parse_and_key(body, file_id):
            if normalize.parse_datetime(record["Date/Time Occurred"])["precision"] == "invalid":
                found.append(record["Date/Time Occurred"])
    assert "9/31/26 11:30" in found


def test_year_is_checked_against_the_logs_own_month():
    """`%y` turns a stray "/99" into 1999; that must be caught.

    The comparison is to the year of the log the row appears in, not to today: the
    archive spans 2017-2026, so comparing to "now" would flag every historical row.
    """
    parsed = normalize.parse_datetime("3/4/99 10:00")
    assert normalize.year_sanity_warning(parsed, expected_year=2026) is not None
    ok = normalize.parse_datetime("3/4/26 10:00")
    assert normalize.year_sanity_warning(ok, expected_year=2026) is None


def test_reporting_lag_requires_minute_precision_at_both_ends():
    reported = normalize.parse_datetime("9/5/26 18:45")
    exact = normalize.parse_datetime("8/28/26 6:00")
    vague = normalize.parse_datetime("8/28/26 Unk.")
    assert normalize.reporting_lag_hours(reported, exact) == pytest.approx(204.75)
    assert normalize.reporting_lag_hours(reported, vague) is None


# ---- agencies ------------------------------------------------------------------


def test_agency_extraction():
    assert normalize.agencies("RUPD 26-028143/ CSA 85932") == ["RUPD", "CSA"]
    assert normalize.agencies("CSA 86047") == ["CSA"]
    assert normalize.agencies("RUPD 26-028159") == ["RUPD"]


def test_csa_only_rows_exist_in_the_live_data(all_sheets):
    """Rows reported to a Campus Security Authority with no police response.

    These are why the tool must never present an undifferentiated total: "Rowan police
    responded to N incidents" would be wrong for every one of them.
    """
    csa_only = [
        r
        for fid, body in all_sheets.items()
        for r in parse.parse_and_key(body, fid)
        if normalize.agencies(r["Case Number"]) == ["CSA"]
    ]
    assert len(csa_only) > 5


# ---- capitalisation drift in the source ---------------------------------------


def test_nature_lookup_ignores_capitalisation(category_map):
    """'Improper behavior' and 'Improper Behavior' are one offense, not two.

    Rowan retypes these cells by hand and its capitalisation wanders. An exact-string
    lookup made every new spelling of an already-mapped offense a fatal build error:
    October 2026 halted the scheduled run on 'Improper behavior' when 'Improper
    Behavior' had been mapped since June. Disposition tokens were already folded this
    way; Nature was not, and that asymmetry was the bug.
    """
    for spelling in ("Improper Behavior", "Improper behavior", "improper behaviour".replace("ou", "o")):
        result = normalize.categorize(spelling, category_map)
        assert result["categories"] == ["Improper behavior"], spelling
        assert not result["unclassified"], spelling


def test_nature_lookup_ignores_surrounding_whitespace(category_map):
    """A stray double space inside a token is typing, not a new offense."""
    result = normalize.categorize("Criminal  Mischief", category_map)
    assert result["categories"] == ["Criminal mischief"]


def test_case_variant_rows_that_disagree_are_fatal(tmp_path):
    """Folding case is only safe if contradictions are caught rather than silently won.

    The map really did carry 'Lewd act' -> Sex offense and 'Lewd Act' -> Lewdness, so
    the category an incident received depended on how Rowan happened to capitalise it.
    Last-one-wins would have buried that; it has to stop the build.
    """
    path = tmp_path / "category_map.csv"
    path.write_text(
        "raw_token,role,categories,notes\n"
        "Lewd act,offense,Sex offense,\n"
        "Lewd Act,offense,Lewdness,\n",
        encoding="utf-8",
    )
    with pytest.raises(normalize.MappingError, match="disagree"):
        normalize._load_map(path)


def test_identical_case_variants_are_allowed(tmp_path):
    """Duplicate spellings that agree are documentation of what the source emits."""
    path = tmp_path / "category_map.csv"
    path.write_text(
        "raw_token,role,categories,notes\n"
        "Disorderly Conduct,offense,Disorderly conduct,\n"
        "Disorderly conduct,offense,Disorderly conduct,case variant\n",
        encoding="utf-8",
    )
    assert len(normalize._load_map(path)) == 1


def test_the_shipped_category_map_has_no_contradictory_variants():
    """Guards the real file, not just the loader."""
    normalize._load_map(CONFIG / "category_map.csv")


def test_lewdness_is_not_counted_as_a_clery_sex_offense(category_map):
    """Public lewdness is not sexual assault.

    Nine legacy incidents carry lewd/immoral tokens. Folding them into 'Sex offense'
    alongside rape and fondling would overstate sex offenses by nine — a number a
    reporter would publish.
    """
    for token in ("Lewd act", "Lewd Act", "Lewdness", "Lewd behavior", "Immoral conduct"):
        result = normalize.categorize(token, category_map)
        assert result["categories"] == ["Lewdness"], token
        assert "Sex offense" not in result["categories"], token


def test_the_four_tokens_that_broke_the_2026_10_19_run(category_map, disposition_map):
    """The build names only the first unmapped token it hits; this run had four.

    CI stopped on "subject issued summons and trespass warning". Scanning the whole live
    feed against both maps found three more waiting behind it, so fixing the one in the
    traceback would only have moved the crash to the next scheduled run.

    Each is checked for the flags/categories it should resolve to, not merely for being
    mapped: a new row that parses but says the wrong thing is the failure mode that
    actually corrupts a count.
    """
    # 1. RUPD 26-028469, a September row amended after the month closed. The "warning"
    #    spelling of "subject issued summons and trespass notice", already in the map.
    #    Two flags from one token, because the source packed two outcomes into it.
    summons = normalize.disposition_flags(
        "Open/Active; Disposition Updated; Closed; Subject issued summons and trespass warning",
        disposition_map,
        strict=True,
    )
    assert set(summons["flags"]) == {"closed", "summons_issued", "trespass_notice"}
    assert summons["disposition_amended"] is True  # "Disposition Updated" supersedes Open/Active
    assert "open_active" not in summons["flags"]

    # 2. RUPD 26-034287. Being removed from a building is not the same outcome as being
    #    barred from one or issued a notice, so it gets its own flag rather than being
    #    folded into trespass_notice -- which, flags being a set, would have made the
    #    removal silently vanish behind the notice the same row already carries.
    removed = normalize.disposition_flags(
        "Closed; Subject removed from building; Trespass notice issued",
        disposition_map,
        strict=True,
    )
    assert set(removed["flags"]) == {"closed", "removed_from_building", "trespass_notice"}

    # 3. RUPD 26-034234. The Nature cell is a sentence with COMMA-separated offenses.
    #    Tokens split on semicolons only, so this arrives as one token naming three
    #    offenses, and has to map to all three or the incident is undercounted twice.
    dwi = normalize.categorize(
        "DWI, possession of illegal drug, possession of open alcohol in a vehicle.",
        category_map,
    )
    assert set(dwi["categories"]) == {"DWI", "Drug offense", "Alcohol violation"}

    # 4. RUPD 26-034287. "DV" is the log's abbreviation for domestic violence; the full
    #    spelling is already in the map a dozen times.
    dv = normalize.categorize("Trespassing; DV", category_map)
    assert set(dv["categories"]) == {"Trespassing", "Domestic violence"}


def test_a_comma_separated_nature_sentence_is_one_token_not_three():
    """Why RUPD 26-034234 needs a row of its own rather than a tokenizer change.

    Splitting Nature on commas as well as semicolons would break the tokens that carry
    a comma inside themselves -- "Alcohol Violations (Open Container in Vehicle, DWI)"
    is a single offense pair in the source, and comma-splitting would shear it in half
    and leave two fragments that match nothing.
    """
    assert normalize.TOKEN_SPLIT.split("DWI, possession of illegal drug") == [
        "DWI, possession of illegal drug"
    ]
    assert normalize.TOKEN_SPLIT.split("Trespassing; DV") == ["Trespassing", "DV"]


def test_the_four_tokens_that_broke_the_2026_10_20_run(category_map, disposition_map):
    """Regression for the 2026-10-20 CI crash -- again four tokens, not the one reported.

    The traceback named only the Disposition token. Scanning the whole live feed found
    three more, all Nature, all Glassboro arrests from October.
    """
    # 1. RUPD 26-032445. A Sexual Assault-Fondling row amended after the fact: the
    #    source appended a second offense to Nature and this outcome to Disposition.
    #    Same two flags as "subject issued summons and trespass notice" -- the source
    #    names the offense inside an outcome token, which changes nothing about the
    #    outcome itself.
    summons = normalize.disposition_flags(
        "Closed; Reporting party declined police involvement; Addressed by University "
        "Department; Disposition updated; Summons for Defiant trespassing and trespass "
        "warning issued.",
        disposition_map,
        strict=True,
    )
    assert {"summons_issued", "trespass_notice"} <= set(summons["flags"])
    assert summons["disposition_amended"] is True

    # 2. GPD 26-036637. Receiving rather than possessing, which the map already covers
    #    for motor vehicles ("Receiving stolen motor vehicle") but not for property.
    receiving = normalize.categorize("Receiving stolen property", category_map)
    assert receiving["categories"] == ["Theft"]

    # 3. GPD 26-036348. Possessing rather than providing a false ID.
    false_id = normalize.categorize(
        "Possessing false ID; Obstruction; Possession of open container of alcohol",
        category_map,
    )
    assert set(false_id["categories"]) == {
        "Providing false identification",
        "Obstruction",
        "Alcohol violation",
    }

    # 4. GPD 26-036037. A slash variant of "Illegal drugs/paraphernalia found".
    drugs = normalize.categorize("Possession of Illegal drugs/paraphernalia", category_map)
    assert drugs["categories"] == ["Drug offense"]


def test_the_two_tokens_that_broke_the_second_2026_10_20_run(category_map):
    """Regression for the second CI crash of 2026-10-20, two rows after the first fix.

    Both Nature, no Disposition. One is a synonym of a mapped offense; the other is the
    first offense in this archive for lying to the police, which is a different statute
    from the false-public-alarm rows and gets its own category.
    """
    # 1. GPD 26-034088, "DWI; Hindering apprehension". New Jersey's statute is
    #    "hindering apprehension or prosecution"; the map already sends "Hindering
    #    Arrest" and "Attempting to elude police" to Obstruction.
    hindering = normalize.categorize("DWI; Hindering apprehension", category_map)
    assert set(hindering["categories"]) == {"DWI", "Obstruction"}

    # 2. RUPD 26-034519, a student arrested for filing a false vehicle-damage report.
    #    Deliberately NOT folded into Creating false public alarm: that category holds
    #    false alarms and false 911 calls, and merging a false insurance-style report
    #    into it would redefine the category mid-series.
    false_report = normalize.categorize("Filing false police report", category_map)
    assert false_report["categories"] == ["Filing a false police report"]

    # The distinction is the point, so assert the two stay apart.
    assert normalize.categorize("False 911 call", category_map)["categories"] == [
        "Creating false public alarm"
    ]


def test_the_five_tokens_that_broke_the_2026_10_21_run(category_map, disposition_map):
    """Regression for the 2026-10-21 CI crash -- five tokens across three rows.

    The traceback named two ("close", "non-student arrested") because both sat in the
    first row the build reached. Scanning the whole live feed against both maps found
    three more behind them, in a second amended September row and one new October row.

    Two of the five come from Rowan dropping a semicolon, which is a different kind of
    source defect from a new wording: the separator itself goes missing, so two outcomes
    arrive fused into one token. Neither is fixable in the tokenizer -- see
    test_a_missing_semicolon_cannot_be_recovered_by_the_tokenizer below.
    """
    # 1-2. RUPD 26-028143/ CSA 85932, a September Theft (stolen DoorDash delivery)
    #      amended from a bare "Open/Active". "Close" is Rowan's typo for "Closed";
    #      it is mapped as the typo rather than corrected upstream, because the map is
    #      the record of what the source actually published.
    #
    #      "Non-student arrested" carries `arrested` and nothing more. The affiliation
    #      is deliberately NOT a disposition flag: the pre-2026 log published
    #      student/non-student as its own field, which legacy.py still extracts into
    #      `student_flag` precisely so it cannot pollute this vocabulary. Inventing a
    #      flag here would record affiliation for the one row whose Disposition cell
    #      happens to mention it and leave it blank for the hundreds where it sits in
    #      the narrative instead.
    doordash = normalize.disposition_flags(
        "Open/Active; Disposition updated; Close; Non-student arrested",
        disposition_map,
        strict=True,
    )
    assert set(doordash["flags"]) == {"closed", "arrested"}
    assert doordash["disposition_amended"] is True
    assert "open_active" not in doordash["flags"]  # superseded, not held alongside
    # The typo must resolve exactly as the correct spelling does.
    assert normalize.disposition_flags("Close", disposition_map)["flags"] == ["closed"]

    # 3-4. RUPD 26-031375, a September Motor Vehicle Theft (e-scooter) also amended
    #      from a bare "Open/Active".
    #
    #      "Updated" is the FIFTH punctuation of the update marker, after "Disposition
    #      updated", "Disposition updated- Closed", "Updated- Closed" and "Disposition
    #      updated: Closed". It must be an audit_marker, not an outcome: as an outcome
    #      it would stop superseding and the row would report the case open and closed
    #      at once.
    #
    #      "Closed Two non-student juveniles charged" is a missing semicolon, so one
    #      token carries three outcomes. It follows the 2026-10-02 precedent
    #      ("Closed - juvenile subject issued station house adjustment and trespass
    #      notice"), which maps a fused token to every flag it names, `closed`
    #      included. `juvenile_involved` comes from the token's own word "juveniles",
    #      not from the narrative.
    scooter = normalize.disposition_flags(
        "Open/Active; Updated; Closed Two non-student juveniles charged",
        disposition_map,
        strict=True,
    )
    assert set(scooter["flags"]) == {"closed", "charged", "juvenile_involved"}
    assert scooter["disposition_amended"] is True
    assert "open_active" not in scooter["flags"]
    # The bare marker contributes no flag of its own, or it becomes a phantom outcome.
    assert normalize.disposition_flags("Updated", disposition_map)["flags"] == []

    # 5. RUPD 26-034692, a new October Simple Assault. Plural of a token already in the
    #    map -- two students in a fight were both pointed at the citizen's-complaint
    #    process. Mapped to the existing flag, because a flag per spelling would split
    #    one real outcome across two series and undercount both.
    complaint = normalize.disposition_flags(
        "Closed; Reporting parties provided citizen's complaint info",
        disposition_map,
        strict=True,
    )
    assert set(complaint["flags"]) == {"closed", "rp_referred_to_complaint"}
    assert complaint["flags"] == normalize.disposition_flags(
        "Closed; Reporting party provided citizen's complaint info", disposition_map
    )["flags"]


def test_a_missing_semicolon_cannot_be_recovered_by_the_tokenizer(disposition_map):
    """Why the two fused 2026-10-21 tokens get map rows instead of a splitting rule.

    "Closed Two non-student juveniles charged" is two outcomes with the separator left
    out. Splitting on a capital letter mid-token would be the obvious rule and it is
    wrong: this vocabulary is full of tokens that carry an internal capital, and the
    rule would shear them into fragments that match nothing.
    """
    for token in (
        "Glassboro Police Case",
        "Subject issued summons and trespass notice",
        "Addressed by University Department",
        "Reporting party provided citizen's complaint info",
    ):
        assert normalize.TOKEN_SPLIT.split(token) == [token]
        assert normalize.fold_token(token) in disposition_map


def test_the_token_that_broke_the_2026_10_25_run(disposition_map):
    """CSA 87818 -- a CSA-only report handed to Glassboro's municipal force.

    "Incident reported to the Glassboro Police" is the fourth wording routing a case to
    GPD, after "Glassboro Police Case", "Glassboro Police jurisdiction" and "Referred to
    Glassboro PD". All four resolve to `glassboro_pd`, because the distinction between
    reporting a case to GPD and referring one is not a distinction the log keeps
    consistently, and a flag per wording would split one outcome across four series.

    It carries `glassboro_pd` and nothing else. The row has no RUPD number at all, so it
    is tempting to add `not_reported_to_rupd` -- but that flag has its own token in this
    vocabulary, the source did not write it here, and the CSA-only fact is already
    derived from the case number by normalize.agencies(). Inferring it would make the
    flag mean two different things depending on which row you read.
    """
    gpd = normalize.disposition_flags(
        "Incident reported to the Glassboro Police", disposition_map, strict=True
    )
    assert gpd["flags"] == ["glassboro_pd"]
    assert "not_reported_to_rupd" not in gpd["flags"]

    # The CSA-only routing is derivable without the disposition flag.
    assert normalize.agencies("CSA 87818") == ["CSA"]

    # All four GPD wordings agree.
    for wording in (
        "Glassboro Police Case",
        "Glassboro Police jurisdiction",
        "Referred to Glassboro PD",
    ):
        assert normalize.disposition_flags(wording, disposition_map)["flags"] == ["glassboro_pd"]


def test_the_seven_tokens_that_broke_the_2026_10_27_run(category_map, disposition_map):
    """The backlog that built up while the scheduled run stayed red.

    The traceback names only the first row it trips on, so each single-token fix revealed
    the next one and cost another day's capture. These seven were found by running a
    strict pass over all four live sheets at once instead, and are asserted together for
    the same reason: a test per token would let the next backlog hide the same way.

    Four of the five Nature tokens are one offense list with commas where Rowan's own
    convention is semicolons. They get map rows rather than a comma-splitting rule in the
    tokenizer, because this vocabulary already holds hand-labelled tokens whose commas
    are internal ("Alcohol Violations (Open Container in Vehicle, DWI)"), and a splitting
    rule would shear those into fragments and lose their reviewed categories.
    """
    # Comma-fused offense lists resolve to exactly the pieces' own categories.
    for fused, expected in (
        ("Harassment, Stalking", {"Harassment", "Stalking"}),
        ("Simple assault, Disorderly conduct", {"Simple assault", "Disorderly conduct"}),
        (
            "Harassment, Stalking, Disorderly conduct, Criminal mischief",
            {"Harassment", "Stalking", "Disorderly conduct", "Criminal mischief"},
        ),
    ):
        assert normalize.TOKEN_SPLIT.split(fused) == [fused], "Nature splits on semicolons only"
        assert set(normalize.categorize(fused, category_map, strict=True)["categories"]) == expected

    # A spacing variant is the same Clery sex offense, not a new one.
    spaced = normalize.categorize("Sexual Assault- Fondling", category_map, strict=True)
    assert spaced["categories"] == ["Sex offense"]
    assert spaced["categories"] == normalize.categorize(
        "Sexual Assault-Fondling", category_map, strict=True
    )["categories"]

    # RUPD 26-035474/ CSA 88642. A violated restraining order is its own offense, and
    # does NOT silently inflate the domestic violence count.
    dv_row = normalize.categorize(
        "Domestic Violence, Harassment, Defiant Trespassing, "
        "Violation of Restraining Order, Stalking",
        category_map,
        strict=True,
    )
    assert set(dv_row["categories"]) == {
        "Domestic violence",
        "Harassment",
        "Trespassing",
        "Restraining order violation",
        "Stalking",
    }
    alone = normalize.categorize("Violation of Restraining Order", category_map, strict=True)
    assert alone["categories"] == ["Restraining order violation"]

    # Serving an order is still not an offense; the new category must not leak into it.
    for service in ("Service of TRO", "Service of Temporary Restraining order"):
        assert normalize.categorize(service, category_map, strict=True)["categories"] == []

    # Both dispositions restate outcomes already in the vocabulary.
    assert normalize.disposition_flags("Student arrested", disposition_map, strict=True)[
        "flags"
    ] == normalize.disposition_flags("Non-student arrested", disposition_map, strict=True)["flags"]
    assert (
        normalize.disposition_flags(
            "Subject issued trespass notice", disposition_map, strict=True
        )["flags"]
        == normalize.disposition_flags("Trespass notice issued", disposition_map, strict=True)[
            "flags"
        ]
    )


def test_the_five_tokens_that_broke_the_2026_10_31_run(category_map):
    """Five comma-fused Nature tokens, of which the traceback named one.

    The run died on "Possession of open container of alcohol, Littering". A strict pass
    over all four live sheets found four more waiting behind it, which is four further
    days of discarded captures at one token per run. Asserted as a batch for that reason.
    """
    for fused, expected in (
        ("Littering, Possession of open container of alcohol", {"Littering", "Alcohol violation"}),
        ("Possession of open container of alcohol, Littering", {"Alcohol violation", "Littering"}),
        ("Simple Assault, Trespassing", {"Simple assault", "Trespassing"}),
    ):
        assert normalize.TOKEN_SPLIT.split(fused) == [fused], "Nature splits on semicolons only"
        assert set(normalize.categorize(fused, category_map, strict=True)["categories"]) == expected

    # GPD 26-037034 and GPD 26-037119, 50 minutes apart: the same two offenses in
    # opposite order. Order of the fused token must not change what the row counts as.
    pair = [
        set(normalize.categorize(t, category_map, strict=True)["categories"])
        for t in (
            "Littering, Possession of open container of alcohol",
            "Possession of open container of alcohol, Littering",
        )
    ]
    assert pair[0] == pair[1]

    # GPD 26-037162. Both halves are Obstruction, so the row counts ONE offense, not two
    # -- a duplicated category here would inflate the obstruction series.
    assert normalize.categorize("Obstruction, Eluding Police", category_map, strict=True)[
        "categories"
    ] == ["Obstruction"]
    # The new standalone wording agrees with the three already mapped to Obstruction.
    for wording in ("Eluding Police", "Attempting to elude police", "Hindering apprehension"):
        assert normalize.categorize(wording, category_map, strict=True)["categories"] == [
            "Obstruction"
        ]


def test_an_additive_nature_update_keeps_the_offense_it_added_to(category_map):
    """CSA 88641/ RUPD 26-035871 -- "Simple Assault, Nature updated, Burglary".

    Narrative: "another student entered their room and initiated a physical altercation."
    Both offenses happened; the amendment added Burglary rather than withdrawing the
    assault. Stephen's decision, 2026-10-30.

    The row reaches this reading because it is one comma-fused token, so the map decides
    its categories and the supersession step never sees it. The semicolon form still
    reads as a replacement, and that is deliberate -- supersession exists to stop one
    incident being counted as both a simple and an aggravated assault. This test pins
    both halves of that asymmetry so neither can drift without the other failing.
    """
    additive = normalize.categorize(
        "Simple Assault, Nature updated, Burglary", category_map, strict=True
    )
    assert set(additive["categories"]) == {"Simple assault", "Burglary"}
    assert not additive["reclassified_from"]

    # The semicolon form is still a reclassification, and the marker is still a marker.
    replaced = normalize.categorize(
        "Simple Assault; Nature updated; Burglary", category_map, strict=True
    )
    assert replaced["categories"] == ["Burglary"]
    assert replaced["reclassified_from"] == ["Simple assault"]


def test_the_three_tokens_that_broke_the_2026_11_02_run(category_map, disposition_map):
    """Two comma-fused Nature tokens and a disposition, of which the traceback named one.

    Each fused token is asserted alongside the standalone wording it is built from. The
    standalone entries are the point: a new spelling that only ever arrives fused still
    breaks the build the first time Rowan logs it alone, and that was the whole shape of
    the 2026-10-30 run (`Eluding Police`).
    """
    # RUPD 26-034981.
    assert set(
        normalize.categorize(
            "DWI, Possession of open alcohol in a vehicle.", category_map, strict=True
        )["categories"]
    ) == {"DWI", "Alcohol violation"}
    # The trailing period is noise: fold_token strips it, so both spellings agree.
    assert normalize.categorize(
        "Possession of open alcohol in a vehicle", category_map, strict=True
    )["categories"] == ["Alcohol violation"]

    # RUPD 26-036090. Read from the Nature cell: the narrative does not mention the
    # officer, but Rowan classified the row that way and the archive records that.
    assert set(
        normalize.categorize(
            "Disorderly conduct, Possession of Illegal drug, Assault on Police Officer",
            category_map,
            strict=True,
        )["categories"]
    ) == {"Disorderly conduct", "Drug offense", "Assault on an officer"}
    # The fourth wording agrees with the three already mapped.
    for wording in ("Assault on Police Officer", "Assault on Officer", "Assault on a police officer"):
        assert normalize.categorize(wording, category_map, strict=True)["categories"] == [
            "Assault on an officer"
        ]
    assert normalize.categorize("Possession of Illegal drug", category_map, strict=True)[
        "categories"
    ] == ["Drug offense"]

    # RUPD 26-034742 -- a whiteboard that turned out never to have been stolen. The same
    # finding as "unfounded by officer", which the row also carries, so the flag set does
    # not grow. Emphatically not a recovery: counting it as one would overstate how often
    # stolen property comes back.
    row = normalize.disposition_flags(
        "Open/Active; Disposition updated; Unfounded by officer; Property not stolen",
        disposition_map,
        strict=True,
    )
    assert "unfounded" in row["flags"]
    assert "property_recovered" not in row["flags"]
    assert normalize.disposition_flags("Property not stolen", disposition_map, strict=True)[
        "flags"
    ] == ["unfounded"]


def test_the_five_disposition_tokens_that_broke_the_2026_11_04_run(disposition_map):
    """Five unmapped Disposition tokens, of which the traceback named one.

    All five are dispositions; this is the first run whose whole batch was. Two are
    spelling drift, one is a new enforcement instrument, one is a new outcome, and one is
    a mistyped separator that hides an audit marker inside a token.
    """
    # RUPD 26-036438 -- "Building trespassing warning issued". The twelfth wording for
    # this one outcome; "building trespass warning issued" was already mapped, and only
    # the -ing differs.
    assert normalize.disposition_flags(
        "Building trespassing warning issued", disposition_map, strict=True
    )["flags"] == ["trespass_notice"]

    # RUPD 26-035296 -- "Subject arrested (student)". Follows "student arrested" and
    # "non-student arrested": the affiliation belongs in student_flag, not in a flag of
    # its own, or arrests split across two series and undercount in both.
    for wording in ("Subject arrested (student)", "Student arrested", "Non-student arrested"):
        assert normalize.disposition_flags(wording, disposition_map, strict=True)["flags"] == [
            "arrested"
        ]

    # RUPD 26-036477 -- "Closed; Subject issued citation", a non-student ticketed for an
    # open container in a vehicle. In New Jersey the citation and the summons are the same
    # instrument, so this carries summons_issued rather than a flag of its own.
    assert set(
        normalize.disposition_flags("Closed; Subject issued citation", disposition_map, strict=True)[
            "flags"
        ]
    ) == {"closed", "summons_issued"}

    # CSA 87673 and CSA 87745 -- "Reporting party not responsive to RUPD outreach". Its
    # own flag, NOT rp_declined: declining is a choice the reporting party communicated,
    # while this says only that RUPD's follow-up went unanswered. Both rows are sexual
    # assault reports, and folding them together would publish the claim that the people
    # who made them declined to pursue the case.
    unresponsive = normalize.disposition_flags(
        "Reporting party not responsive to RUPD outreach", disposition_map, strict=True
    )
    assert unresponsive["flags"] == ["rp_unresponsive"]
    assert "rp_declined" not in unresponsive["flags"]

    # CSA 87745 -- a colon where every other row uses a semicolon, which fuses the
    # "Disposition updated" marker to the token before it. Its sibling CSA 87673, logged
    # a day earlier with the same disposition and the same wording, used the semicolon.
    # The fused token is therefore an audit_marker carrying no flags of its own, so both
    # rows publish the same outcome.
    colon = normalize.disposition_flags(
        "Incident not reported to RUPD; Addressed by University Department: Disposition updated; "
        "Closed; Reporting party not responsive to RUPD outreach",
        disposition_map,
        strict=True,
    )
    semicolon = normalize.disposition_flags(
        "Incident not reported to RUPD; Addressed by University Department; Disposition updated; "
        "Closed; Reporting party not responsive to RUPD outreach",
        disposition_map,
        strict=True,
    )
    assert colon["flags"] == semicolon["flags"] == ["closed", "rp_unresponsive"]
    # The marker fires in both, so neither row still claims to be unreported to RUPD.
    assert colon["disposition_amended"] and semicolon["disposition_amended"]
    assert "not_reported_to_rupd" not in colon["flags"]


def test_the_five_tokens_that_broke_the_2026_11_06_run(category_map, disposition_map):
    """Three Nature tokens and two dispositions, of which the traceback named one.

    Every one is settled by an entry already in the maps. None of them needed a new
    editorial call, which is the argument for sweeping the whole feed rather than adding
    the token the traceback happened to name.
    """
    # RUPD 26-036700 -- "Motor Vehicle Theft (Electric Scooter), Theft", comma-fused.
    # The standalone token is already mapped to Motor vehicle theft on the grounds that
    # New Jersey classes e-scooters as motor vehicles, so the fused form must agree or
    # the same offense lands in two different series depending on the separator Rowan
    # typed. It carries Theft as well because the narrative has two items taken -- the
    # scooter and its lock -- and Rowan named both offenses.
    scooter = normalize.categorize(
        "Motor Vehicle Theft (Electric Scooter), Theft", category_map, strict=True
    )
    assert set(scooter["categories"]) == {"Motor vehicle theft", "Theft"}
    assert normalize.categorize(
        "Motor Vehicle Theft (Electric Scooter)", category_map, strict=True
    )["categories"] == ["Motor vehicle theft"]

    # RUPD 26-035942 -- the fourth comma-fused DWI/open-container pairing. Both halves
    # were already mapped standalone; only this combination was new.
    assert set(
        normalize.categorize(
            "DWI, Possession of open container of alcohol in vehicle", category_map, strict=True
        )["categories"]
    ) == {"DWI", "Alcohol violation"}

    # RUPD 26-035935 -- "Possession of open container of marijuana in vehicle". Drug
    # offense, not Alcohol violation, following its CDS siblings: the UCR definitions
    # Clery rests on count liquor and drug violations separately, so filing cannabis as
    # alcohol would inflate one series and undercount the other. "marijuana" is simply a
    # plainer word for the CDS the existing tokens name.
    assert normalize.categorize(
        "Possession of open container of marijuana in vehicle", category_map, strict=True
    )["categories"] == ["Drug offense"]
    assert normalize.categorize(
        "Possession of open container CDS (prohibited drug) in vehicle", category_map, strict=True
    )["categories"] == ["Drug offense"]

    # RUPD 26-036423 -- two dispositions on one row. "Addresses" is a typo for
    # "Addressed", which fold_token cannot bridge, and the trespass token is the
    # thirteenth wording of one outcome.
    row = normalize.disposition_flags(
        "Closed; Subject issued building trespass warning; Addresses by University Department",
        disposition_map,
        strict=True,
    )
    assert set(row["flags"]) == {"closed", "trespass_notice", "referred_university"}


def test_the_six_tokens_that_broke_the_2026_11_09_run(category_map, disposition_map):
    """Two Nature tokens and four dispositions. The traceback named one.

    Five are settled by entries already in the maps. The sixth, a guardian
    notification, is the only new editorial call in the batch.
    """
    # RUPD 26-036907 -- one row carrying three of the six tokens. Rowan wrote the
    # Nature as a proper semicolon-separated pair, so both halves tokenize cleanly and
    # both were simply absent.
    pair = normalize.categorize(
        "Underage consumption of alcohol; Possession of open alcohol container",
        category_map,
        strict=True,
    )
    assert pair["categories"] == ["Alcohol violation"]
    # Both already exist in longer wordings: "Alcohol Violation (Underage Consumption)"
    # and "Open alcohol container". Same offense, so the pair collapses to one category
    # rather than double-counting a single incident in the Alcohol violation series.
    assert normalize.categorize(
        "Underage consumption of alcohol", category_map, strict=True
    )["categories"] == ["Alcohol violation"]
    assert normalize.categorize(
        "Possession of open alcohol container", category_map, strict=True
    )["categories"] == ["Alcohol violation"]

    # The disposition on that same row. "notified a guardian" gets its own flag:
    # following the rule set when "closed two non-student juveniles charged" was added,
    # a token is mapped to every outcome it names, and a parent being told is an action
    # Rowan published that no existing flag records.
    guardian = normalize.disposition_flags(
        "Closed; Subject issued one citation and notified a guardian",
        disposition_map,
        strict=True,
    )
    assert set(guardian["flags"]) == {"closed", "summons_issued", "guardian_notified"}
    # NOT juvenile_involved. Rowan notifies the parents of students under 21 for alcohol
    # violations; a juvenile is under 18. The map only ever takes juvenile_involved from
    # a token that says so itself, so inferring it from "guardian" would file college
    # sophomores in the juvenile series.
    assert "juvenile_involved" not in guardian["flags"]

    # RUPD 26-036865 -- two outcomes fused with "and", like "subject issued summons and
    # trespass notice" before it. Both halves are mapped alone.
    assert set(
        normalize.disposition_flags(
            "Closed; Subject issued citation and trespass warning", disposition_map, strict=True
        )["flags"]
    ) == {"closed", "summons_issued", "trespass_notice"}

    # RUPD 26-036099 -- "Subject referred to Dean of Students", the dean's office named
    # without the "Closed" prefix that "closed referred to dean of students" carries.
    assert normalize.disposition_flags(
        "Subject referred to Dean of Students", disposition_map, strict=True
    )["flags"] == ["referred_university"]

    # GEN 88975/ RUPD 26-036498 -- the token the traceback named, on the November
    # sexual assault record that was renumbered from GEN 88955. "by Detective" earns no
    # flag of its own: the map already folds "unfounded by officer" to plain `unfounded`,
    # so who made the determination is not carried either way.
    fondling = normalize.disposition_flags(
        "Incident not reported to RUPD; Addressed by University Department; "
        "Disposition updated; Closed; Incident was Unfounded by Detective",
        disposition_map,
        strict=True,
    )
    assert "unfounded" in fondling["flags"]
    assert normalize.disposition_flags(
        "Incident was Unfounded by Detective", disposition_map, strict=True
    )["flags"] == ["unfounded"]
    # Rowan put "Disposition updated" in the MIDDLE of that string, so the two tokens
    # before it are read as withdrawn and never reach the page. Documenting the
    # behaviour, not endorsing it: see the note in METHODOLOGY.md.
    assert set(fondling["flags"]) == {"closed", "unfounded"}
    assert set(fondling["superseded_flags"]) == {"not_reported_to_rupd", "referred_university"}


def test_the_two_tokens_that_broke_the_2026_11_11_run(category_map, disposition_map):
    """One Nature token and one Disposition token, both from October rows.

    Both are wording variants of entries already in the maps, and neither needed a new
    editorial call.
    """
    # GEN 88817 -- "Domestic Violence, Harassment, Stalking", comma-fused. The same three
    # offenses already arrive together inside a five-offense token on RUPD 26-035474/
    # CSA 88642, and "Harassment, Stalking" is mapped as a pair, so the only new thing
    # here is the combination.
    assert set(
        normalize.categorize(
            "Domestic Violence, Harassment, Stalking", category_map, strict=True
        )["categories"]
    ) == {"Domestic violence", "Harassment", "Stalking"}
    # Stalking stays its own category rather than folding into Harassment: it is a
    # separate VAWA offense that Clery requires be counted separately.
    assert normalize.categorize("Stalking", category_map, strict=True)["categories"] == ["Stalking"]

    # RUPD 26-036073 -- "Reporting parties provided with citizens complaint info." The
    # third wording of one outcome, after the singular and plural forms with the
    # apostrophe. fold_token drops the trailing period but cannot add "with" or remove an
    # apostrophe, so the variant needs its own row.
    assert normalize.disposition_flags(
        "Reporting parties provided with citizens complaint info.", disposition_map, strict=True
    )["flags"] == ["rp_referred_to_complaint"]


def test_the_two_tokens_that_broke_the_2026_11_14_run(category_map, disposition_map):
    """Both tokens come from one row: RUPD 26-037406/ CSA 89543, a domestic
    violence arrest at an off-campus apartment on 11/11/26.

    Neither needed a new editorial call. Both are settled by entries already in
    the maps -- one by a shortened statutory label, one by an "and" fusion.
    """
    # The Nature cell is a clean semicolon triple, so the two mapped offenses tokenize
    # fine and only "Weapons Law" was absent. Asserting the whole cell keeps the other
    # two pinned: a weapon charge must not swallow the false imprisonment count.
    assert set(
        normalize.categorize(
            "Domestic Violence; False Imprisonment; Weapons Law", category_map, strict=True
        )["categories"]
    ) == {"Domestic violence", "False imprisonment", "Weapons offense"}
    # "Weapons Law Violation" is already mapped. This is the same statutory label with
    # the last word dropped, and fold_token only normalizes case, whitespace and a
    # trailing period -- it cannot remove a word -- so the shorter form needs its own row.
    assert normalize.categorize("Weapons Law", category_map, strict=True)["categories"] == [
        "Weapons offense"
    ]

    # "Closed; Non-student arrested and trespass notice issued" -- two outcomes fused
    # with "and", like "subject issued citation and trespass warning" before it. Both
    # halves are already mapped standalone ("non-student arrested", "trespass notice
    # issued"), so the fusion is the only new thing.
    assert normalize.disposition_flags(
        "Closed; Non-student arrested and trespass notice issued", disposition_map, strict=True
    )["flags"] == ["closed", "arrested", "trespass_notice"]
    # The affiliation is deliberately absent from the flags. student_flag is derived
    # separately, and a non_student_arrested flag would split one outcome across two
    # series and undercount arrests in both -- the same reasoning recorded at
    # "non-student arrested" and "student arrested" in the map.
    assert normalize.disposition_flags(
        "Non-student arrested and trespass notice issued", disposition_map, strict=True
    )["flags"] == normalize.disposition_flags(
        "Subject arrested; Trespass notice issued", disposition_map, strict=True
    )["flags"]


def test_the_three_tokens_that_broke_the_2026_11_17_run(category_map, disposition_map):
    """One Nature token and two dispositions, from three different rows across
    two months. The traceback named one.

    All three are settled by entries already in the maps: a weapons offense
    written as a sentence, a missing semicolon, and a fourth spelling of the
    citizen's-complaint outcome.
    """
    # RUPD 26-037722 -- "Possession of an illegal weapon". Narrative: RUPD arrested a
    # non-student carrying metal knuckles, which New Jersey prohibits outright
    # (N.J.S.A. 2C:39-3e). Same offense as "Weapons Law Violation" and its
    # spring-loaded-knife variant above, written as a sentence instead of a statute name.
    assert normalize.categorize(
        "Possession of an illegal weapon", category_map, strict=True
    )["categories"] == ["Weapons offense"]

    # RUPD 26-031375 -- "Open/Active; Updated; Closed Three non-student juveniles
    # charged". The semicolon after "Closed" is missing, exactly as in "closed two
    # non-student juveniles charged" from 2026-10-14, so the count word is the only
    # difference. juvenile_involved comes from the token's own wording; the affiliation
    # does not become a flag, for the reason recorded at "non-student arrested".
    assert normalize.disposition_flags(
        "Closed Three non-student juveniles charged", disposition_map, strict=True
    )["flags"] == ["closed", "charged", "juvenile_involved"]
    # "Updated" is an audit marker, so the whole cell splits there: Open/Active is
    # superseded and the charge is the standing outcome. Pinned because a positional
    # split is easy to break.
    whole = normalize.disposition_flags(
        "Open/Active; Updated; Closed Three non-student juveniles charged",
        disposition_map,
        strict=True,
    )
    assert whole["flags"] == ["closed", "charged", "juvenile_involved"]
    assert "open_active" not in whole["flags"]

    # RUPD 26-037996/ CSA 89741, 89747 -- "Reporting parties provided with citizen's
    # complaint info." The fourth spelling of one outcome. The apostrophe-less form of
    # this exact phrasing was mapped on 2026-11-11; fold_token cannot add or remove an
    # apostrophe, so each spelling needs its own row.
    assert normalize.disposition_flags(
        "Reporting parties provided with citizen's complaint info.",
        disposition_map,
        strict=True,
    )["flags"] == ["rp_referred_to_complaint"]


def test_the_three_tokens_that_broke_the_2026_11_24_run(category_map, disposition_map):
    """One Nature token on two rows and two dispositions, all from November.
    The traceback named one.

    All three are settled by entries already in the maps: a comma fusion of two
    mapped offenses, and the last two gaps in the trespass-notice grid.
    """
    # RUPD 26-038127 and RUPD 26-038492 -- "Fraud, Theft", comma-fused. Both halves are
    # mapped standalone, and both rows are the same check-fraud scam: a student was
    # induced to transfer money. Two categories, because the fraud and the loss are
    # separate Clery counts, not one offense described twice.
    assert set(
        normalize.categorize("Fraud, Theft", category_map, strict=True)["categories"]
    ) == {"Fraud", "Theft"}

    # RUPD 26-038915 -- "Closed; Trespass notices issued". The plural-notice corner of
    # the trespass grid (trespass/trespassing x notice/warning x singular/plural), which
    # was the one combination still missing: "trespass notice issued" and "trespass
    # warnings issued" were both already mapped.
    assert normalize.disposition_flags(
        "Trespass notices issued", disposition_map, strict=True
    )["flags"] == ["trespass_notice"]

    # RUPD 26-038783 -- "Open/Active; Disposition updated; Closed; Non-student issued
    # trespass notice". Another wording of the same outcome, with the affiliation in
    # front. The affiliation does not become a flag, for the reason recorded at
    # "non-student arrested" and "student arrested".
    assert normalize.disposition_flags(
        "Non-student issued trespass notice", disposition_map, strict=True
    )["flags"] == ["trespass_notice"]
    # The audit marker splits the whole cell, so the standing outcome is the closure and
    # the notice, with Open/Active superseded.
    assert normalize.disposition_flags(
        "Open/Active; Disposition updated; Closed; Non-student issued trespass notice",
        disposition_map,
        strict=True,
    )["flags"] == ["closed", "trespass_notice"]


def test_the_three_tokens_that_broke_the_2026_12_03_run(category_map, disposition_map):
    """Two Nature tokens and one disposition. The traceback named one.

    The run died on the December token, so fixing only what the traceback printed
    would have left the November pair to break the next two runs. None of the three is
    a new editorial decision.
    """
    # GPD 26-039658 -- "Providing false ID; Hindering apprehension". "Providing False
    # Identification" with the last word abbreviated. fold_token normalizes case,
    # whitespace and a trailing period but cannot expand "ID", so the short form needs
    # its own row.
    assert set(
        normalize.categorize(
            "Providing false ID; Hindering apprehension", category_map, strict=True
        )["categories"]
    ) == {"Providing false identification", "Obstruction"}

    # RUPD 26-039115 -- "Defiant Trespassing; Obstruction; Hindering Apprehension;
    # Possession of a False ID". Possession rather than providing, already settled at
    # "Possessing false ID": the category covers the document, not the act of handing it
    # over. Hindering Apprehension also arrives capitalised here and lowercase in the
    # December row above; both must fold to the same entry.
    assert set(
        normalize.categorize(
            "Defiant Trespassing; Obstruction; Hindering Apprehension; "
            "Possession of a False ID",
            category_map,
            strict=True,
        )["categories"]
    ) == {"Trespassing", "Obstruction", "Providing false identification"}

    # All five spellings of the false-ID offense land on one category. Splitting them
    # would undercount it five ways.
    for token in (
        "Providing False Identification",
        "Possessing false ID",
        "Providing false ID",
        "Possession of a False ID",
        "Displaying false vehicle documentation (license plate)",
    ):
        assert normalize.categorize(token, category_map, strict=True)["categories"] == [
            "Providing false identification"
        ], token

    # RUPD 26-039532 CAD, 26-039573/ CSA 90285/ GEN 90382 -- "Closed; Reporting party
    # provided with resources and citizen's complaint info.; Addressed by University
    # Department; TRO Issued". Two outcomes fused with "and" where the convention is a
    # semicolon. Both halves are mapped standalone, so the fused token carries BOTH
    # flags: either one alone drops a real outcome from a domestic-violence row.
    assert normalize.disposition_flags(
        "Reporting party provided with resources and citizen's complaint info.",
        disposition_map,
        strict=True,
    )["flags"] == ["rp_provided_resources", "rp_referred_to_complaint"]

    # The fused token must agree with the two-token form Rowan uses elsewhere.
    assert set(
        normalize.disposition_flags(
            "Reporting party provided resources; "
            "Reporting party provided citizen's complaint info",
            disposition_map,
            strict=True,
        )["flags"]
    ) == set(
        normalize.disposition_flags(
            "Reporting party provided with resources and citizen's complaint info.",
            disposition_map,
            strict=True,
        )["flags"]
    )

    # The whole cell: no audit marker, so every outcome stands.
    assert set(
        normalize.disposition_flags(
            "Closed; Reporting party provided with resources and citizen's complaint "
            "info.; Addressed by University Department; TRO Issued",
            disposition_map,
            strict=True,
        )["flags"]
    ) == {
        "closed",
        "rp_provided_resources",
        "rp_referred_to_complaint",
        "referred_university",
        "tro_issued",
    }


def test_the_token_that_broke_the_2026_12_05_run(category_map):
    """One Nature token, on a row the 2026-12-03 fix had already touched.

    Rowan amended RUPD 26-039115 two days after it was first mapped, PREPENDING an
    offense to the Nature cell. The amendment carries no "Nature updated" marker, so
    this is additive: every category the row already had must survive alongside the new
    one. Reading it as a reclassification would drop four offenses, including the
    false-ID count added on 2026-12-03.
    """
    # The eighth spelling of the open-container drug token, differing from
    # "Possession of open container of marijuana in vehicle" only by the article.
    assert normalize.categorize(
        "Possession of open container of marijuana in a vehicle", category_map, strict=True
    )["categories"] == ["Drug offense"]

    # The amended cell in full. Five offenses, nothing superseded.
    amended = normalize.categorize(
        "Possession of open container of marijuana in a vehicle; Defiant Trespassing; "
        "Obstruction; Hindering Apprehension; Possession of a False ID",
        category_map,
        strict=True,
    )
    assert set(amended["categories"]) == {
        "Drug offense",
        "Trespassing",
        "Obstruction",
        "Providing false identification",
    }
    assert amended["reclassified_from"] == []
    assert amended["was_reclassified"] is False, (
        "no audit marker in the cell, so the prepended offense is an addition, "
        "not a reclassification"
    )

    # Every category the row carried before the amendment is still present afterwards.
    before = normalize.categorize(
        "Defiant Trespassing; Obstruction; Hindering Apprehension; "
        "Possession of a False ID",
        category_map,
        strict=True,
    )
    assert set(before["categories"]) <= set(amended["categories"])

    # All eight spellings of the open-container drug offense land on one category.
    # Cannabis stays a Drug offense and never an Alcohol violation: UCR counts liquor
    # and drug violations separately, so crossing them inflates one series and
    # undercounts the other.
    for token in (
        "Possession of open container of CDS (Illegal Drug) in a vehicle",
        "Possession of open container of CDS (Prohibited Drug) in a vehicle",
        "Possession of open container CDS (prohibited drug) in vehicle",
        "Possession of open container of marijuana in vehicle",
        "Possession of open container of marijuana in a vehicle",
    ):
        assert normalize.categorize(token, category_map, strict=True)["categories"] == [
            "Drug offense"
        ], token


def test_the_token_that_broke_the_2026_12_16_run(disposition_map):
    """One Disposition token: the citizen's-complaint outcome with "party" dropped.

    RUPD 26-041151, a December harassment/stalking report. The first token in this
    family to be missing a WORD rather than differing in punctuation or number, so no
    folding rule reaches it.
    """
    assert normalize.disposition_flags(
        "Reporting provided citizen's complaint info.", disposition_map, strict=True
    )["flags"] == ["rp_referred_to_complaint"]

    # All five spellings of the citizen's-complaint outcome agree. Splitting them would
    # undercount the one outcome that says a reporting party was routed to the
    # complaint process rather than to a police charge.
    for token in (
        "Reporting party provided citizen's complaint info",
        "Reporting parties provided citizen's complaint info",
        "Reporting parties provided with citizens complaint info",
        "Reporting parties provided with citizen's complaint info",
        "Reporting provided citizen's complaint info.",
    ):
        assert normalize.disposition_flags(token, disposition_map, strict=True)[
            "flags"
        ] == ["rp_referred_to_complaint"], token

    # The whole cell. No audit marker, so the closure, the referral and the university
    # referral all stand together.
    assert set(
        normalize.disposition_flags(
            "Closed; Reporting provided citizen's complaint info.; "
            "Addressed by University Department",
            disposition_map,
            strict=True,
        )["flags"]
    ) == {"closed", "rp_referred_to_complaint", "referred_university"}

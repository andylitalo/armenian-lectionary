"""The heading -> id drafter for a see's observance names (`dev/see_observance_names.py`) and
its register (`docs/verification/see-observance-names.tsv`).

The Օրացոյց texts are the publishers' and not committed, so the drafter's tests use
synthetic day texts and a synthetic catalog. The register is checked against the catalog
without the texts. Where the maintainer's Etchmiadzin folder is present
(``ORATSOYTS_ETCHMIADZIN``, the folder of ``<year>.txt``), the register is redrafted and
compared byte for byte.
"""
import collections
import datetime
import os
import sys
import unittest
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "dev"))

import see_observance_names as s  # noqa: E402
from armenian_lectionary import engine  # noqa: E402


def row(id_, hy, source_hy=None, is_comm="x", component_ids="", source_en=None):
    """A review-TSV row with the columns the drafter reads."""
    return {"id": id_, "approved_hy": hy, "source_hy": source_hy or hy, "is_comm": is_comm,
            "component_ids": component_ids, "source_en": source_en or id_ or hy}


CATALOG = s.Forms([
    row("basil", "Սրբոցն Բարսղի հայրապետին եւ եղբօր նորին Գրիգորի Նիւսացւոյն"),
    row("jonah", "Յիշատակ Յովնանու մարգարէին"),
    row("pomegranates", "Նռնօրհնէք", source_hy="Կաղանդ. տարեմուտ"),
    row("nativity_fast_day_3", "Գ օր Ս. Ծննդեան պահոց", is_comm=""),
    row("box", "Գիւտ տփոյ սրբուհւոյ Աստուածածնի"),
    row("belt", "Տօն գիւտի գօտւոյ Սրբուհւոյ Աստուածածնի"),
    row("james_and_simon", "Սրբոց առաքելոցն Յակովբայ եւ Շմաւոնի"),
    row("translators", "Սրբոց Թարգմանչաց վարդապետացն մերոց Մեսրովբայ եւ Եղիշէի: "
                       "Տօն ազգային"),
    row("cyricus", "Սրբոցն Կիրակոսի եւ մօրն Յուղիտայի"),
    row("vahan", "Սրբոյն Վահանայ Գողթնացւոյն"),
    row("wednesday_fast", "Պահք Չորեքշաբաթւոյ", source_hy="Պահք", is_comm=""),
    row("friday_fast", "Պահք Ուրբաթու", source_hy="Պահք", is_comm=""),
    row("", "Սրբոյն Միայն", source_en="Saint Alone"),
    row("", "Սրբոցն Կիրակոսի եւ մօրն Յուղիտայի — Սրբոյն Վահանայ Գողթնացւոյն",
        source_hy="Սրբոցն Կիրակոսի եւ մօրն Յուղիտայի եւ Վահանայ Գողթնացւոյն",
        component_ids="cyricus — vahan"),
])


def resolve(text):
    return s.resolve(text, collections.Counter([text]), CATALOG)


class TestFold(unittest.TestCase):
    def test_case_space_punctuation_and_the_ligature(self):
        self.assertEqual(s.fold("Յովհան նու`, Կարա-պետին."), s.fold("յովհաննուկարապետին"))
        self.assertEqual(s.fold("Սուրբ և Յոբ"), s.fold("ՍՈՒՐԲ ԵՒ ՅՈԲ"))

    def test_digits_do_not_count(self):
        self.assertEqual(s.fold("Ժողովոյն (381 թ.)"), "ժողովոյնթ")


class TestHeading(unittest.TestCase):
    def test_the_heading_ends_at_the_first_rubric(self):
        text = ("Ե օր Ս. Ծննդեան պահոց: Սրբոցն Բարսղի հայրապե տին: Օրհ. գձ. Որ համանման: "
                "Ճշ. ընթ. (Առակ. 11.2-11)")
        self.assertEqual(s.heading(text), ["Ե օր Ս. Ծննդեան պահոց", "Սրբոցն Բարսղի հայրապե տին"])

    def test_an_abbreviation_without_its_period_and_a_tone_open_a_rubric(self):
        self.assertEqual(s.heading("Յիշատակ Ա: Օրհ գձ. Որ համանման: Յիշատակ Բ"), ["Յիշատակ Ա"])
        self.assertEqual(s.heading("Յիշատակ Ա: աձ. Եր գես ցուք: Յիշատակ Բ"), ["Յիշատակ Ա"])

    def test_a_letter_spaced_cue_opens_a_rubric(self):
        self.assertEqual(s.heading("Բ կիր. Քառասնորդական Պահոց: Ի տե ղի Հանգս տեան: Ետուն"),
                         ["Բ կիր. Քառասնորդական Պահոց"])
        self.assertEqual(s.heading("Յիշատակ Ա: Աւտրն. Խա չե լու թեան: Երգ` Տրտմահաղորդ"),
                         ["Յիշատակ Ա"])

    def test_a_rubric_inside_a_component_cuts_it(self):
        self.assertEqual(s.heading("Սրբոյն Թէոդորոսի զօրավարին Օրհ. Ապշ. գկ. Քրիստոս"),
                         ["Սրբոյն Թէոդորոսի զօրավարին"])

    def test_the_fast_word_is_kept_as_a_component(self):
        self.assertEqual(s.heading("Պահք: Սրբոյն Ա: Օրհ. գկ. Բ"), ["Պահք", "Սրբոյն Ա"])

    def test_a_running_head_and_a_part_with_no_letter_are_left_out(self):
        self.assertEqual(s.heading("ՅՈՒ ՆՈՒԱՐ Մասնատուփ: .: Յիշատակ Ա: Օրհ. Բ"), ["Յիշատակ Ա"])

    def test_2013s_dash_is_read_as_the_ligature(self):
        self.assertEqual(s.heading("Սրբոցն Ա — Բ: Օրհ. Գ"), ["Սրբոցն Ա եւ Բ"])

    def test_a_position_label_running_on_into_a_feast_is_two_components(self):
        self.assertEqual(s.heading("Ե կիր. Տօն Երեւման Ս. Խաչի: Օրհ. Ա"),
                         ["Ե կիր", "Տօն Երեւման Ս. Խաչի"])


class TestNotes(unittest.TestCase):
    def test_the_remembrance_of_the_dead_and_a_barekendan_after_the_rubrics(self):
        text = ("Բ օր Ս. Ծննդեան: Օրհ. դկ. Այսօր: Ճշ. ընթ. (Գործ. 6.8-8.2): ՅԻ ՇԱ ՏԱԿ ՄԵ ՌԵ "
                "ԼՈՑ Յերեկոյին` Քրզ. Մայր: Բարեկենդան Ս. Յակովբայ պահոց, բայց տօնք լինին:")
        self.assertEqual(s.notes(text), ["ՅԻՇԱՏԱԿ ՄԵՌԵԼՈՑ", "Բարեկենդան Ս. Յակովբայ պահոց"])
        self.assertEqual(s.day_components(text), ["Բ օր Ս. Ծննդեան", "ՅԻՇԱՏԱԿ ՄԵՌԵԼՈՑ",
                                                  "Բարեկենդան Ս. Յակովբայ պահոց"])

    def test_a_note_the_heading_holds_is_not_repeated(self):
        self.assertEqual(s.day_components("ԲՈՒՆ ԲԱՐԵԿԵՆԴԱՆ: Օրհ. Ա"), ["ԲՈՒՆ ԲԱՐԵԿԵՆԴԱՆ"])
        self.assertEqual(s.day_components("Բարեկենդան Ա պահոց: Օրհ. Բ"), ["Բարեկենդան Ա պահոց"])


class TestKind(unittest.TestCase):
    def test_positions_and_fasts(self):
        for c in ("Գ օր Ս. Ծննդեան պահոց", "ԽԱ. օր Յինանց", "Ա կիր. զկնի Ս. Ծննդեան",
                  "Ե Կիր. Քառասնորդական Պահոց (Դատաւորին)", "Զ կիր"):
            self.assertEqual(s.kind_of(c), "position", c)
        self.assertEqual(s.kind_of("Պահք"), "fast")
        self.assertEqual(s.kind_of("Սկիզբն պահոց"), "fast")
        for c in ("Սրբոյն Ա", "Աւագ Երկուշաբթի", "Ս. ՅԱՐՈՒԹԻՒՆ"):
            self.assertIsNone(s.kind_of(c), c)


class TestResolve(unittest.TestCase):
    def test_exact_and_fold(self):
        self.assertEqual(resolve("Յիշատակ Յովնանու մարգարէին"), ("jonah", "exact", ""))
        self.assertEqual(resolve("ՅԻՇԱՏԱԿ Յովնանու մարգա րէին"), ("jonah", "fold", ""))

    def test_a_variant_printed_exactly_makes_the_row_exact(self):
        variants = collections.Counter({"Յիշատակ Յովնանու մարգա րէին": 3,
                                        "Յիշատակ Յովնանու մարգարէին": 1})
        self.assertEqual(s.resolve("Յիշատակ Յովնանու մարգա րէին", variants, CATALOG)[1], "exact")

    def test_source_hy_is_a_form(self):
        self.assertEqual(resolve("Կաղանդ, Տարեմուտ"), ("pomegranates", "fold", ""))

    def test_a_joined_rows_halves_and_whole(self):
        self.assertEqual(resolve("Սրբոյն Վահանայ Գողթնացւոյն")[0], "vahan")
        self.assertEqual(resolve("Սրբոցն Կիրակոսի եւ մօրն Յուղիտայի եւ Վահանայ Գողթնացւոյն"),
                         ("cyricus — vahan", "exact", ""))

    def test_a_form_of_two_ids_is_ambiguous(self):
        self.assertEqual(resolve("Պահք Չորեքշաբաթւոյ")[0], "wednesday_fast")
        ident, match, note = s.resolve("Պահք", collections.Counter(["Պահք"]), CATALOG)
        self.assertEqual((ident, match), ("", "fast"))

    def test_an_id_less_row_is_named(self):
        self.assertEqual(resolve("Սրբոյն Միայն"),
                         ("", "none", "the id-less review row «Saint Alone»"))

    def test_a_position_resolves_for_reference(self):
        self.assertEqual(resolve("Գ օր Ս. Ծնն դեան պահոց"),
                         ("nativity_fast_day_3", "position", "resolves (fold)"))
        self.assertEqual(resolve("Դ օր Ս. Ծննդեան պահոց"), ("", "position", ""))

    def test_near_is_proposed(self):
        ident, match, note = resolve("Սրբոցն Բարսղի հայրապետին եւ եղբօր իւրոյ Գրիգորի Նիւսացւոյն")
        self.assertEqual((ident, match), ("basil", "proposed"))
        self.assertTrue(note.startswith("near 0.9"), note)

    def test_the_same_words_in_another_order(self):
        self.assertEqual(resolve("Սրբոցն Յակովբայ եւ Շմա ւօնի առաքելոցն")[:2],
                         ("james_and_simon", "proposed"))

    def test_a_catalog_form_it_begins(self):
        self.assertEqual(resolve("Սրբոց թարգմանչաց վարդա պետացն մերոց` Մեսրովբայ եւ Եղիշէի"),
                         ("translators", "proposed", "a catalog form begins with it"))

    def test_two_proposals_that_disagree_leave_the_id_empty(self):
        ident, match, note = resolve("Տօն գիւտի տփոյ Սրբուհւոյ Աստուածածնի")
        self.assertEqual((ident, match), ("", "proposed"))
        self.assertIn("ambiguous: belt | box", note)

    def test_a_split_into_catalog_names(self):
        ident, match, note = resolve("Յիշատակ Յովնանու մարգարէին, Սրբոյն Վահանայ Գողթնացւոյն")
        self.assertEqual((ident, match), ("jonah — vahan", "proposed"))
        self.assertTrue(note.startswith("split into 2 names"), note)

    def test_nothing_near(self):
        self.assertEqual(resolve("Սկիզբն Յարութեան Կիւրակէից"), ("", "none", ""))


class TestDraft(unittest.TestCase):
    def seen(self, *days):
        eds = {2026: [{"date": datetime.date(2026, 1, i + 1), "text": t}
                      for i, t in enumerate(days)],
               2027: [{"date": datetime.date(2027, 1, 1), "text": days[0]}]}
        return s.components(eds)

    def test_one_row_per_fold_with_its_counts(self):
        rows = s.draft_rows(self.seen("Յիշատակ Յովնանու մարգա րէին: Օրհ. Ա",
                                      "Յիշատակ Յովնանու մարգարէին: Օրհ. Ա"), CATALOG, [])
        self.assertEqual(len(rows), 1)
        self.assertEqual({k: rows[0][k] for k in ("editions", "days", "first", "id", "match",
                                                  "check")},
                         {"editions": "2", "days": "3", "first": "2026-01-01", "id": "jonah",
                          "match": "exact", "check": "auto"})

    def test_review_rows(self):
        rows = s.draft_rows(self.seen("Սկիզբն Յարութեան Կիւրակէից: Օրհ. Ա"), CATALOG, [])
        self.assertEqual((rows[0]["match"], rows[0]["check"]), ("none", "review"))

    def test_a_decided_row_is_kept_on_a_redraft(self):
        decided = {"text": "Սկիզբն Յարութեան Կիւրակէից", "editions": "9", "days": "9",
                   "first": "2013-05-26", "id": "", "match": "none", "check": "decided",
                   "note": "names no observance"}
        gone = dict(decided, text="Յիշատակ Ոչ", first="2013-02-01")
        rows = s.draft_rows(self.seen("Սկիզբն Յարութեան Կիւ րակէից: Օրհ. Ա"), CATALOG,
                            [decided, gone])
        self.assertEqual([(r["text"], r["check"], r["note"], r["days"]) for r in rows],
                         [("Սկիզբն Յարութեան Կիւ րակէից", "decided", "names no observance",
                           "2"),
                          ("Յիշատակ Ոչ", "decided", "names no observance", "0")])

    def test_render_round_trips(self):
        rows = s.draft_rows(self.seen("Յիշատակ Յովնանու մարգարէին: Պահք: Օրհ. Ա"), CATALOG, [])
        text = s.render(rows)
        self.assertTrue(text.startswith("\t".join(s.COLUMNS) + "\n"))
        self.assertEqual(len(text.splitlines()), 3)


class TestSeeIds(unittest.TestCase):
    REGISTER = {s.fold(r["text"]): r for r in [
        {"text": "Յիշատակ Ա", "id": "jonah", "match": "fold", "check": "auto"},
        {"text": "Յիշատակ Բ", "id": "vahan", "match": "proposed", "check": "review"},
        {"text": "Յիշատակ Գ", "id": "", "match": "none", "check": "decided"},
        {"text": "Պահք", "id": "", "match": "fast", "check": "auto"},
        {"text": "Գ օր Ս. Ծննդեան պահոց", "id": "nativity_fast_day_3", "match": "position",
         "check": "auto"},
    ]}

    def test_only_resolved_commemorations(self):
        heads = ["Պահք", "Գ օր Ս. Ծննդեան պահոց", "Յիշատակ Ա", "Յիշատակ Բ", "Յիշատակ Գ",
                 "Յիշատակ Դ"]
        self.assertEqual(s.see_ids(heads, self.REGISTER, CATALOG),
                         (["jonah"], ["Յիշատակ Բ", "Յիշատակ Դ"]))
        self.assertEqual(s.see_ids(heads, self.REGISTER, CATALOG, accept_proposed=True),
                         (["jonah", "vahan"], ["Յիշատակ Դ"]))

    def test_the_excluded_ids_are_the_engines(self):
        self.assertIn("second_sunday_of_great_lent", s.position_ids())
        self.assertIn("twenty_fourth_day_of_great_lent", s.position_ids())
        self.assertNotIn("palm_sunday", s.position_ids())
        self.assertEqual(s.dated_ids(), {"blessing_of_the_pomegranates",
                                         "remembrance_of_the_armenian_genocide"})


class TestTheRegister(unittest.TestCase):
    """The committed register, without the texts."""

    @classmethod
    def setUpClass(cls):
        cls.rows = s.read()

    def test_it_is_present_with_its_columns(self):
        self.assertTrue(self.rows)
        self.assertEqual(tuple(self.rows[0]), s.COLUMNS)

    def test_one_row_per_fold(self):
        folds = [s.fold(r["text"]) for r in self.rows]
        self.assertEqual(len(folds), len(set(folds)))

    def test_match_and_check_agree(self):
        for r in self.rows:
            if r["check"] == "decided":
                continue
            want = "review" if r["match"] in ("proposed", "none") else "auto"
            self.assertEqual(r["check"], want, r["text"])
            self.assertIn(r["match"], ("exact", "fold", "proposed", "none", "position", "fast"))

    def test_every_id_is_in_the_catalog(self):
        for r in self.rows:
            for i in filter(None, r["id"].split(s.SEP)):
                self.assertIn(i, engine._OBSERVANCE_CATALOG, r["text"])

    def test_an_auto_row_is_what_the_drafter_resolves_now(self):
        forms = s.Forms.load()
        for r in self.rows:
            if r["check"] == "auto" and r["match"] in s.SERVED:
                self.assertEqual(s.resolve(r["text"], collections.Counter([r["text"]]),
                                           forms)[0], r["id"], r["text"])

    def test_no_row_is_a_rubric(self):
        for r in self.rows:
            self.assertFalse(s._opens_rubric(r["text"]), r["text"])
            self.assertEqual(s.heading(r["text"])[:1], [r["text"]], r["text"])


DIR = os.environ.get("ORATSOYTS_ETCHMIADZIN")


@unittest.skipUnless(DIR and os.path.isdir(DIR),
                     "set ORATSOYTS_ETCHMIADZIN to the maintainer's Էջմիածին folder")
class TestTheRegisterIsTheDraft(unittest.TestCase):
    def test_a_redraft_is_the_register(self):
        self.assertEqual(s.draft(Path(DIR)), s.REGISTER.read_text(encoding="utf-8"),
                         "run python dev/see_observance_names.py --draft DIR and review the diff")


if __name__ == "__main__":
    unittest.main()

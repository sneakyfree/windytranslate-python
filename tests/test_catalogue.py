import unittest

import windytranslate as wt
from windytranslate.cli import main

DATA = {"models": [
    {"id": "translate-en-de", "repo": "WindyTranslate/translate-en-de", "task": "translation", "name": "English to German",
     "src": "en", "tgt": "de", "licence": "CC-BY-4.0", "licenceStatus": "matches-upstream", "attribution": "Based on OPUS-MT",
     "notice": "NOTICE en-de", "library": "transformers", "score": {"chrf": 63.05, "band": "Excellent", "benchmark": "FLORES-200 dev"}},
    {"id": "translate-en-gem", "repo": "WindyTranslate/translate-en-gem", "task": "translation", "name": "English to Germanic",
     "srcLangs": ["en"], "tgtLangs": ["de", "nl"], "multiTarget": True, "licence": "Apache-2.0", "licenceStatus": "matches-upstream",
     "attribution": "x", "library": "transformers", "score": {"chrf": 55.0, "band": "Good"}},
    {"id": "translate-en-sw", "repo": "WindyTranslate/translate-en-sw", "task": "translation", "name": "English to Swahili",
     "src": "en", "tgt": "sw", "licence": "Apache-2.0", "licenceStatus": "", "attribution": "y", "library": "transformers", "score": None},
    {"id": "translate-hplt-en-sw", "repo": "WindyTranslate/translate-windy-hplt-en-sw", "task": "translation", "name": "x",
     "src": "en", "tgt": "sw", "licence": "CC-BY-4.0", "licenceStatus": "under-review", "attribution": "z", "library": "ctranslate2", "score": None},
    {"id": "translate-en-jap", "repo": "WindyTranslate/translate-en-jap", "task": "translation", "name": "bad", "src": "en", "tgt": "ja",
     "licence": "Apache-2.0", "licenceStatus": "matches-upstream", "attribution": "q", "library": "transformers",
     "score": {"chrf": 99.0}, "defect": "unusable"},
    {"id": "translate-en-de-copy", "repo": "WindyTranslate/translate-en-de-copy", "task": "translation", "name": "dup", "src": "en", "tgt": "de",
     "licence": "CC-BY-4.0", "licenceStatus": "matches-upstream", "attribution": "q", "library": "transformers",
     "score": {"chrf": 70.0}, "duplicateOf": "translate-en-de"},
    {"id": "listen-windy-core", "repo": "WindyWord/listen-windy-core", "task": "speech-recognition", "name": "ASR",
     "licence": "Apache-2.0", "licenceStatus": "matches-upstream", "attribution": "w"},
]}


class Catalogue(unittest.TestCase):
    def setUp(self):
        self.models = wt.catalogue(data=DATA)

    def test_best_scored_first_then_single_target(self):
        best = wt.find("en", "de", self.models)
        self.assertEqual(best.repo, "WindyTranslate/translate-en-de")
        self.assertEqual([m.id for m in wt.candidates("EN", "DE", self.models)], ["translate-en-de", "translate-en-gem"])

    def test_unscored_is_never_promoted_and_library_filter(self):
        self.assertIsNone(wt.find("en", "sw", self.models).chrf)
        self.assertEqual(wt.find("en", "sw", self.models, library="ctranslate2").library, "ctranslate2")

    def test_licence_flags_and_notice(self):
        m = wt.find("en", "de", self.models)
        self.assertTrue(m.licence_clear)
        self.assertEqual(m.notice, "NOTICE en-de")
        self.assertEqual(m.page, "https://windytranslate.com/models/translate-en-de")
        flagged = wt.find("en", "sw", self.models, library="ctranslate2")
        self.assertFalse(flagged.licence_clear)

    def test_defects_and_duplicates_are_never_returned(self):
        with self.assertRaises(LookupError):
            wt.find("en", "ja", self.models)
        self.assertNotIn("translate-en-de-copy", [m.id for m in wt.candidates("en", "de", self.models)])

    def test_code_case_does_not_matter(self):
        models = wt.catalogue(data={"models": [{"id": "translate-de-ZH", "repo": "r", "task": "translation", "src": "de", "tgt": "ZH"}]})
        for tgt in ("zh", "ZH"):
            self.assertEqual(wt.find("DE", tgt, models).id, "translate-de-ZH")

    def test_missing_pair_raises(self):
        with self.assertRaises(LookupError):
            wt.find("en", "xx", self.models)

    def test_speech_models_are_not_translation_candidates(self):
        self.assertTrue(all(m.task == "translation" for m in wt.candidates("en", "de", self.models)))

    def test_characters_a_model_cannot_read_are_named(self):
        from windytranslate.local import unreadable

        class Tok:
            unk_token_id = 1
            def tokenize(self, t): return ["\u2581" + w if w.isalpha() else w for w in t.split()]
            def convert_tokens_to_ids(self, t): return 1 if t in ("@", "€") else 7
        self.assertEqual(unreadable(Tok(), ["ana @ home", "pay € now @ once"]), "@ €")
        self.assertEqual(unreadable(Tok(), ["all fine"]), "")

    def test_a_title_a_date_or_an_initial_ends_no_sentence(self):
        from windytranslate.local import sentences
        for text, want in [
            ("Dr. Silva is here. Ask her.", ["Dr. Silva is here.", "Ask her."]), ("J. R. Smith came. He left.", ["J. R. Smith came.", "He left."]),
            ("Der Unterricht fällt ab der 4. Stunde aus. Danke.", ["Der Unterricht fällt ab der 4. Stunde aus.", "Danke."]), ("Wir landen am 14. Kannst du uns abholen?", ["Wir landen am 14.", "Kannst du uns abholen?"]), ("I am 5. He is 6.", ["I am 5.", "He is 6."]),
            ("Am 3. Oktober ist Feiertag. Alles ist zu.", ["Am 3. Oktober ist Feiertag.", "Alles ist zu."]), ("1. Open the app.", ["1. Open the app."]),
            ("I have 5. He has 6.", ["I have 5.", "He has 6."]), ("In the U.S. Army. It was cold.", ["In the U.S. Army.", "It was cold."]),
            ("Milk, eggs, etc. Then go home.", ["Milk, eggs, etc.", "Then go home."]), ("O Sr. Coelho saiu.", ["O Sr. Coelho saiu."]),
        ]:
            self.assertEqual(sentences(text), want)

    def test_a_very_long_sentence_is_cut_and_nothing_is_lost(self):
        # Dictated text has no marks: 1,083 characters in one piece came back as 338, without a warning.
        from windytranslate.local import LONGEST, sentences
        for text in ("so I went to the shop and bought apples and my sister called and told me the train was late " * 30, "word " * 500, "one thing, " * 200, "x" * 300 + " " + "y" * 300):
            got = sentences(text)
            self.assertLessEqual(max(map(len, got)), LONGEST)
            self.assertEqual(" ".join(got), text.strip())
        self.assertEqual(len(sentences("x" * 3000)), 1)  # no place to cut: as it is

    def test_a_number_a_time_or_a_link_is_never_cut(self):
        from windytranslate.local import sentences
        for middle in ("1,083 dollars", "10:30", "3,5 percent", "https://example.com/a,b", "1 000 euros", "5 kg", "+49 30 5550 1237", "12;30"):
            for before in (380, 395, 400, 405, 420):
                word = "ab" * 9 + " "
                text = (word * 60)[:before].strip() + " " + middle + " " + (word * 60)[:before].strip()
                got = sentences(text)
                self.assertGreater(len(got), 1)
                self.assertTrue(any(middle in g for g in got), (middle, got))
                self.assertEqual(" ".join(got), text)

    def test_sentence_split(self):
        from windytranslate.local import sentences
        self.assertEqual(sentences("Hi there. Where is it? 駅はどこ？はい。"), ["Hi there.", "Where is it?", "駅はどこ？", "はい。"])


if __name__ == "__main__":
    unittest.main()

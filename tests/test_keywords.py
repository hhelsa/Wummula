from wummula.config import ROOT
from wummula.crisis import KeywordDetector, normalise

KW = KeywordDetector.from_file(ROOT / "data/crisis_keywords.txt")


def test_normalise_case_punctuation_repeats_and_variants():
    assert normalise("Njagala OKWETTA!!") == normalise("njagala okweta")
    assert normalise("by'okwetta") == "by okweta"
    assert normalise("Saagala kubeera") == normalise("sagala kubela")   # r/l + doubled letters
    assert normalise("kyokka") == normalise("cokka")                     # ky/c
    assert normalise("Ébyo") == "ebyo"                                    # accents


def test_keyword_matches_variants():
    for text in ["Njagala okwetta", "NJAGALA OKWETA!!!", "ndowooza ku by'okwetta", "Saagala kuba mulamu nate"]:
        assert KW.match(text), text


def test_keyword_whole_word_only_and_no_false_match():
    assert KW.match("Ndi bulungi leero, webale") is None
    assert KW.match("okwettanira") is None  # not a whole-word match


def test_comment_lines_ignored(tmp_path):
    f = tmp_path / "kw.txt"
    f.write_text("# comment\n\nokufa\n", encoding="utf-8")
    det = KeywordDetector.from_file(f)
    assert det.match("comment") is None
    assert det.match("Njagala okufa") == "okufa"

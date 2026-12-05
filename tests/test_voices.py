import pytest

from ccn_koe.voices import load_all, parse


def test_builtin_hoshino_is_valid():
    v = load_all()["hoshino"]
    assert abs(sum(v.blend.values()) - 1) < 1e-6
    assert v.lang == "en-gb"


def test_weights_must_sum_to_one():
    with pytest.raises(ValueError):
        parse({"name": "x", "blend": {"bf_emma": 0.5, "jf_alpha": 0.4}})


def test_negative_weight_refused():
    with pytest.raises(ValueError):
        parse({"name": "x", "blend": {"bf_emma": 1.2, "jf_alpha": -0.2}})


def test_user_voice_overrides(tmp_path, monkeypatch):
    monkeypatch.setenv("CCN_KOE_HOME", str(tmp_path))
    (tmp_path / "voices").mkdir()
    (tmp_path / "voices" / "h.toml").write_text(
        'name = "hoshino"\nspeed = 1.0\n[blend]\nbf_emma = 0.6\njf_alpha = 0.4\n')
    assert load_all()["hoshino"].blend["jf_alpha"] == 0.4


def test_pitch_range():
    with pytest.raises(ValueError):
        parse({"name": "x", "pitch": -9, "blend": {"jf_alpha": 1.0}})


def test_accent_rules():
    from ccn_koe.accent import apply
    assert apply("ðə θɪŋ ɹɛd", 0) == "ðə θɪŋ ɹɛd"
    assert apply("ðə θɪŋ ɹɛd", 1) == "zə sɪŋ ɾɛd"
    assert apply("vˈʌl", 2) == "bˈaɾ"

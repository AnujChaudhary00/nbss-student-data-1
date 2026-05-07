from app.services.dedup import is_duplicate, normalise, similarity


def test_normalise_lowercases_and_strips_punctuation():
    assert normalise("Hello, World!") == "hello world"


def test_normalise_removes_special_chars():
    assert normalise("PM's speech: key points") == "pm s speech key points"


def test_similarity_identical():
    assert similarity("abc", "abc") == 1.0


def test_similarity_different():
    assert similarity("cat", "dog") < 0.5


def test_similarity_partial():
    ratio = similarity("India signs trade deal", "India signs new trade deal")
    assert 0.7 < ratio < 1.0


def test_is_duplicate_above_threshold():
    assert is_duplicate("Breaking: PM signs trade deal", "Breaking: PM signs trade deal")


def test_is_duplicate_below_threshold():
    assert not is_duplicate("Stock market rises", "Earthquake hits Japan")


def test_is_duplicate_custom_threshold():
    assert is_duplicate("India signs trade deal", "India signs new trade deal", threshold=0.7)

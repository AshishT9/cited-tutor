from src.retrieval.text import tokens


def test_word_forms_match_and_stopwords_go():
    assert tokens("The scaling costs") == tokens("scale cost")
    assert tokens("scored 0.5") == tokens("score is 0.5")

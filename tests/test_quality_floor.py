from evals.offline import run


def test_search_and_checker_do_not_get_worse():
    results = run()
    assert results["bm25"]["recall@4"] >= 0.93
    assert len(results["source_checker"]["missed"]) <= 3
    assert len(results["source_checker"]["wrongly_blocked"]) <= 2

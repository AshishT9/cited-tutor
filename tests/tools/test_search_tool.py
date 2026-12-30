from types import SimpleNamespace

from src.tools.search_tool import RETRIEVED_KEY, build_search_tool


def test_remembers_everything_retrieved(index):
    context = SimpleNamespace(state={})
    search = build_search_tool(index)
    first = search("canary release", context)["passages"]
    search("audit log", context)
    assert first[0]["id"] == "deployment-5"
    assert {"deployment-5", "security-5"} <= set(context.state[RETRIEVED_KEY])

from src.agents.tutor_agent import REFUSAL, build_agent


def test_agent_can_only_search(index):
    agent = build_agent(index, "gemini-flash-latest")
    assert [tool.__name__ for tool in agent.tools] == ["search_notes"]
    assert REFUSAL in agent.instruction

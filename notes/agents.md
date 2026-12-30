# Agents

## What an agent is
An agent is a language model that can choose actions in a loop. It reads the goal, picks a tool, looks at the result, and decides what to do next. A plain chatbot only writes text, while an agent can change something outside the conversation.

## Tools
A tool is a function the model may ask to run. The model never runs code itself: it returns a tool name with arguments, and the application decides whether to execute it. Clear names and short descriptions help the model choose the right tool.

## Stopping conditions
An agent loop needs a hard limit, or it can repeat the same step forever and run up cost. Common limits are a maximum number of model calls, a time budget, and a spending cap.

## Human approval
Actions that are costly or cannot be undone should wait for a person. The approval must be enforced by the application, because a prompt that says "ask first" can be ignored or overridden.

## Memory
Session memory holds the current conversation. Long-term memory stores facts across conversations and has to be retrieved when it is relevant. Storing everything makes prompts longer and answers worse.

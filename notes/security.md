# Security

## Prompt injection
Prompt injection is text that tries to make a model ignore its instructions. Direct injection comes from the user. Indirect injection hides in a web page, email or document that the agent reads.

## Least privilege
Give an agent only the access its task needs. A tool that reads one customer's orders is safer than a tool that runs any database query, because a tricked model can do less with it.

## Identity
The signed-in user should come from the session and never from an argument the model fills in. Otherwise a tricked model can name another person and act for them.

## Secrets
API keys belong in a secret manager or environment variable, not in the prompt or the source code. Anything in the prompt can be repeated back to a user.

## Audit logs
An audit log records which tool ran, with what arguments, for whom, and what happened. It makes it possible to investigate an incident and undo the damage.

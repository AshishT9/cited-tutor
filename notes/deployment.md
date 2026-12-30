# Deployment

## Containers
A container packages an application with its libraries so it runs the same way everywhere. The image should be small, run as a non-root user, and contain no secrets.

## Cloud Run
Cloud Run runs containers without servers to manage. It adds instances when traffic rises and can scale to zero when there is none, so an idle service costs little. Local files disappear when an instance stops, so lasting data belongs in a database.

## Cold starts
A cold start is the delay while a new instance loads. Keeping a minimum number of instances warm removes most of it, at the cost of paying for idle time.

## Observability
Logs say what happened, metrics say how often, and traces show where the time went. For an agent, a trace should show each model call and tool call as its own step.

## Gradual rollout
A canary release sends a small share of traffic to the new version first. If errors or cost rise, traffic moves back to the old version.

## Cost control
Model cost depends on tokens in and tokens out. Shorter prompts, caching repeated context, and sending easy requests to a smaller model all reduce it.

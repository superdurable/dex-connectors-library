# Bitbucket repository events

This Worker starts one Flow per verified Bitbucket delivery. The binding `repository-events` uses the static `bitbucket` connection. A SHA-256 hash of the request UUID and event key supplies the same Flow ID on redelivery.

From https://bitbucket.org open the repository’s **Repository settings → Webhooks → Add webhook**. For workspace events, use **Workspace settings → Webhooks**. Enter the public HTTPS URL that forwards to the Worker path `/bitbucket/repository-events`, select the events to receive, and generate a secret. Supply that secret to this process through `BITBUCKET_WEBHOOK_SECRET`. Keep the connection’s OAuth access token in Dex Web. An absent or incorrect signing secret prevents delivery.

Configure the `repositoryEventReceived` binding in the project. Its optional `eventKeys` array contains distinct Bitbucket event names such as `repo:push` or `pullrequest:created`. An empty array accepts all supported events. The binding records verified events in its durable inbox before acknowledging the webhook.

Run `dexcli dev -open=false`, set `DEX_FLOW_SERVICE_ADDRESS` and load the project configuration. From the language package directory run:

```sh
uv run --with uvicorn python -m examples.repository_event.main
dexcli visualize examples/repository_event/flow.py --language python --python .venv/bin/python --schema-version 2.0 --lint app --json --open=false --out /tmp/bitbucket-repository-events
```

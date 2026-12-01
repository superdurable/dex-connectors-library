# Facebook Pages text publishing Flow (Python)

This checked-in Dex Flow publishes one plain-text Page post using the static `facebook-pages` connection and stores the confirmed post ID. `providerRejected` and `uncertain` remain optional unwired branches; inspect the Page before manually retrying an uncertain publish. See the [connector README](../../../README.md) for Page token setup and the `pages_manage_posts` permission.

From `connectors/meta/facebook-pages/python`, install with `uv sync --locked`. Generate an FDG 2.0 graph with:

```bash
uv run dexcli visualize examples/post_publish/flow.py --schema-version 2.0 --lint app --json --out /tmp/facebook-pages-python-publish-fdg --open=false
```

Start `dexcli dev` separately and set `DEX_FLOW_SERVICE_ADDRESS` for the real Dex integration test:

```bash
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8981 uv run pytest examples/post_publish/integration_test.py
```

The test supplies a synthetic token and mock Meta transport, then checks a 503 retry, completion, and an HTTP 500 that resends up to the send cap of 3 before failing as uncertain across a real Dex Worker and Client. Live Meta authorization has not been verified.

## Update and delete a disposable post

The publishing Worker also registers `FacebookPagesUpdateAndDeletePython` on
`facebook-pages`. The Flow replaces the complete message of a selected post
and then permanently deletes that post. Use a disposable post on a test Page
where Meta grants the app deletion access.

From `connectors/meta/facebook-pages/python`, generate the strict FDG 2.0 graph:

```sh
dexcli visualize examples/post_publish/manage_flow.py --flow FacebookPagesUpdateAndDeletePython \
  --python .venv/bin/python --schema-version 2.0 --json --open=false \
  --out /tmp/facebook-pages-python-manage-fdg
```

With the Worker running, substitute the disposable post's ID and a new Flow ID:

```sh
dexcli flow start page-post-python-001 --flow-type FacebookPagesUpdateAndDeletePython \
  --start-step-type UpdateFacebookExamplePost \
  --input '{"postId":"123456789_987654321","message":"Updated from Dex"}' --yes
```

The integration test exercises the Flow against a local stand-in. It retries an update that Meta did not confirm, then accepts a 204 deletion response.

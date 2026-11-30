# Hootsuite deleteMessage Flow

Delete one outbound message by its Hootsuite ID. Configure the static `hootsuite` connection in Dex Web using the [connector guide](../../../README.md). Deletion removes the supplied message when its provider state permits. The registered Attribute stores the confirmed result.

From the Python package directory, run `uv run python -m examples.delete_message.worker`. Start `HootsuiteDeleteMessagePython` with a JSON input containing the decimal string `id`.

```sh
dexcli visualize examples/delete_message/flow.py --language python --schema-version 2.0 --lint app --json --out /tmp/hootsuite-delete_message-fdg --open=false --python .venv/bin/python
uv run pytest examples/delete_message/integration_test.py
```

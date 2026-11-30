# Hootsuite getMessage Flow

Read one outbound message by its Hootsuite ID. Configure the static `hootsuite` connection in Dex Web using the [connector guide](../../../README.md). The registered Attribute stores the confirmed result.

From the Python package directory, run `uv run python -m examples.get_message.worker`. Start `HootsuiteGetMessagePython` with a JSON input containing the decimal string `id`.

```sh
dexcli visualize examples/get_message/flow.py --language python --schema-version 2.0 --lint app --json --out /tmp/hootsuite-get_message-fdg --open=false --python .venv/bin/python
uv run pytest examples/get_message/integration_test.py
```

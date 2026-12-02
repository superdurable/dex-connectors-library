# Telegram Worker

Run `uv run python -m examples.worker` from the Python package directory
after configuring the static `telegram` connection in Dex Web. The Worker
registers [message send](message_send/README.md), [chat lookup](chat_lookup/README.md),
and the [management Flows](operations.py).

With `dexcli dev -open=false` running, exercise the operations through a
real Dex Worker and Client with Go-recorded Telegram responses.

```sh
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 uv run pytest -q examples
dexcli visualize examples/operations.py --flow TelegramSendPhotoPython --schema-version 2.0 --lint app --python .venv/bin/python --open=false
```

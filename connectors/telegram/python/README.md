# Telegram Bot Python connector

Install `dex-connector-telegram` 0.2.0 to use all 23 Telegram Bot API
operations through generated Dex Step factories. The [connector reference](../README.md)
covers supported chat and media identifiers, permission requirements, and retry behavior.
The [example Worker](examples/README.md) registers the operations on the static `telegram` connection.

Store the bot token in the Dex Web `bot_token` credential. Custom connection builders
bind the full generated operation set. The conformance and local Dex integration tests
use Go-recorded Telegram responses. Live Telegram authorization and delivery remain unverified.

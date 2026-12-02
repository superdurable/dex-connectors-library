# Telegram TypeScript provider operations

`MessageSendFlow` sends one plain text message and persists only the provider's message identity. `ChatLookupFlow` reads and persists chat metadata. Both use the static Dex Web connection name `telegram`.

Install dependencies with `npm ci`, then run `npm run example:worker` after configuring `DEX_FLOW_SERVICE_ADDRESS` and Dex project connection settings. Create the `telegram` connection in Dex Web with a BotFather token. Start the Flows with `SendMessageInput` (`chatId`, `text`) or `GetChatInput` (`chatId`). The bot must be able to access the target chat.

Generate strict FDG 2.0 graphs with:

```bash
dexcli visualize examples/provider-operations/message-send-flow.ts --schema-version 2.0 --json --out /tmp/telegram-typescript-send-fdg --lint app
dexcli visualize examples/provider-operations/chat-lookup-flow.ts --schema-version 2.0 --json --out /tmp/telegram-typescript-chat-fdg --lint app
```

The integration test runs both Flows through a real `dexcli dev` server and manifest mocks. It does not contact Telegram. Live Bot API authorization and delivery remain unverified until a user-owned connection is available.

## Management Flows

The same Worker registers [operations.ts](operations.ts) on the static
`telegram` connection. To exercise the operations using Go-recorded Telegram
responses, run these commands from the TypeScript package directory with
`dexcli dev -open=false` running.

```sh
npm run build
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 npm run test:integration
ln -sfn ../.. node_modules/@superdurable/connector-telegram
dexcli visualize examples/provider-operations/operations.ts --flow TelegramSendPhotoTypeScript --schema-version 2.0 --lint app --open=false
```

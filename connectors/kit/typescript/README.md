# Kit TypeScript connector

The TypeScript package exposes Step factories for all 18 Kit operations. The tests replay Go-recorded requests, branches, retries, and results. Subscriber responses include ID, email address, first name, and lifecycle state. See the [runnable Flows](examples/subscriber-inspection/README.md) and the [connector README](../README.md) for setup.

Use `SignedInteger` for Kit IDs. IDs within JavaScript’s safe integer range are numbers. Larger IDs preserve their exact decimal digits as raw JSON tokens. Use `exactIntegerJSONCodec` when passing them through Dex application Steps, as in the runnable examples.

Open [Kit Developer settings](https://app.kit.com/account_settings/developer_settings), choose Add a new key under V4 API Keys, and copy the one-time value into the Dex Web connection secret `api_key`. Leave `baseUrl` blank for the API v4 default. The package sends the key in the `X-Kit-Api-Key` header. The [connector README](../README.md) describes operation inputs and defaults; [subscriber inspection](examples/subscriber-inspection/README.md) is the runnable example.

Live Kit authorization and responses have not been verified locally. Package release is independent of the Go and Python releases.

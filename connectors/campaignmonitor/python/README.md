# Campaign Monitor Python connector

This package exposes all 24 Campaign Monitor operations for campaigns, segments, subscriber lists, subscribers, and client discovery. It replays Go-recorded HTTP requests, branches, retries, and outputs.

For an account you control, sign in at [Campaign Monitor](https://login.createsend.com/l), open Profile image > Account settings > API keys ([guide](https://help.campaignmonitor.com/articles/Knowledge/api-keys)), and save the full key in Dex secret `api_key`. Leave `baseUrl` blank for the API v3.3 default. Public integrations should use OAuth. See the [connector README](../README.md) and [runnable example](examples/client_discovery/README.md). Live provider authorization remains unverified.

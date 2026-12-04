# LinkedIn Ads Python examples

The Worker registers the account list and seven resource queries on the static `linkedin-ads` Dex Web connection. Optional branches are unwired and fail the Flow when selected. Configure OAuth using the [connector guide](../../../README.md).

From this package run `uv sync --locked` and `uv run python -m examples.accounts.worker` with a running `dexcli dev` service and the project's `DEX_PROJECT_*` environment. Use a unique Flow ID and replace the sample IDs with resources from the connected ad account.

| Flow type | Sample input |
| --- | --- |
| `LinkedInAdsAccountsListPython` | `{"pageSize":2}` |
| `LinkedInAdsListCampaignGroupsPython` | `{"accountId":"507404993","status":"ACTIVE"}` |
| `LinkedInAdsListCampaignsPython` | `{"accountId":"507404993","status":"ACTIVE"}` |
| `LinkedInAdsListCreativesPython` | `{"accountId":"507404993","campaignId":"360035215"}` |
| `LinkedInAdsGetAdAccountPython` | `{"id":"507404993"}` |
| `LinkedInAdsGetCampaignGroupPython` | `{"accountId":"507404993","groupId":"603407684"}` |
| `LinkedInAdsGetCampaignPython` | `{"accountId":"507404993","campaignId":"360035215"}` |
| `LinkedInAdsGetCreativePython` | `{"accountId":"507404993","creativeUrn":"urn:li:sponsoredCreative:119962155"}` |

Use `dexcli visualize examples/accounts/operations.py --python .venv/bin/python --flow LinkedInAdsListCreativesPython --lint app --json --open=false --out /tmp/linkedin-ads-creatives` to generate the creative finder graph.

Set `DEX_FLOW_SERVICE_ADDRESS` to a local Dex service and run `uv run pytest examples/accounts/integration_test.py` to exercise all eight Flows with synthetic provider replies. A creative finder 503 is retried with the same campaign filter and Finder header.

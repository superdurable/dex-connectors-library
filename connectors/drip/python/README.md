# Drip Python connector

Install with `pip install dex-connector-drip==0.2.0`. The package requires
`dex-connectors-sdk>=0.12.0,<1` and `dex-python-sdk>=1.28.0`.

| Resource | Step factories |
| --- | --- |
| Account | `new_list_accounts_step` |
| Campaign | `new_list_campaigns_step`, `new_get_campaign_step`, `new_activate_campaign_step`, `new_pause_campaign_step` |
| Subscriber | `new_get_subscriber_step`, `new_list_subscribers_step`, `new_upsert_subscriber_step`, `new_delete_subscriber_step` |
| Campaign membership | `new_list_campaign_subscribers_step`, `new_list_subscriber_campaign_subscriptions_step`, `new_subscribe_to_campaign_step`, `new_remove_subscriber_from_campaign_step`, `new_unsubscribe_subscriber_from_all_step` |

Use `max_sends` to override the subscription Step's send cap. An unconfirmed
capped attempt selects `uncertain`. See the [operation contract](../README.md).
If you call `new_connection_with_operations` directly, supply all 14
operation bindings. Generated mocks supply manifest defaults.

Configure the private `drip` connection and run the
[example Worker](examples/account_discovery/README.md). Run `uv run pytest tests`
for Go-recorded provider conformance. With `DEX_FLOW_SERVICE_ADDRESS` set to
the gRPC address of a running `dexcli dev`, run
`uv run pytest examples/account_discovery/*integration_test.py` for real Dex
integration with synthetic Drip responses.

# Recurly connector for Python

Install `dex-connector-recurly==0.2.0`. The package requires
`dex-connectors-sdk>=0.12.0,<1` and `dex-python-sdk>=1.28.0`.

| Resource | Step factories |
| --- | --- |
| Account | `new_list_accounts_step`, `new_get_account_step`, `new_create_account_step`, `new_set_account_time_zone_step`, `new_reactivate_account_step` |
| Invoice | `new_list_invoices_step`, `new_get_invoice_step` |
| Plan | `new_list_plans_step`, `new_get_plan_step`, `new_create_plan_step`, `new_rename_plan_step`, `new_delete_plan_step` |
| Subscription | `new_list_subscriptions_step`, `new_get_subscription_step`, `new_cancel_subscription_step`, `new_reactivate_subscription_step` |

Creates use call-derived codes and confirm duplicate responses by reading
the same code. Lifecycle actions can confirm the resulting state by reading
the resource. See the [operation contract](../README.md).

Supply all 16 bindings if you call `new_connection_with_operations` directly.
Generated mocks supply manifest defaults.

Configure the private `recurly` connection in [Dex Web](../README.md#connect)
and run the [example Worker](examples/account_inspection/README.md).

Run `uv run pytest tests` for Go-recorded conformance. Set
`DEX_FLOW_SERVICE_ADDRESS` to the gRPC address of a running `dexcli dev` and run
`uv run pytest examples/account_inspection/*integration_test.py` for real Dex
integration with synthetic Recurly responses.

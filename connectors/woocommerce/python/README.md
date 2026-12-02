# WooCommerce connector for Python

Install with `pip install dex-connector-woocommerce==0.2.0`. The package
requires `dex-connectors-sdk>=0.12.0,<1` and `dex-python-sdk>=1.28.0`.

| Resource | Step factories |
| --- | --- |
| Order | `new_list_orders_step`, `new_get_order_step`, `new_create_order_step`, `new_update_order_step`, `new_delete_order_step` |
| Customer | `new_list_customers_step`, `new_get_customer_step`, `new_create_customer_step`, `new_update_customer_step`, `new_delete_customer_step` |
| Product | `new_list_products_step`, `new_get_product_step`, `new_create_product_step`, `new_update_product_step`, `new_delete_product_step` |

Set `max_sends` to override a create Step's send cap. Creation reads back any
WooCommerce ID already saved by the Step. See the [operation contract](../README.md).
Supply all 15 operation bindings if you call `new_connection_with_operations`
directly. Generated `woocommercemock.Mock` bindings supply manifest defaults.

Configure the private `woocommerce` connection in [Dex Web](../README.md#authentication-and-configuration).
Run the Worker with `uv run python -m examples.resource_read.worker` to register
the [order page Flow](examples/resource_read/flow.py) and
[order, customer, and product Flows](examples/resource_read/operations.py).

Run `uv run pytest tests` for Go-recorded provider conformance. With
`DEX_FLOW_SERVICE_ADDRESS` set to the gRPC address of a running `dexcli dev`,
run `uv run pytest examples/resource_read/resource_integration_test.py` for
real Dex integration with synthetic WooCommerce responses.

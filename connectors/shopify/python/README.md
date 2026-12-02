# Shopify connector for Python

Install with `pip install dex-connector-shopify==0.2.0`. The package requires
`dex-connectors-sdk>=0.12.0,<1` and `dex-python-sdk>=1.28.0`.

| Resource | Step factories |
| --- | --- |
| Order | `new_get_order_step`, `new_list_orders_step`, `new_count_orders_step`, `new_create_order_step`, `new_update_order_step`, `new_delete_order_step` |
| Product | `new_get_product_step`, `new_list_products_step`, `new_create_product_step`, `new_update_product_step`, `new_delete_product_step` |

Pass `next_page_info` back as `page_info` with only the optional page limit.
Creation checks the provider for its Dex call marker after an ambiguous
response and bounds POST sends with `max_sends`. Set a product update field to
an empty string to clear its text, or leave it as `None` to keep its value.
See the [operation and failure behavior](../README.md#operations).

If you build connections by supplying your own operations, pass all 11
bindings to `new_connection_with_operations`. Generated `shopifymock.Mock`
supplies each binding from its manifest defaults.

## Run the Flows

Configure the private `shopify` connection in [Dex Web](../README.md#authentication-and-configuration).
Start the Worker with `uv run python -m examples.resource_read.worker`.
The Worker registers the [single-order example](examples/resource_read/flow.py)
and the [order and product Flows](examples/resource_read/operations.py).

Run `uv run pytest tests` to replay Go-recorded provider cases. With
`DEX_FLOW_SERVICE_ADDRESS` set to the gRPC address of a running `dexcli dev`,
run `uv run pytest examples/resource_read/resource_integration_test.py` to
exercise the Flows through a real Worker and a synthetic Shopify transport.

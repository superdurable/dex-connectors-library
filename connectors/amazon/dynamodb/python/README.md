# Amazon DynamoDB Python package

`Client.get_item()` binds the signed `getItem` Query. `GetItemInput` contains `table_name`, the complete DynamoDB `key` AttributeValue map, and `consistent_read`. The `found` output contains `ItemResult(exists=True, item=...)`; `missing` has an empty item map. See the [connector guide](../README.md) for configuration and IAM permissions. The [runnable examples](examples/item_lookup/README.md) exercise a real Dex Worker with a local provider fixture. Live AWS access has not been verified.

Version 0.2.0 adds signed replacement, absolute update, deletion, and bounded scan Steps. The scan output contains item AttributeValue maps and a continuation key. Custom connection bindings must supply all five operations. Generated mocks offer a default for each operation.

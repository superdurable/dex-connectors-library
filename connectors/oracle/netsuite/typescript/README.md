# Oracle NetSuite connector for TypeScript

This package implements all ten customer and vendor operations in the shared [manifest](../connector.yaml). The [runnable Flows](examples/customer-inspection/README.md) use the static `oracle-netsuite` Dex Web connection. The [connector guide](../README.md) covers OAuth and retry behavior.

Use the exported `SignedInteger` and `exactIntegerJSONCodec` for list input offsets and results that can exceed JavaScript’s safe integer range. The listing examples use the codec with the operation-specific models.

Run `npm ci` and `npm run check` from this directory. Live Oracle NetSuite authorization and Dex Web field rendering have not been verified.

# Google Cloud Storage connector for TypeScript

The TypeScript package implements all ten operations in the [connector manifest](../connector.yaml). The [bucket and object](examples/objects/README.md), [download](examples/download/README.md), and [upload](examples/upload/README.md) Flows use the static `google-cloud-storage` Dex Web connection. See the [connector guide](../README.md) for OAuth setup and operation behavior.

Starting in 0.3.0, custom connection bindings must supply the seven added operations. Bindings constructed by the package's connection factories include them automatically.

Run `npm ci` and `npm run check` from this directory. With `dexcli dev` running, set `DEX_FLOW_SERVICE_ADDRESS` and run `npm run test:integration` for real Dex Worker and Client coverage. Live Google authorization, Cloud Storage API calls, and Dex Web field rendering have not been verified in this checkout.

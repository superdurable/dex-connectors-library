# Contentful connector for Java

The [Contentful Worker](examples/io/superdurable/dexconnectors/contentful/ContentfulWorker.java) registers all eight Flows. Each binds a factory in `ContentfulSteps`. Configure a [Contentful connection](../README.md#authorization-and-configuration) named `contentful`. The client resolves the delivery token per attempt. Requests default to 15 seconds and responses to 2 MiB.

| Query Flow | Input type | Output type |
| --- | --- | --- |
| [`getEntry`](examples/io/superdurable/dexconnectors/contentful/GetEntryFlow.java) | `GetEntryInput` | `GetEntryOutput` |
| [`listEntries`](examples/io/superdurable/dexconnectors/contentful/ListEntriesFlow.java) | `ListEntriesInput` | `ListEntriesOutput` |
| [`getAsset`](examples/io/superdurable/dexconnectors/contentful/GetAssetFlow.java) | `GetAssetInput` | `ContentfulReadOutput` |
| [`listAssets`](examples/io/superdurable/dexconnectors/contentful/ListAssetsFlow.java) | `ContentfulPageInput` | `ContentfulReadOutput` |
| [`getContentType`](examples/io/superdurable/dexconnectors/contentful/GetContentTypeFlow.java) | `GetContentTypeInput` | `ContentfulReadOutput` |
| [`listContentTypes`](examples/io/superdurable/dexconnectors/contentful/ListContentTypesFlow.java) | `ContentfulPageInput` | `ContentfulReadOutput` |
| [`getSpace`](examples/io/superdurable/dexconnectors/contentful/GetSpaceFlow.java) | `GetSpaceInput` | `ContentfulReadOutput` |
| [`listLocales`](examples/io/superdurable/dexconnectors/contentful/ListLocalesFlow.java) | `ContentfulPageInput` | `ContentfulReadOutput` |

Resource IDs allow ASCII letters, digits, hyphens, and underscores. Single-resource reads return the document under `data` and select `notFound` on HTTP 404. Collection reads return the complete page under `data`. Set `limit` to 1–1000 or zero for the provider default. The `skip` offset is a nonnegative signed 64-bit integer. The examples wire the success branch. Temporary provider failures retry under the manifest policy.

## Local verification

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to the Dex service address. From this package directory, replay the Go scenarios and exercise all eight Flows against a local HTTP provider.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

With a configured Contentful connection, start the Worker.

```sh
./gradlew --include-build ../../../sdkjava contentfulWorker
```

Generate the FDG 2.0 graphs and run application lint.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/contentful/GetEntryFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/contentful-java-get_entry
dexcli visualize examples/io/superdurable/dexconnectors/contentful/ListEntriesFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/contentful-java-list_entries
dexcli visualize examples/io/superdurable/dexconnectors/contentful/GetAssetFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/contentful-java-get_asset
dexcli visualize examples/io/superdurable/dexconnectors/contentful/ListAssetsFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/contentful-java-list_assets
dexcli visualize examples/io/superdurable/dexconnectors/contentful/GetContentTypeFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/contentful-java-get_content_type
dexcli visualize examples/io/superdurable/dexconnectors/contentful/ListContentTypesFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/contentful-java-list_content_types
dexcli visualize examples/io/superdurable/dexconnectors/contentful/GetSpaceFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/contentful-java-get_space
dexcli visualize examples/io/superdurable/dexconnectors/contentful/ListLocalesFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/contentful-java-list_locales
```

# Netlify Java connector

The Java package provides four Query Steps and two safe-to-repeat Mutation Steps. Configure the static connection named `netlify` with a personal access token in Dex Web. The Worker resolves the token on each attempt. [Netlify authorization guide](../README.md#authorization)

| Example | Flow input | Successful result |
| --- | --- | --- |
| [List sites](examples/io/superdurable/dexconnectors/netlify/ListSitesFlow.java) | Empty object | First page of sites |
| [List deploys](examples/io/superdurable/dexconnectors/netlify/ListDeploysFlow.java) | `siteId` | First page of deploys for the site |
| [Get site](examples/io/superdurable/dexconnectors/netlify/GetSiteFlow.java) | `siteId` | Site details |
| [Get deploy](examples/io/superdurable/dexconnectors/netlify/GetDeployFlow.java) | `siteId`, `deployId` | Deploy details |
| [Delete site](examples/io/superdurable/dexconnectors/netlify/DeleteSiteFlow.java) | `siteId` | ID of the deleted site |
| [Cancel deploy](examples/io/superdurable/dexconnectors/netlify/CancelDeployFlow.java) | `deployId` | Cancelled deploy details |

The examples wire the successful branch. Each write retries ambiguous provider responses. A confirmed 404 selects the optional `notFound` branch.

With a configured Dex project environment, start the Worker from this directory. It registers all six Flows.

```sh
./gradlew --include-build ../../../sdkjava netlifyWorker
```

Build and replay the Go provider scenarios with the repository's Java SDK. For the Worker tests, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex development service. Each Flow retries a simulated 503 and compares its completed output with the corresponding Go recording.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/netlify/GetSiteFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/netlify-java-get-site
```

The current Java visualizer reports the imported connector Step type as unresolved and its completion Step as unreachable. It also reports the empty site-list input as unresolved. The Worker tests exercise the start input and completion transition in all six Flows.

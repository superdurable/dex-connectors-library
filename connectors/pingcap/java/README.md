# PingCAP connector for Java

The `listProjects` Query returns one page of TiDB Cloud projects with organization IDs, cluster counts, user counts and the total number of projects. The one-based `page` and `pageSize` default to 1 and 10. Page size ranges from 1 to 100.

Create the named `pingcap` connection using the [provider setup guide](../README.md). The client resolves credentials once per Dex attempt. It sends one unsigned GET and, when challenged, one Digest-authenticated GET to the same URL. It supports MD5 and SHA-256 and their session variants with `qop=auth`. A second HTTP 401 selects `providerRejected`. HTTP 408, 429, 5xx, and transport failures retry under the Step policy.

## Run the example

Start `dexcli dev -open=false` and point `DEX_FLOW_SERVICE_ADDRESS` at the service. Configure the hosted project and object store as described in the [Java SDK guide](../../../sdkjava/README.md). From this package directory run

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
./gradlew --include-build ../../../sdkjava pingCAPWorker
```

Start [JavaPingCAPListProjects](examples/io/superdurable/dexconnectors/pingcap/ListProjectsFlow.java) with `{"page":1,"pageSize":10}`. The Flow wires the `listed` branch and returns the page. Generate its FDG 2.0 graph from the package directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/pingcap/ListProjectsFlow.java --language java --lint app --schema-version 2.0 --json --open=false --out /tmp/pingcap-java-page
```

The replay suite compares each request and outcome to Go recordings. The example integration test runs a Dex Worker against a loopback server. It challenges the first call, returns HTTP 503 to the signed request, and requires a fresh signed exchange on the next attempt. Live authorization and account visibility require provider credentials.

The Dex CLI currently flags unresolved SDK Step types in the native graph. The [TypeScript example](../typescript/examples/basic/README.md) produces the connector binding and start form used in Dex Web.

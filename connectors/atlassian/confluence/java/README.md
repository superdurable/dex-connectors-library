# Confluence Cloud connector for Java

| Flow | Result |
| --- | --- |
| [Search pages](examples/io/superdurable/dexconnectors/confluence/SearchPagesFlow.java) | Matching page metadata and the cursor for the next page |
| [Read a page](examples/io/superdurable/dexconnectors/confluence/GetPageFlow.java) | Page metadata, current version, and the converted body |

`searchPages` builds CQL from typed filters. Use `PageSearchFilter.quoteCqlString`
when interpolating external values into a caller-built clause.
`getPage` reads storage XHTML or Atlassian Document Format and returns Markdown
or plain text. Set `maxBodyCharacters` from 1 through 131,072 to change the
default output limit of 32,768 Unicode characters.

In Dex Web, create the `confluence` connection using the
[Atlassian authorization guide](../README.md). Choose the site after Connect.
If the grant covers one Confluence site, leaving the site blank uses that site.
Use the hosted project's Worker environment with the
[Confluence Worker](examples/io/superdurable/dexconnectors/confluence/ConfluenceWorker.java).
From the Java package directory, run the Worker against the workspace SDK.

```sh
./gradlew --include-build ../../../../sdkjava confluenceWorker
```

With `DEX_FLOW_SERVICE_ADDRESS` pointing at a local Dex server, run the Go
scenario replay, OAuth tests, and Worker integration.

```sh
./gradlew --include-build ../../../../sdkjava check dexDevTest
```

The integration uses a saved OAuth connection with a loopback provider. It
checks site discovery and HTTP 503 recovery for search, storage, and Atlassian
Document Format reads. The credential tests verify token rotation and
persistence using the manifest's refresh exchange, and preservation of a
still-valid credential after HTTP 401. Live OAuth consent, Dex Web's real
site picker, and responses from a real Confluence site remain unverified.

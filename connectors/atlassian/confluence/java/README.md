# Confluence Cloud connector for Java

| Flow | Result |
| --- | --- |
| [Search pages](examples/io/superdurable/dexconnectors/confluence/SearchPagesFlow.java) | Matching page metadata and the cursor for the next page |
| [Read a page](examples/io/superdurable/dexconnectors/confluence/GetPageFlow.java) | Page metadata, current version, and the converted body |
| [Create a page](examples/io/superdurable/dexconnectors/confluence/CreatePageFlow.java) | Published page ID, version, and URL |
| [Update a page](examples/io/superdurable/dexconnectors/confluence/UpdatePageFlow.java) | Saved page version and read-back confirmation |
| [Add a footer comment](examples/io/superdurable/dexconnectors/confluence/AddCommentFlow.java) | Comment ID, creation time, and read-back confirmation |
| [Watch page changes](examples/io/superdurable/dexconnectors/confluence/PageChangedFlow.java) | A Flow for each observed page version after the first baseline |

`searchPages` builds CQL from typed filters. Use `PageSearchFilter.quoteCqlString`
when interpolating external values into a caller-built clause.
`getPage` reads storage XHTML or Atlassian Document Format and returns Markdown
or plain text. Set `maxBodyCharacters` from 1 through 131,072 to change the
default output limit of 32,768 Unicode characters.

`createPage`, `updatePage`, and `addComment` accept Markdown or plain text.
For a create, provide either a space ID or its key and optionally a parent page.
A title lookup confirms an earlier create when its content and creation time
match. If the title belongs to another page, the `titleConflict` branch returns
that page and version. For an update, set `nextVersionNumber` to the version
returned by `getPage` plus one. The version message lets the Step recognize its
own edit in Confluence history. For a comment, the Step checks recent footer
comments after an ambiguous send before using another send within its cap.

In Dex Web, create the `confluence` connection using the
[Atlassian authorization guide](../README.md). Choose the site after Connect.
If the grant covers one Confluence site, leaving the site blank uses that site.
Use the hosted project's Worker environment with the
[Confluence Worker](examples/io/superdurable/dexconnectors/confluence/ConfluenceWorker.java).
From the Java package directory, run the Worker against the workspace SDK.

```sh
./gradlew --include-build ../../../../sdkjava confluenceWorker
```

The `pageChanged` example uses the `watched-page-changes` project binding.
Choose **Watched space** in Dex Web to save the space ID, key, and display
name. Leave it blank to watch every space the connection can view. A new
binding records a baseline. A restarted Worker restores its cursor and
pending deliveries. Changing the site or space records a new baseline.
The Trigger uses a ten-minute lookback and keeps one observed version per
recently changed page. Run its Worker from the Java package directory.

```sh
./gradlew --include-build ../../../../sdkjava confluencePageChangedWorker
```

With `DEX_FLOW_SERVICE_ADDRESS` pointing at a local Dex server, run the Go
scenario replay, OAuth tests, and Worker integration.

```sh
./gradlew --include-build ../../../../sdkjava check dexDevTest
```

The integration uses a saved OAuth connection with a loopback provider. It
checks site discovery and HTTP 503 recovery for search, storage, and Atlassian
Document Format reads. The write examples verify that a title lookup recovers
a create after retry, that the requested update can be confirmed after a later
edit, and that reading recent comments avoids a duplicate POST. The credential
tests verify token rotation and persistence and preservation of a still-valid
credential after HTTP 401. The Trigger test verifies restart with a saved
cursor, pagination after HTTP 429 and an expired cursor, and suppression of
baseline pages and stale versions. Live Atlassian consent, the Dex Web pickers
against a connected site, and real Confluence page changes and writes remain
unverified.

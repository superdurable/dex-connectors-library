# Pipedrive for Java

The Java package reads, creates, and updates persons, organizations, and deals.
It also upserts persons and organizations. Use the Dex project connection
named `pipedrive` with a personal API token or company OAuth
authorization. The [connector guide](../README.md#authentication) describes
both provider setup paths and the connection fields.

| Runnable Flow | Input | Result |
| --- | --- | --- |
| [Get a record](examples/io/superdurable/dexconnectors/pipedrive/GetObjectFlow.java) | `objectType` and `objectId` | Full CRM record with standard and custom JSON fields |
| [Search records](examples/io/superdurable/dexconnectors/pipedrive/SearchObjectsFlow.java) | `objectType`, `term`, optional filters and cursor | One page of partial records and a continuation cursor |
| [List records](examples/io/superdurable/dexconnectors/pipedrive/ListObjectsFlow.java) | `objectType`, optional filters and cursor | One page of full records and a continuation cursor |
| [Create a record](examples/io/superdurable/dexconnectors/pipedrive/CreateObjectFlow.java) | `objectType`, standard fields including deal `title` or record `name`, optional custom fields | Created CRM record |
| [Update a record](examples/io/superdurable/dexconnectors/pipedrive/UpdateObjectFlow.java) | `objectType`, `objectId`, and standard or custom fields | Updated CRM record |
| [Upsert a record](examples/io/superdurable/dexconnectors/pipedrive/UpsertObjectFlow.java) | Person `email` or organization `name` as the identity, plus the fields to set | CRM record and whether the current attempt created it |

Use `persons`, `organizations`, or `deals` as the object type. Pass the
preceding page's `nextCursor` to continue a search or list. List time filters
accept RFC 3339 timestamps and are sent to Pipedrive in UTC.

Updates set absolute field values and can safely retry an unknown outcome.
Creation counts possible sends across attempts. A saved provider ID is read
back for confirmation. An unconfirmed create at the send cap selects
`uncertain`. Check Pipedrive for the record before creating it again.

Upsert searches for an exact identity. Multiple matches before a possible
create select `multipleMatches`. On retry, a single match is read back and
updated. An accepted create with an unreadable response is confirmed by
lookup. If lookup cannot confirm it, the Step selects `uncertain`.

Run the Worker from this directory with the hosted project environment
configured.

```sh
./gradlew --include-build ../../../sdkjava pipedriveWorker
```

Point `DEX_FLOW_SERVICE_ADDRESS` at a Dex development service to verify the
runnable Flows. The Worker tests cover 503 retry, the create send cap, and an
upsert that recovers from an unreadable create response without a second
POST. The Java tests replay the matching Go scenarios and the manifest's
OAuth refresh cases.

```sh
./gradlew --include-build ../../../sdkjava test dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/pipedrive/GetObjectFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/pipedrive-java-get
```

The static visualizer warns about external input types, SDK Step types, and
completion targets.
The Dex Worker tests exercise those transitions. Live Pipedrive authorization,
company selection, and API calls remain unverified.

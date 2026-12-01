# Zoho CRM Java query models

`CoqlQueries` renders queries for `findRecords` and `listModifiedRecords` from typed Java inputs. Queries validate module and field API names, format typed conditions, and use record IDs to break sort ties. A modified-records query continues from the last modification time and record ID, including when a provider page is empty.

The response models preserve JSON field values including decimals, nulls, lists, and lookup objects. The field metadata model retains Zoho CRM's own types and picklist values. [Connector contract and configuration](../README.md)

Build and verify the query statements and response projections against the matching Go recordings from this directory.

```sh
./gradlew --include-build ../../../../sdkjava build
```

The Java connector capability declaration follows the authenticated operation and runnable Flow implementation.

# Amazon SNS TypeScript connector

The `listTopics` Query reads one page of regional SNS topic ARNs and a continuation token. Configure AWS Region and signing credentials as described in the [connector README](../README.md). The [runnable Flow](examples/topic-listing/README.md) exercises a real Dex Worker and local provider fixture. Live AWS access has not been verified.

The [notification intake Worker](examples/notification/README.md) verifies signed SNS notifications and subscription confirmations, records notifications in a durable inbox, and deduplicates Flow starts by message ID.

# Amazon SNS Python connector

The `list_topics` Query reads one page of regional SNS topic ARNs and a continuation token. Configure AWS Region and signing credentials as described in the [connector README](../README.md). The [runnable Flow](examples/topic_listing/README.md) exercises a real Dex Worker and local provider fixture. Live AWS access has not been verified.

The [notification intake Worker](examples/notification/README.md) exposes the signed HTTPS `notificationReceived` Trigger. It verifies notifications and subscription confirmations for the configured regional topic, records notifications in the project inbox and deduplicates Flow starts by SNS message ID.

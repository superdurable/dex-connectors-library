# Amazon SNS TypeScript connector

The connector provides Step factories for all 12 SNS operations, including topic management, publishing, and subscription management. Configure the AWS Region and signing credentials as described in the [connector README](../README.md). The [runnable Flows](examples/topic-listing/README.md) exercise a real Dex Worker and local SNS responses. Live AWS access has not been verified.

The [notification intake Worker](examples/notification/README.md) verifies signed SNS notifications and subscription confirmations, records notifications in a durable inbox, and deduplicates Flow starts by message ID.

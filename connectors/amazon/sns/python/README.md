# Amazon SNS Python connector

The connector provides Step factories for all 12 SNS operations, including topic management, publishing, and subscription management. Configure the AWS Region and signing credentials as described in the [connector README](../README.md). The [runnable Flows](examples/topic_listing/README.md) exercise a real Dex Worker and local SNS responses. Live AWS access has not been verified.

The [notification intake Worker](examples/notification/README.md) exposes the signed HTTPS `notificationReceived` Trigger. It verifies notifications and subscription confirmations for the configured regional topic, records notifications in the project inbox and deduplicates Flow starts by SNS message ID.

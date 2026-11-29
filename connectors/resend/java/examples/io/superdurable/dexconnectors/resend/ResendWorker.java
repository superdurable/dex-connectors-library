// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Arrays;

/** Serve read-only Flows bound to the named Resend connection. */
public final class ResendWorker {
    private ResendWorker() {}

    /** Read RESEND_API_KEY from the environment and poll DEX_FLOW_SERVICE_ADDRESS. */
    public static void main(String[] args) throws Exception {
        SecretString key =
                new SecretString(
                        java.util.Objects.requireNonNull(
                                System.getenv("RESEND_API_KEY"), "RESEND_API_KEY is required"));
        ResendClient client = new ResendClient(call -> key);
        Registry registry = new Registry(flows(client));
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("resend-worker").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    static java.util.List<Flow<?>> flows(ResendClient client) {
        return Arrays.<Flow<?>>asList(
                new GetEmailFlow(client.getEmail()),
                new ListEmailsFlow(client.listEmails()),
                new GetContactFlow(client.getContact()),
                new ListContactsFlow(client.listContacts()),
                new GetDomainFlow(client.getDomain()),
                new ListDomainsFlow(client.listDomains()),
                new GetSegmentFlow(client.getSegment()),
                new ListSegmentsFlow(client.listSegments()),
                new GetTopicFlow(client.getTopic()),
                new ListTopicsFlow(client.listTopics()),
                new GetBroadcastFlow(client.getBroadcast()),
                new ListBroadcastsFlow(client.listBroadcasts()));
    }
}

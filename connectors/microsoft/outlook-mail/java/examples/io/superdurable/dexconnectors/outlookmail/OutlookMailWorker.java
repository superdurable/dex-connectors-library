// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;
import java.util.Arrays;

/** Serve the Outlook Mail operations on the named outlook-mail-support connection. */
public final class OutlookMailWorker {
    private OutlookMailWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(OutlookMailClient.fromProject(storage.load(), OutlookMailExampleOperations.CONNECTION_NAME));
        }
    }

    private static void serve(OutlookMailClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new SearchMessagesFlow(client.searchMessages()),
                                new GetMessageFlow(client.getMessage()),
                                new SendMessageFlow(client.sendMessage()),
                                new ReplyToMessageFlow(client.replyToMessage()),
                                new MoveMessageFlow(client.moveMessage()),
                                new SetMessageFlagsFlow(client.setMessageFlags())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("outlook-mail-support-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }
}

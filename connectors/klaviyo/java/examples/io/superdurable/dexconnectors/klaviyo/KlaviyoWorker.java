// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.klaviyo;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Arrays;
import java.util.Objects;

/** Serve all three Klaviyo operations on the named klaviyo connection. */
public final class KlaviyoWorker {
    private KlaviyoWorker() {}

    /** Start a Worker with the private API key supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        SecretString key =
                new SecretString(
                        Objects.requireNonNull(
                                System.getenv("KLAVIYO_PRIVATE_API_KEY"),
                                "KLAVIYO_PRIVATE_API_KEY is required"));
        KlaviyoClient client = new KlaviyoClient(call -> key);
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new GetProfileFlow(client.getProfile()),
                                new ListProfilesFlow(client.listProfiles()),
                                new CreateEventFlow(client.createEvent())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("klaviyo-blobs").toString(),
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

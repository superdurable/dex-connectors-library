// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;
import java.util.Arrays;

/** Serve the read-only Zoho CRM queries on the named zoho-crm-sales connection. */
public final class ZohoCrmWorker {
    private ZohoCrmWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(ZohoCrmClient.fromProject(storage.load(), ZohoExampleOperations.CONNECTION_NAME));
        }
    }

    private static void serve(ZohoCrmClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new FindRecordsFlow(client.findRecords()),
                                new GetRecordFlow(client.getRecord()),
                                new ListModifiedRecordsFlow(client.listModifiedRecords()),
                                new ListModuleFieldsFlow(client.listModuleFields()),
                                new UpsertRecordFlow(client.upsertRecord()),
                                new UpdateRecordFlow(client.updateRecord())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("zoho-crm-sales-blobs").toString(),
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

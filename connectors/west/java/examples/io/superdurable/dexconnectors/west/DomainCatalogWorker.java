// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.west;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.west.DomainCatalog.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the domain catalog Flow with the static west connection. */
public final class DomainCatalogWorker {
    private DomainCatalogWorker() {}

    /** Start a Worker with the West.cn reseller connection from the Dex project. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(new DomainCatalogFlow(DomainCatalog.fromProject(storage.load(), "west")));
        }
    }

    private static void serve(DomainCatalogFlow flow) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("west-domain-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    /** One provider query followed by completion with its domain catalog. */
    public static final class DomainCatalogFlow implements Flow<ListDomainsInput> {
        private final QueryStep<
                        ListDomainsInput, ListDomainsInput, ListDomainsOutput, ListDomainsResult>
                query;
        private final ReturnDomains complete = new ReturnDomains();

        /** Bind the operation during Worker registration. */
        public DomainCatalogFlow(ListDomainsOperation operation) {
            query =
                    new QueryStep<
                            ListDomainsInput,
                            ListDomainsInput,
                            ListDomainsOutput,
                            ListDomainsResult>(
                            DomainCatalog.newListDomainsStep(
                                            "ListDomains",
                                            ListDomainsInput.class,
                                            new StepAnnotations(
                                                    "domain-catalog",
                                                    "Domain catalog",
                                                    "Read the available domain catalog."),
                                            operation,
                                            new ConnectionRef("west", "west"),
                                            input -> input)
                                    .branch("listed", ReturnDomains.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaWestDomainCatalog";
        }

        @Override
        public StepList<ListDomainsInput> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:domain-catalog group-label:"Domain catalog"
    // dex:explanation text:"Complete with the provider's visible domain catalog."
    public static final class ReturnDomains implements Step<ListDomainsResult> {
        @Override
        public Class<ListDomainsResult> getInputType() {
            return ListDomainsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListDomainsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

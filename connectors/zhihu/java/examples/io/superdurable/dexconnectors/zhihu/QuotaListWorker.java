// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zhihu;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.zhihu.QuotaList.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the account quota Flow with the static zhihu connection. */
public final class QuotaListWorker {
    private QuotaListWorker() {}

    /** Start a Worker with the token supplied through its process environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        SecretString token =
                new SecretString(
                        java.util.Objects.requireNonNull(
                                System.getenv("ZHIHU_ACCESS_SECRET"),
                                "ZHIHU_ACCESS_SECRET is required"));
        QuotaListFlow flow = new QuotaListFlow(new ListQuotasOperation(call -> token));
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("quota-list-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    /** Empty Flow input for reading the configured connection's account quota. */
    @com.fasterxml.jackson.annotation.JsonPropertyOrder({})
    public static final class QuotaListRequest {}

    /** Read the account quota and return the aggregate result. */
    public static final class QuotaListFlow implements Flow<QuotaListRequest> {
        private final QueryStep<QuotaListRequest, ListQuotasInput, QuotaPage, ListQuotasResult>
                query;
        private final ReturnQuota complete = new ReturnQuota();

        /** Bind the operation during Worker registration. */
        public QuotaListFlow(ListQuotasOperation operation) {
            query =
                    new QueryStep<QuotaListRequest, ListQuotasInput, QuotaPage, ListQuotasResult>(
                            QuotaList.newListQuotasStep(
                                            "ListQuotas",
                                            QuotaListRequest.class,
                                            new StepAnnotations(
                                                    "quota-list",
                                                    "Account quota",
                                                    "Read the account quota for the configured"
                                                            + " connection."),
                                            operation,
                                            new ConnectionRef("zhihu", "zhihu"),
                                            ignored -> new ListQuotasInput())
                                    .branch("listed", ReturnQuota.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaZhihuQuotaList";
        }

        @Override
        public StepList<QuotaListRequest> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:quota-list group-label:"Account quota"
    // dex:explanation text:"Complete with the provider's account quota."
    public static final class ReturnQuota implements Step<ListQuotasResult> {
        @Override
        public Class<ListQuotasResult> getInputType() {
            return ListQuotasResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListQuotasResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

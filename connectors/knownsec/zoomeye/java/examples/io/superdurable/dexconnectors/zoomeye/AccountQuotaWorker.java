// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zoomeye;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.zoomeye.AccountQuota.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the account quota Flow with the static zoomeye connection. */
public final class AccountQuotaWorker {
    private AccountQuotaWorker() {}

    /** Start a Worker with the token supplied through its process environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        SecretString token =
                new SecretString(
                        java.util.Objects.requireNonNull(
                                System.getenv("ZOOMEYE_API_KEY"), "ZOOMEYE_API_KEY is required"));
        AccountQuotaFlow flow = new AccountQuotaFlow(new GetAccountQuotaOperation(call -> token));
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("account-quota-blobs").toString(),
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
    public static final class AccountQuotaRequest {}

    /** Read the account quota and return the aggregate result. */
    public static final class AccountQuotaFlow implements Flow<AccountQuotaRequest> {
        private final QueryStep<
                        AccountQuotaRequest,
                        GetAccountQuotaInput,
                        GetAccountQuotaOutput,
                        GetAccountQuotaResult>
                query;
        private final ReturnQuota complete = new ReturnQuota();

        /** Bind the operation during Worker registration. */
        public AccountQuotaFlow(GetAccountQuotaOperation operation) {
            query =
                    new QueryStep<
                            AccountQuotaRequest,
                            GetAccountQuotaInput,
                            GetAccountQuotaOutput,
                            GetAccountQuotaResult>(
                            AccountQuota.newGetAccountQuotaStep(
                                            "GetAccountQuota",
                                            AccountQuotaRequest.class,
                                            new StepAnnotations(
                                                    "account-quota",
                                                    "Account quota",
                                                    "Read the account quota for the configured"
                                                            + " connection."),
                                            operation,
                                            new ConnectionRef("zoomeye", "zoomeye"),
                                            ignored -> new GetAccountQuotaInput())
                                    .branch("fetched", ReturnQuota.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaZoomEyeAccountQuota";
        }

        @Override
        public StepList<AccountQuotaRequest> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:account-quota group-label:"Account quota"
    // dex:explanation text:"Complete with the provider's account quota."
    public static final class ReturnQuota implements Step<GetAccountQuotaResult> {
        @Override
        public Class<GetAccountQuotaResult> getInputType() {
            return GetAccountQuotaResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetAccountQuotaResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

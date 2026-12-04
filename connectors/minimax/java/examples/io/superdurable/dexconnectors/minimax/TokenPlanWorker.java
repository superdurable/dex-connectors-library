// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.minimax;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.minimax.TokenPlan.*;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the Token Plan usage Flow with the static minimax connection. */
public final class TokenPlanWorker {
    private TokenPlanWorker() {}

    /** Start a Worker with the token supplied through its process environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        SecretString token =
                new SecretString(
                        java.util.Objects.requireNonNull(
                                System.getenv("MINIMAX_API_KEY"), "MINIMAX_API_KEY is required"));
        TokenPlanFlow flow = new TokenPlanFlow(new GetTokenPlanRemainsOperation(call -> token));
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("token-plan-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    /** Empty Flow input for reading the configured connection's Token Plan usage. */
    @com.fasterxml.jackson.annotation.JsonPropertyOrder({})
    public static final class TokenPlanRequest {}

    /** Read the Token Plan usage and return the aggregate result. */
    public static final class TokenPlanFlow implements Flow<TokenPlanRequest> {
        private final QueryStep<
                        TokenPlanRequest,
                        GetTokenPlanRemainsInput,
                        GetTokenPlanRemainsOutput,
                        GetTokenPlanRemainsResult>
                query;
        private final ReturnPlanUsage complete = new ReturnPlanUsage();

        /** Bind the operation during Worker registration. */
        public TokenPlanFlow(GetTokenPlanRemainsOperation operation) {
            query =
                    new QueryStep<
                            TokenPlanRequest,
                            GetTokenPlanRemainsInput,
                            GetTokenPlanRemainsOutput,
                            GetTokenPlanRemainsResult>(
                            TokenPlan.newGetTokenPlanRemainsStep(
                                            "GetTokenPlanRemains",
                                            TokenPlanRequest.class,
                                            new StepAnnotations(
                                                    "token-plan",
                                                    "Token Plan usage",
                                                    "Read the Token Plan usage for the configured"
                                                            + " connection."),
                                            operation,
                                            new ConnectionRef("minimax", "minimax"),
                                            ignored -> new GetTokenPlanRemainsInput())
                                    .branch("fetched", ReturnPlanUsage.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaMiniMaxTokenPlan";
        }

        @Override
        public StepList<TokenPlanRequest> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:token-plan group-label:"Token Plan usage"
    // dex:explanation text:"Complete with the provider's Token Plan usage."
    public static final class ReturnPlanUsage implements Step<GetTokenPlanRemainsResult> {
        @Override
        public Class<GetTokenPlanRemainsResult> getInputType() {
            return GetTokenPlanRemainsResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetTokenPlanRemainsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

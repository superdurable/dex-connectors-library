// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.ip138;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.ip138.TokenUsage.*;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the token usage Flow with the static ip138 connection. */
public final class TokenUsageWorker {
    private TokenUsageWorker() {}

    /** Start a Worker with the token supplied through its process environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        SecretString token =
                new SecretString(
                        java.util.Objects.requireNonNull(
                                System.getenv("IP138_TOKEN"), "IP138_TOKEN is required"));
        TokenUsageFlow flow = new TokenUsageFlow(new GetTokenUsageOperation(call -> token));
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("token-usage-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    /** Empty Flow input for reading the configured connection's token usage. */
    @com.fasterxml.jackson.annotation.JsonPropertyOrder({})
    public static final class TokenUsageRequest {}

    /** Read the token usage and return the aggregate result. */
    public static final class TokenUsageFlow implements Flow<TokenUsageRequest> {
        private final QueryStep<
                        TokenUsageRequest,
                        GetTokenUsageInput,
                        GetTokenUsageOutput,
                        GetTokenUsageResult>
                query;
        private final ReturnUsage complete = new ReturnUsage();

        /** Bind the operation during Worker registration. */
        public TokenUsageFlow(GetTokenUsageOperation operation) {
            query =
                    new QueryStep<
                            TokenUsageRequest,
                            GetTokenUsageInput,
                            GetTokenUsageOutput,
                            GetTokenUsageResult>(
                            TokenUsage.newGetTokenUsageStep(
                                            "GetTokenUsage",
                                            TokenUsageRequest.class,
                                            new StepAnnotations(
                                                    "token-usage",
                                                    "Token usage",
                                                    "Read the token usage for the configured"
                                                        + " connection."),
                                            operation,
                                            new ConnectionRef("ip138", "ip138"),
                                            ignored -> new GetTokenUsageInput())
                                    .branch("found", ReturnUsage.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaIP138TokenUsage";
        }

        @Override
        public StepList<TokenUsageRequest> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:token-usage group-label:"Token usage"
    // dex:explanation text:"Complete with the provider's token usage."
    public static final class ReturnUsage implements Step<GetTokenUsageResult> {
        @Override
        public Class<GetTokenUsageResult> getInputType() {
            return GetTokenUsageResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetTokenUsageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

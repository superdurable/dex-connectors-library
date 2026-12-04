// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wxpusher;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.wxpusher.SubscriberCount.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the subscription count Flow with the static wxpusher connection. */
public final class SubscriberCountWorker {
    private SubscriberCountWorker() {}

    /** Start a Worker with the token supplied through its process environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        SecretString token =
                new SecretString(
                        java.util.Objects.requireNonNull(
                                System.getenv("WXPUSHER_APP_TOKEN"),
                                "WXPUSHER_APP_TOKEN is required"));
        SubscriberCountFlow flow =
                new SubscriberCountFlow(new GetSubscriberCountOperation(call -> token));
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("subscription-count-blobs")
                                                .toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    /** Empty Flow input for reading the configured connection's subscription count. */
    @com.fasterxml.jackson.annotation.JsonPropertyOrder({})
    public static final class SubscriberCountRequest {}

    /** Read the subscription count and return the aggregate result. */
    public static final class SubscriberCountFlow implements Flow<SubscriberCountRequest> {
        private final QueryStep<
                        SubscriberCountRequest,
                        GetSubscriberCountInput,
                        SubscriberCountResult,
                        GetSubscriberCountResult>
                query;
        private final ReturnCount complete = new ReturnCount();

        /** Bind the operation during Worker registration. */
        public SubscriberCountFlow(GetSubscriberCountOperation operation) {
            query =
                    new QueryStep<
                            SubscriberCountRequest,
                            GetSubscriberCountInput,
                            SubscriberCountResult,
                            GetSubscriberCountResult>(
                            SubscriberCount.newGetSubscriberCountStep(
                                            "GetSubscriberCount",
                                            SubscriberCountRequest.class,
                                            new StepAnnotations(
                                                    "subscription-count",
                                                    "Subscription count",
                                                    "Read the subscription count for the configured"
                                                        + " connection."),
                                            operation,
                                            new ConnectionRef("wxpusher", "wxpusher"),
                                            ignored -> new GetSubscriberCountInput())
                                    .branch("counted", ReturnCount.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaWxPusherSubscriberCount";
        }

        @Override
        public StepList<SubscriberCountRequest> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:subscription-count group-label:"Subscription count"
    // dex:explanation text:"Complete with the provider's subscription count."
    public static final class ReturnCount implements Step<GetSubscriberCountResult> {
        @Override
        public Class<GetSubscriberCountResult> getInputType() {
            return GetSubscriberCountResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetSubscriberCountResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

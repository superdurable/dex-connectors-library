// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.bmob;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.bmob.ClassCount.*;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the class count Flow with the static bmob connection. */
public final class ClassCountWorker {
    private ClassCountWorker() {}

    /** Start a Worker with the token supplied through its process environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        String baseUrl =
                java.util.Objects.requireNonNull(
                        System.getenv("BMOB_BASE_URL"), "BMOB_BASE_URL is required");
        ClassCount.Credentials keys =
                new ClassCount.Credentials(
                        new SecretString(
                                java.util.Objects.requireNonNull(
                                        System.getenv("BMOB_APPLICATION_ID"))),
                        new SecretString(
                                java.util.Objects.requireNonNull(
                                        System.getenv("BMOB_REST_API_KEY"))));
        ClassCountFlow flow =
                new ClassCountFlow(new CountClassObjectsOperation(call -> keys, baseUrl));
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("class-count-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    /** Select the Bmob class whose objects should be counted. */
    public static final class ClassCountRequest {
        /** Case-sensitive class name from the app's Data console. */
        public String className;
    }

    /** Read the class count and return the aggregate result. */
    public static final class ClassCountFlow implements Flow<ClassCountRequest> {
        private final QueryStep<
                        ClassCountRequest,
                        CountClassObjectsInput,
                        CountClassObjectsOutput,
                        CountClassObjectsResult>
                query;
        private final ReturnCount complete = new ReturnCount();

        /** Bind the operation during Worker registration. */
        public ClassCountFlow(CountClassObjectsOperation operation) {
            query =
                    new QueryStep<
                            ClassCountRequest,
                            CountClassObjectsInput,
                            CountClassObjectsOutput,
                            CountClassObjectsResult>(
                            ClassCount.newCountClassObjectsStep(
                                            "CountClassObjects",
                                            ClassCountRequest.class,
                                            new StepAnnotations(
                                                    "class-count",
                                                    "Class count",
                                                    "Read the class count for the configured"
                                                            + " connection."),
                                            operation,
                                            new ConnectionRef("bmob", "bmob"),
                                            request ->
                                                    new CountClassObjectsInput(request.className))
                                    .branch("counted", ReturnCount.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaBmobClassCount";
        }

        @Override
        public StepList<ClassCountRequest> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:class-count group-label:"Class count"
    // dex:explanation text:"Complete with the provider's class count."
    public static final class ReturnCount implements Step<CountClassObjectsResult> {
        @Override
        public Class<CountClassObjectsResult> getInputType() {
            return CountClassObjectsResult.class;
        }

        @Override
        public StepDecision execute(Context context, CountClassObjectsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

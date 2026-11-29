// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fit2cloud;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.fit2cloud.PostDirectory.*;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the post lookup Flow with the static fit2cloud connection. */
public final class PostDirectoryWorker {
    private PostDirectoryWorker() {}

    /** Start a Worker with the named Dex project connection. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        PostDirectoryFlow flow =
                new PostDirectoryFlow(
                        PostDirectory.fromProject(
                                io.superdurable.dexconnectors.sdk.projectconfig
                                        .ProjectConfigurationLoader.loadFromEnvironment(
                                        System.getenv(), null),
                                "fit2cloud"));
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("post-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    /** One provider query followed by completion with its post catalog. */
    public static final class PostDirectoryFlow implements Flow<ListPostsInput> {
        private final QueryStep<ListPostsInput, ListPostsInput, ListPostsOutput, ListPostsResult>
                query;
        private final ReturnPosts complete = new ReturnPosts();

        /** Bind the operation during Worker registration. */
        public PostDirectoryFlow(ListPostsOperation operation) {
            query =
                    new QueryStep<ListPostsInput, ListPostsInput, ListPostsOutput, ListPostsResult>(
                            PostDirectory.newListPostsStep(
                                            "ListPosts",
                                            ListPostsInput.class,
                                            new StepAnnotations(
                                                    "post-directory",
                                                    "post catalog",
                                                    "Read the available post catalog."),
                                            operation,
                                            new ConnectionRef("fit2cloud", "fit2cloud"),
                                            input -> input)
                                    .branch("listed", ReturnPosts.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaHaloPostDirectory";
        }

        @Override
        public StepList<ListPostsInput> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:post-directory group-label:"post catalog"
    // dex:explanation text:"Complete with the provider's visible post catalog."
    public static final class ReturnPosts implements Step<ListPostsResult> {
        @Override
        public Class<ListPostsResult> getInputType() {
            return ListPostsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListPostsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

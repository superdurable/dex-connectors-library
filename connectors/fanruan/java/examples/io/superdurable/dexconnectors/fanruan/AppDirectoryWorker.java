// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fanruan;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.fanruan.AppDirectory.*;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the app lookup Flow with the static fanruan connection. */
public final class AppDirectoryWorker {
    private AppDirectoryWorker() {}

    /** Start a Worker with the configured Dex project connection. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AppDirectoryFlow flow =
                new AppDirectoryFlow(
                        AppDirectory.fromProject(
                                io.superdurable.dexconnectors.sdk.projectconfig
                                        .ProjectConfigurationLoader.loadFromEnvironment(
                                        System.getenv(), null),
                                "fanruan"));
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("app-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    /** One provider query followed by completion with its app catalog. */
    public static final class AppDirectoryFlow implements Flow<ListAppsPageInput> {
        private final QueryStep<
                        ListAppsPageInput,
                        ListAppsPageInput,
                        ListAppsPageOutput,
                        ListAppsPageResult>
                query;
        private final ReturnApps complete = new ReturnApps();

        /** Bind the operation during Worker registration. */
        public AppDirectoryFlow(ListAppsPageOperation operation) {
            query =
                    new QueryStep<
                            ListAppsPageInput,
                            ListAppsPageInput,
                            ListAppsPageOutput,
                            ListAppsPageResult>(
                            AppDirectory.newListAppsPageStep(
                                            "ListAppsPage",
                                            ListAppsPageInput.class,
                                            new StepAnnotations(
                                                    "app-directory",
                                                    "App catalog",
                                                    "Read the available app catalog."),
                                            operation,
                                            new ConnectionRef("fanruan", "fanruan"),
                                            input -> input)
                                    .branch("listed", ReturnApps.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaJiandaoyunAppDirectory";
        }

        @Override
        public StepList<ListAppsPageInput> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:app-directory group-label:"App catalog"
    // dex:explanation text:"Complete with the provider's visible app catalog."
    public static final class ReturnApps implements Step<ListAppsPageResult> {
        @Override
        public Class<ListAppsPageResult> getInputType() {
            return ListAppsPageResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListAppsPageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

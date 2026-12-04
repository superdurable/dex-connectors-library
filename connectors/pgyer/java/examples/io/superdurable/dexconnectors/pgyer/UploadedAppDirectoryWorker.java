// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pgyer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import io.superdurable.dexconnectors.pgyer.UploadedAppDirectory.*;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the uploaded app lookup Flow with the static pgyer connection. */
public final class UploadedAppDirectoryWorker {
    private UploadedAppDirectoryWorker() {}

    /** Start a Worker with the named Dex project connection. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            UploadedAppDirectoryFlow flow =
                    new UploadedAppDirectoryFlow(
                            UploadedAppDirectory.fromProject(storage.load(), "pgyer"));
            Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
            try (BlobCache cache =
                            BlobCache.open(
                                    new BlobCacheConfig(
                                            Files.createTempDirectory("uploaded-app-blobs")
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
    }

    /** One provider query followed by completion with its uploaded app catalog. */
    public static final class UploadedAppDirectoryFlow implements Flow<ListUploadedAppsInput> {
        private final QueryStep<
                        ListUploadedAppsInput,
                        ListUploadedAppsInput,
                        UploadedAppPage,
                        ListUploadedAppsResult>
                query;
        private final ReturnUploadedApps complete = new ReturnUploadedApps();

        /** Bind the operation during Worker registration. */
        public UploadedAppDirectoryFlow(ListUploadedAppsOperation operation) {
            query =
                    new QueryStep<
                            ListUploadedAppsInput,
                            ListUploadedAppsInput,
                            UploadedAppPage,
                            ListUploadedAppsResult>(
                            UploadedAppDirectory.newListUploadedAppsStep(
                                            "ListUploadedApps",
                                            ListUploadedAppsInput.class,
                                            new StepAnnotations(
                                                    "uploaded-app-directory",
                                                    "uploaded app catalog",
                                                    "Read the available uploaded app catalog."),
                                            operation,
                                            new ConnectionRef("pgyer", "pgyer"),
                                            input -> input)
                                    .branch("listed", ReturnUploadedApps.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaPgyerUploadedAppDirectory";
        }

        @Override
        public StepList<ListUploadedAppsInput> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:uploaded-app-directory group-label:"uploaded app catalog"
    // dex:explanation text:"Complete with the provider's visible uploaded app catalog."
    public static final class ReturnUploadedApps implements Step<ListUploadedAppsResult> {
        @Override
        public Class<ListUploadedAppsResult> getInputType() {
            return ListUploadedAppsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListUploadedAppsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

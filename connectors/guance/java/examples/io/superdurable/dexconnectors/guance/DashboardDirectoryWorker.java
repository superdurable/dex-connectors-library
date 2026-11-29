// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.guance;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.guance.DashboardDirectory.*;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the dashboard lookup Flow with the static guance connection. */
public final class DashboardDirectoryWorker {
    private DashboardDirectoryWorker() {}

    /** Start a Worker with the configured Dex project connection. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        DashboardDirectoryFlow flow =
                new DashboardDirectoryFlow(
                        DashboardDirectory.fromProject(
                                io.superdurable.dexconnectors.sdk.projectconfig
                                        .ProjectConfigurationLoader.loadFromEnvironment(
                                        System.getenv(), null),
                                "guance"));
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("dashboard-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    /** One provider query followed by completion with its dashboard catalog. */
    public static final class DashboardDirectoryFlow implements Flow<ListDashboardsPageInput> {
        private final QueryStep<
                        ListDashboardsPageInput,
                        ListDashboardsPageInput,
                        ListDashboardsPageOutput,
                        ListDashboardsPageResult>
                query;
        private final ReturnDashboards complete = new ReturnDashboards();

        /** Bind the operation during Worker registration. */
        public DashboardDirectoryFlow(ListDashboardsPageOperation operation) {
            query =
                    new QueryStep<
                            ListDashboardsPageInput,
                            ListDashboardsPageInput,
                            ListDashboardsPageOutput,
                            ListDashboardsPageResult>(
                            DashboardDirectory.newListDashboardsPageStep(
                                            "ListDashboardsPage",
                                            ListDashboardsPageInput.class,
                                            new StepAnnotations(
                                                    "dashboard-directory",
                                                    "Dashboard catalog",
                                                    "Read the available dashboard catalog."),
                                            operation,
                                            new ConnectionRef("guance", "guance"),
                                            input -> input)
                                    .branch("listed", ReturnDashboards.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaGuanceDashboardDirectory";
        }

        @Override
        public StepList<ListDashboardsPageInput> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:dashboard-directory group-label:"Dashboard catalog"
    // dex:explanation text:"Complete with the provider's visible dashboard catalog."
    public static final class ReturnDashboards implements Step<ListDashboardsPageResult> {
        @Override
        public Class<ListDashboardsPageResult> getInputType() {
            return ListDashboardsPageResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListDashboardsPageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

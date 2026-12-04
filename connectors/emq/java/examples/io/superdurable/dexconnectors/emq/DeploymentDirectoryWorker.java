// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.emq;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.emq.DeploymentDirectory.*;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the deployments Flow with the static emq connection. */
public final class DeploymentDirectoryWorker {
    private DeploymentDirectoryWorker() {}

    /** Start a Worker with project credentials supplied through its process environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        DeploymentDirectory.Credentials account =
                new DeploymentDirectory.Credentials(
                        new SecretString(
                                java.util.Objects.requireNonNull(
                                        System.getenv("EMQX_PLATFORM_API_KEY"),
                                        "EMQX_PLATFORM_API_KEY is required")),
                        new SecretString(
                                java.util.Objects.requireNonNull(
                                        System.getenv("EMQX_PLATFORM_API_SECRET"),
                                        "EMQX_PLATFORM_API_SECRET is required")));
        String endpoint =
                java.util.Objects.requireNonNull(
                        System.getenv("EMQX_PLATFORM_ENDPOINT"),
                        "EMQX_PLATFORM_ENDPOINT is required");
        DeploymentDirectoryFlow flow =
                new DeploymentDirectoryFlow(
                        new ListDeploymentsOperation(endpoint, call -> account));
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("deployment-list-blobs")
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

    /** Empty Flow input for reading the configured connection's deployments. */
    @com.fasterxml.jackson.annotation.JsonPropertyOrder({})
    public static final class DeploymentDirectoryRequest {}

    /** Read the deployments and return the aggregate result. */
    public static final class DeploymentDirectoryFlow implements Flow<DeploymentDirectoryRequest> {
        private final QueryStep<
                        DeploymentDirectoryRequest,
                        ListDeploymentsInput,
                        ListDeploymentsOutput,
                        ListDeploymentsResult>
                query;
        private final ReturnDeployments complete = new ReturnDeployments();

        /** Bind the operation during Worker registration. */
        public DeploymentDirectoryFlow(ListDeploymentsOperation operation) {
            query =
                    new QueryStep<
                            DeploymentDirectoryRequest,
                            ListDeploymentsInput,
                            ListDeploymentsOutput,
                            ListDeploymentsResult>(
                            DeploymentDirectory.newListDeploymentsStep(
                                            "ListDeployments",
                                            DeploymentDirectoryRequest.class,
                                            new StepAnnotations(
                                                    "deployment-list",
                                                    "Deployments",
                                                    "Read the deployments for the configured"
                                                            + " connection."),
                                            operation,
                                            new ConnectionRef("emq", "emq"),
                                            ignored -> new ListDeploymentsInput())
                                    .branch("listed", ReturnDeployments.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaEMQDeploymentDirectory";
        }

        @Override
        public StepList<DeploymentDirectoryRequest> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:deployment-list group-label:"Deployments"
    // dex:explanation text:"Complete with the provider's deployments."
    public static final class ReturnDeployments implements Step<ListDeploymentsResult> {
        @Override
        public Class<ListDeploymentsResult> getInputType() {
            return ListDeploymentsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListDeploymentsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

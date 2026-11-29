// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.agora;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.agora.AgentDirectory.*;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the running agents Flow with the static agora connection. */
public final class AgentDirectoryWorker {
    private AgentDirectoryWorker() {}

    /** Start a Worker with project credentials supplied through its process environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AgentDirectory.Credentials account =
                new AgentDirectory.Credentials(
                        System.getenv("AGORA_APP_ID"),
                        System.getenv("AGORA_CUSTOMER_ID"),
                        new SecretString(
                                java.util.Objects.requireNonNull(
                                        System.getenv("AGORA_CUSTOMER_SECRET"),
                                        "AGORA_CUSTOMER_SECRET is required")));
        AgentDirectoryFlow flow =
                new AgentDirectoryFlow(new ListRunningAgentsOperation(call -> account));
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("agent-list-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    /** Empty Flow input for reading the configured connection's running agents. */
    @com.fasterxml.jackson.annotation.JsonPropertyOrder({})
    public static final class AgentDirectoryRequest {}

    /** Read the running agents and return the aggregate result. */
    public static final class AgentDirectoryFlow implements Flow<AgentDirectoryRequest> {
        private final QueryStep<
                        AgentDirectoryRequest,
                        ListRunningAgentsInput,
                        RunningAgents,
                        ListRunningAgentsResult>
                query;
        private final ReturnAgents complete = new ReturnAgents();

        /** Bind the operation during Worker registration. */
        public AgentDirectoryFlow(ListRunningAgentsOperation operation) {
            query =
                    new QueryStep<
                            AgentDirectoryRequest,
                            ListRunningAgentsInput,
                            RunningAgents,
                            ListRunningAgentsResult>(
                            AgentDirectory.newListRunningAgentsStep(
                                            "ListRunningAgents",
                                            AgentDirectoryRequest.class,
                                            new StepAnnotations(
                                                    "agent-list",
                                                    "Running agents",
                                                    "Read the running agents for the configured"
                                                            + " connection."),
                                            operation,
                                            new ConnectionRef("agora", "agora"),
                                            ignored -> new ListRunningAgentsInput())
                                    .branch("listed", ReturnAgents.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaAgoraAgentDirectory";
        }

        @Override
        public StepList<AgentDirectoryRequest> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:agent-list group-label:"Running agents"
    // dex:explanation text:"Complete with the provider's running agents."
    public static final class ReturnAgents implements Step<ListRunningAgentsResult> {
        @Override
        public Class<ListRunningAgentsResult> getInputType() {
            return ListRunningAgentsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListRunningAgentsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

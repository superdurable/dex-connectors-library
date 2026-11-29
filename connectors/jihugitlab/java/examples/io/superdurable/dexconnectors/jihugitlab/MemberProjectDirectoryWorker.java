// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jihugitlab;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import io.superdurable.dexconnectors.jihugitlab.MemberProjectDirectory.*;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the project lookup Flow with the static jihugitlab connection. */
public final class MemberProjectDirectoryWorker {
    private MemberProjectDirectoryWorker() {}

    /** Start a Worker with the named Dex project connection. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            MemberProjectDirectoryFlow flow =
                    new MemberProjectDirectoryFlow(
                            MemberProjectDirectory.fromProject(storage.load(), "jihugitlab"));
            Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
            try (BlobCache cache =
                            BlobCache.open(
                                    new BlobCacheConfig(
                                            Files.createTempDirectory("project-blobs").toString(),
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

    /** One provider query followed by completion with its project catalog. */
    public static final class MemberProjectDirectoryFlow implements Flow<ListMemberProjectsInput> {
        private final QueryStep<
                        ListMemberProjectsInput,
                        ListMemberProjectsInput,
                        ListMemberProjectsOutput,
                        ListMemberProjectsResult>
                query;
        private final ReturnProjects complete = new ReturnProjects();

        /** Bind the operation during Worker registration. */
        public MemberProjectDirectoryFlow(ListMemberProjectsOperation operation) {
            query =
                    new QueryStep<
                            ListMemberProjectsInput,
                            ListMemberProjectsInput,
                            ListMemberProjectsOutput,
                            ListMemberProjectsResult>(
                            MemberProjectDirectory.newListMemberProjectsStep(
                                            "ListMemberProjects",
                                            ListMemberProjectsInput.class,
                                            new StepAnnotations(
                                                    "member-project-directory",
                                                    "project catalog",
                                                    "Read the available project catalog."),
                                            operation,
                                            new ConnectionRef("jihugitlab", "jihugitlab"),
                                            input -> input)
                                    .branch("listed", ReturnProjects.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaJiHuGitLabMemberProjectDirectory";
        }

        @Override
        public StepList<ListMemberProjectsInput> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:member-project-directory group-label:"project catalog"
    // dex:explanation text:"Complete with the provider's visible project catalog."
    public static final class ReturnProjects implements Step<ListMemberProjectsResult> {
        @Override
        public Class<ListMemberProjectsResult> getInputType() {
            return ListMemberProjectsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListMemberProjectsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

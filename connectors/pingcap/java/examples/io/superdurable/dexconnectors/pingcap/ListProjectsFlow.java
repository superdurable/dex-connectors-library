// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pingcap;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.pingcap.PingCAPSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of projects visible to the TiDB Cloud key. */
public final class ListProjectsFlow implements Flow<ListProjectsInput> {
    private final QueryStep<
                    ListProjectsInput, ListProjectsInput, ListProjectsOutput, ListProjectsResult>
            query;
    private final ReturnListProjectsOutput complete = new ReturnListProjectsOutput();

    /** Bind the PingCAP query when the Worker registers this Flow. */
    public ListProjectsFlow(Query<ListProjectsInput, ListProjectsOutput> operation) {
        query =
                new QueryStep<
                        ListProjectsInput,
                        ListProjectsInput,
                        ListProjectsOutput,
                        ListProjectsResult>(
                        PingCAPSteps.newListProjectsStep(
                                        "ListProjects",
                                        ListProjectsInput.class,
                                        new StepAnnotations(
                                                "pingcap",
                                                "PingCAP",
                                                "List one page of projects visible to the TiDB"
                                                    + " Cloud key."),
                                        operation,
                                        new ConnectionRef("pingcap", "pingcap"),
                                        input -> input)
                                .branch("listed", ReturnListProjectsOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPingCAPListProjects";
    }

    @Override
    public StepList<ListProjectsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:pingcap group-label:"PingCAP"
    // dex:explanation text:"Return the selected PingCAP result."
    public static final class ReturnListProjectsOutput implements Step<ListProjectsResult> {
        @Override
        public Class<ListProjectsResult> getInputType() {
            return ListProjectsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListProjectsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

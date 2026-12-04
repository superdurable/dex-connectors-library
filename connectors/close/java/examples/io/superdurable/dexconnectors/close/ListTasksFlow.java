// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read a page of tasks from Close. */
public final class ListTasksFlow implements Flow<ListTasksFlow.ListTasksRequest> {
    /** Read a page of tasks from Close. */
    public static final class ListTasksRequest {
        /** LeadID identifies the parent lead. */
        public String leadId;

        /** Skip is the zero-based offset. */
        public long skip;

        /** Limit caps records; zero uses 100. */
        public long limit;
    }

    private final QueryStep<ListTasksRequest, ListTasksInput, TaskPage, ListTasksResult> query;
    private final ReturnTaskPage complete = new ReturnTaskPage();

    /** Bind the Close query when the Worker registers this Flow. */
    public ListTasksFlow(Query<ListTasksInput, TaskPage> operation) {
        query =
                new QueryStep<ListTasksRequest, ListTasksInput, TaskPage, ListTasksResult>(
                        CloseSteps.newListTasksStep(
                                        "ListTasks",
                                        ListTasksRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Read a page of tasks from Close."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input ->
                                                new ListTasksInput(
                                                        input.leadId, input.skip, input.limit))
                                .branch("listed", ReturnTaskPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseListTasks";
    }

    @Override
    public StepList<ListTasksRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnTaskPage implements Step<ListTasksResult> {
        @Override
        public Class<ListTasksResult> getInputType() {
            return ListTasksResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListTasksResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

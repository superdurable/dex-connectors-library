// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one page of tasks. */
public final class ListTasksFlow implements Flow<ListTasksInput> {
    private final QueryStep<ListTasksInput, ListTasksInput, TaskPage, ListTasksResult> query;
    private final ReturnTaskPage complete = new ReturnTaskPage();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public ListTasksFlow(Query<ListTasksInput, TaskPage> operation) {
        query =
                new QueryStep<ListTasksInput, ListTasksInput, TaskPage, ListTasksResult>(
                        HarvestSteps.newListTasksStep(
                                        "ListTasks",
                                        ListTasksInput.class,
                                        new StepAnnotations(
                                                "records", "Records", "Read one page of tasks."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("listed", ReturnTaskPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestListTasks";
    }

    @Override
    public StepList<ListTasksInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the page of tasks."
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

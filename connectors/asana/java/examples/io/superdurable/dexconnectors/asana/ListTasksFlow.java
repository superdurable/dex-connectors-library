// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.asana.AsanaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one page of tasks in a project or section. */
public final class ListTasksFlow implements Flow<ListTasksInput> {
    private final QueryStep<ListTasksInput, ListTasksInput, ListTasksOutput, ListTasksResult> query;
    private final ReturnListTasksOutput complete = new ReturnListTasksOutput();

    /** Bind the Asana query when the Worker registers this Flow. */
    public ListTasksFlow(Query<ListTasksInput, ListTasksOutput> operation) {
        query =
                new QueryStep<ListTasksInput, ListTasksInput, ListTasksOutput, ListTasksResult>(
                        AsanaSteps.newListTasksStep(
                                        "ListTasks",
                                        ListTasksInput.class,
                                        new StepAnnotations(
                                                "asana",
                                                "Asana",
                                                "Read one page of tasks in a project or section."),
                                        operation,
                                        new ConnectionRef("asana", "asana"),
                                        input -> input)
                                .branch("listed", ReturnListTasksOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaAsanaListTasks";
    }

    @Override
    public StepList<ListTasksInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:asana group-label:"Asana"
    // dex:explanation text:"Return the listTasks result."
    public static final class ReturnListTasksOutput implements Step<ListTasksResult> {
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

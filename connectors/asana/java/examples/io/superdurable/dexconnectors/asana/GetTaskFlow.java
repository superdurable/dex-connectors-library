// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.asana.AsanaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read a task with its notes, workspace and custom fields. */
public final class GetTaskFlow implements Flow<GetTaskInput> {
    private final QueryStep<GetTaskInput, GetTaskInput, Task, GetTaskResult> query;
    private final ReturnTask complete = new ReturnTask();

    /** Bind the Asana query when the Worker registers this Flow. */
    public GetTaskFlow(Query<GetTaskInput, Task> operation) {
        query =
                new QueryStep<GetTaskInput, GetTaskInput, Task, GetTaskResult>(
                        AsanaSteps.newGetTaskStep(
                                        "GetTask",
                                        GetTaskInput.class,
                                        new StepAnnotations(
                                                "asana",
                                                "Asana",
                                                "Read a task with notes, workspace and custom"
                                                    + " fields."),
                                        operation,
                                        new ConnectionRef("asana", "asana"),
                                        input -> input)
                                .branch("found", ReturnTask.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaAsanaGetTask";
    }

    @Override
    public StepList<GetTaskInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:asana group-label:"Asana"
    // dex:explanation text:"Return the getTask result."
    public static final class ReturnTask implements Step<GetTaskResult> {
        @Override
        public Class<GetTaskResult> getInputType() {
            return GetTaskResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetTaskResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

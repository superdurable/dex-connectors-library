// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Harvest task. */
public final class CreateTaskFlow implements Flow<CreateTaskInput> {
    private final MutationStep<CreateTaskInput, CreateTaskInput, TaskRecord, CreateTaskResult>
            creation;
    private final ReturnCreateTaskRecord complete = new ReturnCreateTaskRecord();

    /** Bind the Harvest creation when the Worker registers this Flow. */
    public CreateTaskFlow(Mutation<CreateTaskInput, TaskRecord> operation) {
        creation =
                new MutationStep<CreateTaskInput, CreateTaskInput, TaskRecord, CreateTaskResult>(
                        HarvestSteps.newCreateTaskStep(
                                        "CreateTask",
                                        CreateTaskInput.class,
                                        new StepAnnotations(
                                                "records", "Records", "Create a Harvest task."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("created", ReturnCreateTaskRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestCreateTask";
    }

    @Override
    public StepList<CreateTaskInput> getSteps() {
        return StepList.startStep(creation).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the created record."
    public static final class ReturnCreateTaskRecord implements Step<CreateTaskResult> {
        @Override
        public Class<CreateTaskResult> getInputType() {
            return CreateTaskResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateTaskResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one task by Harvest ID. */
public final class GetTaskFlow implements Flow<GetTaskInput> {
    private final QueryStep<GetTaskInput, GetTaskInput, TaskRecord, GetTaskResult> query;
    private final ReturnTaskRecord complete = new ReturnTaskRecord();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public GetTaskFlow(Query<GetTaskInput, TaskRecord> operation) {
        query =
                new QueryStep<GetTaskInput, GetTaskInput, TaskRecord, GetTaskResult>(
                        HarvestSteps.newGetTaskStep(
                                        "GetTask",
                                        GetTaskInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Read one task by Harvest ID."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("found", ReturnTaskRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestGetTask";
    }

    @Override
    public StepList<GetTaskInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the task record."
    public static final class ReturnTaskRecord implements Step<GetTaskResult> {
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

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Trash a schedule entry recording. */
public final class TrashScheduleEntryFlow implements Flow<GetScheduleEntryInput> {
    private final MutationStep<
                    GetScheduleEntryInput,
                    GetScheduleEntryInput,
                    ScheduleEntryActionResult,
                    ScheduleEntryActionResultBranch>
            action;
    private final ReturnScheduleEntryActionResult complete = new ReturnScheduleEntryActionResult();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public TrashScheduleEntryFlow(
            Mutation<GetScheduleEntryInput, ScheduleEntryActionResult> operation) {
        action =
                new MutationStep<
                        GetScheduleEntryInput,
                        GetScheduleEntryInput,
                        ScheduleEntryActionResult,
                        ScheduleEntryActionResultBranch>(
                        ResourceSteps.newTrashScheduleEntryStep(
                                        "TrashScheduleEntry",
                                        GetScheduleEntryInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Trash a schedule entry recording."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("trashed", ReturnScheduleEntryActionResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampTrashScheduleEntry";
    }

    @Override
    public StepList<GetScheduleEntryInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the acknowledged change to the caller."
    public static final class ReturnScheduleEntryActionResult
            implements Step<ScheduleEntryActionResultBranch> {
        @Override
        public Class<ScheduleEntryActionResultBranch> getInputType() {
            return ScheduleEntryActionResultBranch.class;
        }

        @Override
        public StepDecision execute(Context context, ScheduleEntryActionResultBranch result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

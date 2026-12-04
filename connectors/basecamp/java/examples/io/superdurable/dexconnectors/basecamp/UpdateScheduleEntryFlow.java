// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Replace a schedule entry's title, interval, and description. */
public final class UpdateScheduleEntryFlow implements Flow<UpdateScheduleEntryInput> {
    private final MutationStep<
                    UpdateScheduleEntryInput,
                    UpdateScheduleEntryInput,
                    ScheduleEntry,
                    ScheduleEntryBranch>
            action;
    private final ReturnScheduleEntry complete = new ReturnScheduleEntry();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public UpdateScheduleEntryFlow(Mutation<UpdateScheduleEntryInput, ScheduleEntry> operation) {
        action =
                new MutationStep<
                        UpdateScheduleEntryInput,
                        UpdateScheduleEntryInput,
                        ScheduleEntry,
                        ScheduleEntryBranch>(
                        ResourceSteps.newUpdateScheduleEntryStep(
                                        "UpdateScheduleEntry",
                                        UpdateScheduleEntryInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Replace a schedule entry's title, interval, and"
                                                    + " description."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("updated", ReturnScheduleEntry.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampUpdateScheduleEntry";
    }

    @Override
    public StepList<UpdateScheduleEntryInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the acknowledged change to the caller."
    public static final class ReturnScheduleEntry implements Step<ScheduleEntryBranch> {
        @Override
        public Class<ScheduleEntryBranch> getInputType() {
            return ScheduleEntryBranch.class;
        }

        @Override
        public StepDecision execute(Context context, ScheduleEntryBranch result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

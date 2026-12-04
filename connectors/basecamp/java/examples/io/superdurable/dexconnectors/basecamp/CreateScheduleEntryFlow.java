// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a dated schedule entry. */
public final class CreateScheduleEntryFlow implements Flow<CreateScheduleEntryInput> {
    private final MutationStep<
                    CreateScheduleEntryInput,
                    CreateScheduleEntryInput,
                    ScheduleEntry,
                    ScheduleEntryBranch>
            action;
    private final ReturnScheduleEntry complete = new ReturnScheduleEntry();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public CreateScheduleEntryFlow(Mutation<CreateScheduleEntryInput, ScheduleEntry> operation) {
        action =
                new MutationStep<
                        CreateScheduleEntryInput,
                        CreateScheduleEntryInput,
                        ScheduleEntry,
                        ScheduleEntryBranch>(
                        ResourceSteps.newCreateScheduleEntryStep(
                                        "CreateScheduleEntry",
                                        CreateScheduleEntryInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Create a dated schedule entry."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("created", ReturnScheduleEntry.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampCreateScheduleEntry";
    }

    @Override
    public StepList<CreateScheduleEntryInput> getSteps() {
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

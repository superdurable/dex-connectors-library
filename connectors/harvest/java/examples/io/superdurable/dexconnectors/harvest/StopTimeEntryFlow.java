// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Stop the selected Harvest timer. */
public final class StopTimeEntryFlow implements Flow<TimeEntryActionInput> {
    private final MutationStep<
                    TimeEntryActionInput, TimeEntryActionInput, TimeEntry, StopTimeEntryResult>
            stop;
    private final ReturnStoppedTimeEntry complete = new ReturnStoppedTimeEntry();

    /** Bind the Harvest timer stop when the Worker registers this Flow. */
    public StopTimeEntryFlow(Mutation<TimeEntryActionInput, TimeEntry> operation) {
        stop =
                new MutationStep<
                        TimeEntryActionInput, TimeEntryActionInput, TimeEntry, StopTimeEntryResult>(
                        HarvestSteps.newStopTimeEntryStep(
                                        "StopTimeEntry",
                                        TimeEntryActionInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Stop the selected Harvest timer."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("stopped", ReturnStoppedTimeEntry.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestStopTimeEntry";
    }

    @Override
    public StepList<TimeEntryActionInput> getSteps() {
        return StepList.startStep(stop).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the stopped time entry."
    public static final class ReturnStoppedTimeEntry implements Step<StopTimeEntryResult> {
        @Override
        public Class<StopTimeEntryResult> getInputType() {
            return StopTimeEntryResult.class;
        }

        @Override
        public StepDecision execute(Context context, StopTimeEntryResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

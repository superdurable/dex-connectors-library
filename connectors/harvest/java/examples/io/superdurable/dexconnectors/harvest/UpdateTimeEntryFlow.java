// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update the selected Harvest time entry. */
public final class UpdateTimeEntryFlow implements Flow<UpdateTimeEntryInput> {
    private final MutationStep<
                    UpdateTimeEntryInput, UpdateTimeEntryInput, TimeEntry, UpdateTimeEntryResult>
            update;
    private final ReturnUpdateTimeEntryRecord complete = new ReturnUpdateTimeEntryRecord();

    /** Bind the Harvest update when the Worker registers this Flow. */
    public UpdateTimeEntryFlow(Mutation<UpdateTimeEntryInput, TimeEntry> operation) {
        update =
                new MutationStep<
                        UpdateTimeEntryInput,
                        UpdateTimeEntryInput,
                        TimeEntry,
                        UpdateTimeEntryResult>(
                        HarvestSteps.newUpdateTimeEntryStep(
                                        "UpdateTimeEntry",
                                        UpdateTimeEntryInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Update the selected Harvest time entry."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("updated", ReturnUpdateTimeEntryRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestUpdateTimeEntry";
    }

    @Override
    public StepList<UpdateTimeEntryInput> getSteps() {
        return StepList.startStep(update).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the updated record."
    public static final class ReturnUpdateTimeEntryRecord implements Step<UpdateTimeEntryResult> {
        @Override
        public Class<UpdateTimeEntryResult> getInputType() {
            return UpdateTimeEntryResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateTimeEntryResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

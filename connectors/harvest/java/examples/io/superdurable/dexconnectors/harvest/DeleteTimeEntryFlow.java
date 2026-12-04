// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Harvest time entry. */
public final class DeleteTimeEntryFlow implements Flow<DeleteTimeEntryInput> {
    private final MutationStep<
                    DeleteTimeEntryInput,
                    DeleteTimeEntryInput,
                    DeletedTimeEntry,
                    DeleteTimeEntryResult>
            deletion;
    private final ReturnDeletedTimeEntry complete = new ReturnDeletedTimeEntry();

    /** Bind the Harvest deletion when the Worker registers this Flow. */
    public DeleteTimeEntryFlow(Mutation<DeleteTimeEntryInput, DeletedTimeEntry> operation) {
        deletion =
                new MutationStep<
                        DeleteTimeEntryInput,
                        DeleteTimeEntryInput,
                        DeletedTimeEntry,
                        DeleteTimeEntryResult>(
                        HarvestSteps.newDeleteTimeEntryStep(
                                        "DeleteTimeEntry",
                                        DeleteTimeEntryInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Delete the selected Harvest time entry."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedTimeEntry.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestDeleteTimeEntry";
    }

    @Override
    public StepList<DeleteTimeEntryInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the deleted resource ID."
    public static final class ReturnDeletedTimeEntry implements Step<DeleteTimeEntryResult> {
        @Override
        public Class<DeleteTimeEntryResult> getInputType() {
            return DeleteTimeEntryResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteTimeEntryResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Harvest time entry external reference. */
public final class DeleteTimeEntryExternalReferenceFlow implements Flow<DeleteTimeEntryInput> {
    private final MutationStep<
                    DeleteTimeEntryInput,
                    DeleteTimeEntryInput,
                    DeletedTimeEntryExternalReference,
                    DeleteTimeEntryExternalReferenceResult>
            deletion;
    private final ReturnDeletedTimeEntryExternalReference complete =
            new ReturnDeletedTimeEntryExternalReference();

    /** Bind the Harvest deletion when the Worker registers this Flow. */
    public DeleteTimeEntryExternalReferenceFlow(
            Mutation<DeleteTimeEntryInput, DeletedTimeEntryExternalReference> operation) {
        deletion =
                new MutationStep<
                        DeleteTimeEntryInput,
                        DeleteTimeEntryInput,
                        DeletedTimeEntryExternalReference,
                        DeleteTimeEntryExternalReferenceResult>(
                        HarvestSteps.newDeleteTimeEntryExternalReferenceStep(
                                        "DeleteTimeEntryExternalReference",
                                        DeleteTimeEntryInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Delete the selected Harvest time entry external"
                                                        + " reference."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedTimeEntryExternalReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestDeleteTimeEntryExternalReference";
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
    public static final class ReturnDeletedTimeEntryExternalReference
            implements Step<DeleteTimeEntryExternalReferenceResult> {
        @Override
        public Class<DeleteTimeEntryExternalReferenceResult> getInputType() {
            return DeleteTimeEntryExternalReferenceResult.class;
        }

        @Override
        public StepDecision execute(
                Context context, DeleteTimeEntryExternalReferenceResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Harvest contact. */
public final class DeleteContactFlow implements Flow<DeleteContactInput> {
    private final MutationStep<
                    DeleteContactInput, DeleteContactInput, DeletedContact, DeleteContactResult>
            deletion;
    private final ReturnDeletedContact complete = new ReturnDeletedContact();

    /** Bind the Harvest deletion when the Worker registers this Flow. */
    public DeleteContactFlow(Mutation<DeleteContactInput, DeletedContact> operation) {
        deletion =
                new MutationStep<
                        DeleteContactInput,
                        DeleteContactInput,
                        DeletedContact,
                        DeleteContactResult>(
                        HarvestSteps.newDeleteContactStep(
                                        "DeleteContact",
                                        DeleteContactInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Delete the selected Harvest contact."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedContact.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestDeleteContact";
    }

    @Override
    public StepList<DeleteContactInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the deleted resource ID."
    public static final class ReturnDeletedContact implements Step<DeleteContactResult> {
        @Override
        public Class<DeleteContactResult> getInputType() {
            return DeleteContactResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteContactResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

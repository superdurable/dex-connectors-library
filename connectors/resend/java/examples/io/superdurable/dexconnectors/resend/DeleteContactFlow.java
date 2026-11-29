// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionModels.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete contact from Resend. */
public final class DeleteContactFlow implements Flow<DeleteContactInput> {
    private final MutationStep<
                    DeleteContactInput, DeleteContactInput, DeletedContact, DeleteContactResult>
            deletion;
    private final ReturnDeletedContact complete = new ReturnDeletedContact();

    /** Bind the Resend deletion when the Worker registers this Flow. */
    public DeleteContactFlow(Mutation<DeleteContactInput, DeletedContact> operation) {
        deletion =
                new MutationStep<
                        DeleteContactInput,
                        DeleteContactInput,
                        DeletedContact,
                        DeleteContactResult>(
                        ResourceDeletionSteps.newDeleteContactStep(
                                        "DeleteContact",
                                        DeleteContactInput.class,
                                        new StepAnnotations(
                                                "delete-contact",
                                                "Resend",
                                                "Delete contact from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedContact.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendDeleteContact";
    }

    @Override
    public StepList<DeleteContactInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:delete-contact group-label:"Resend"
    // dex:explanation text:"Return the DeletedContact result."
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

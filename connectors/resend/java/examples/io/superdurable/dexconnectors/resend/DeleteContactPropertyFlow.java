// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionModels.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete contact property from Resend. */
public final class DeleteContactPropertyFlow implements Flow<DeleteContactPropertyInput> {
    private final MutationStep<
                    DeleteContactPropertyInput,
                    DeleteContactPropertyInput,
                    DeletedContactProperty,
                    DeleteContactPropertyResult>
            deletion;
    private final ReturnDeletedContactProperty complete = new ReturnDeletedContactProperty();

    /** Bind the Resend deletion when the Worker registers this Flow. */
    public DeleteContactPropertyFlow(
            Mutation<DeleteContactPropertyInput, DeletedContactProperty> operation) {
        deletion =
                new MutationStep<
                        DeleteContactPropertyInput,
                        DeleteContactPropertyInput,
                        DeletedContactProperty,
                        DeleteContactPropertyResult>(
                        ResourceDeletionSteps.newDeleteContactPropertyStep(
                                        "DeleteContactProperty",
                                        DeleteContactPropertyInput.class,
                                        new StepAnnotations(
                                                "delete-contact-property",
                                                "Resend",
                                                "Delete contact property from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedContactProperty.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendDeleteContactProperty";
    }

    @Override
    public StepList<DeleteContactPropertyInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:delete-contact-property group-label:"Resend"
    // dex:explanation text:"Return the DeletedContactProperty result."
    public static final class ReturnDeletedContactProperty
            implements Step<DeleteContactPropertyResult> {
        @Override
        public Class<DeleteContactPropertyResult> getInputType() {
            return DeleteContactPropertyResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteContactPropertyResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

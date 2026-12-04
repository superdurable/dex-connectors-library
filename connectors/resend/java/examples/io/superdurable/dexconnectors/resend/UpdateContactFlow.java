// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update contact in Resend. */
public final class UpdateContactFlow implements Flow<UpdateContactInput> {
    private final MutationStep<
                    UpdateContactInput, UpdateContactInput, ContactReference, UpdateContactResult>
            action;
    private final ReturnContactReference complete = new ReturnContactReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public UpdateContactFlow(Mutation<UpdateContactInput, ContactReference> operation) {
        action =
                new MutationStep<
                        UpdateContactInput,
                        UpdateContactInput,
                        ContactReference,
                        UpdateContactResult>(
                        ResourceUpdateSteps.newUpdateContactStep(
                                        "UpdateContact",
                                        UpdateContactInput.class,
                                        new StepAnnotations(
                                                "update-contact",
                                                "Resend",
                                                "Update contact in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnContactReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendUpdateContact";
    }

    @Override
    public StepList<UpdateContactInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:update-contact group-label:"Resend"
    // dex:explanation text:"Return the ContactReference result."
    public static final class ReturnContactReference implements Step<UpdateContactResult> {
        @Override
        public Class<UpdateContactResult> getInputType() {
            return UpdateContactResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateContactResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

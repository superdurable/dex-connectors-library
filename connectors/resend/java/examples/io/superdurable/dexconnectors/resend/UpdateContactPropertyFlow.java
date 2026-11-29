// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update contact property in Resend. */
public final class UpdateContactPropertyFlow implements Flow<UpdateContactPropertyInput> {
    private final MutationStep<
                    UpdateContactPropertyInput,
                    UpdateContactPropertyInput,
                    ContactPropertyReference,
                    UpdateContactPropertyResult>
            action;
    private final ReturnContactPropertyReference complete = new ReturnContactPropertyReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public UpdateContactPropertyFlow(
            Mutation<UpdateContactPropertyInput, ContactPropertyReference> operation) {
        action =
                new MutationStep<
                        UpdateContactPropertyInput,
                        UpdateContactPropertyInput,
                        ContactPropertyReference,
                        UpdateContactPropertyResult>(
                        ResourceUpdateSteps.newUpdateContactPropertyStep(
                                        "UpdateContactProperty",
                                        UpdateContactPropertyInput.class,
                                        new StepAnnotations(
                                                "update-contact-property",
                                                "Resend",
                                                "Update contact property in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnContactPropertyReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendUpdateContactProperty";
    }

    @Override
    public StepList<UpdateContactPropertyInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:update-contact-property group-label:"Resend"
    // dex:explanation text:"Return the ContactPropertyReference result."
    public static final class ReturnContactPropertyReference
            implements Step<UpdateContactPropertyResult> {
        @Override
        public Class<UpdateContactPropertyResult> getInputType() {
            return UpdateContactPropertyResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateContactPropertyResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

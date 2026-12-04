// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.CreateContactPropertyInput;
import io.superdurable.dexconnectors.resend.ResourceCreationSteps.CreateContactPropertyResult;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.ContactPropertyReference;
import io.superdurable.dexconnectors.sdk.*;

/** Create contact property in Resend. */
public final class CreateContactPropertyFlow implements Flow<CreateContactPropertyInput> {
    private final MutationStep<
                    CreateContactPropertyInput,
                    CreateContactPropertyInput,
                    ContactPropertyReference,
                    CreateContactPropertyResult>
            action;
    private final ReturnContactPropertyReference complete = new ReturnContactPropertyReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public CreateContactPropertyFlow(
            Mutation<CreateContactPropertyInput, ContactPropertyReference> operation) {
        action =
                new MutationStep<
                        CreateContactPropertyInput,
                        CreateContactPropertyInput,
                        ContactPropertyReference,
                        CreateContactPropertyResult>(
                        ResourceCreationSteps.newCreateContactPropertyStep(
                                        "CreateContactProperty",
                                        CreateContactPropertyInput.class,
                                        new StepAnnotations(
                                                "create-contact-property",
                                                "Resend",
                                                "Create contact property in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("created", ReturnContactPropertyReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendCreateContactProperty";
    }

    @Override
    public StepList<CreateContactPropertyInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:create-contact-property group-label:"Resend"
    // dex:explanation text:"Return the ContactPropertyReference result."
    public static final class ReturnContactPropertyReference
            implements Step<CreateContactPropertyResult> {
        @Override
        public Class<CreateContactPropertyResult> getInputType() {
            return CreateContactPropertyResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateContactPropertyResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

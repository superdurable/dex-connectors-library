// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.CreateContactInput;
import io.superdurable.dexconnectors.resend.ResourceCreationSteps.CreateContactResult;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.ContactReference;
import io.superdurable.dexconnectors.sdk.*;

/** Create contact in Resend. */
public final class CreateContactFlow implements Flow<CreateContactInput> {
    private final MutationStep<
                    CreateContactInput, CreateContactInput, ContactReference, CreateContactResult>
            action;
    private final ReturnContactReference complete = new ReturnContactReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public CreateContactFlow(Mutation<CreateContactInput, ContactReference> operation) {
        action =
                new MutationStep<
                        CreateContactInput,
                        CreateContactInput,
                        ContactReference,
                        CreateContactResult>(
                        ResourceCreationSteps.newCreateContactStep(
                                        "CreateContact",
                                        CreateContactInput.class,
                                        new StepAnnotations(
                                                "create-contact",
                                                "Resend",
                                                "Create contact in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("created", ReturnContactReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendCreateContact";
    }

    @Override
    public StepList<CreateContactInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:create-contact group-label:"Resend"
    // dex:explanation text:"Return the ContactReference result."
    public static final class ReturnContactReference implements Step<CreateContactResult> {
        @Override
        public Class<CreateContactResult> getInputType() {
            return CreateContactResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateContactResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

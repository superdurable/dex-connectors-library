// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.DomainReference;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.CreateDomainInput;
import io.superdurable.dexconnectors.resend.ResourceCreationSteps.CreateDomainResult;
import io.superdurable.dexconnectors.sdk.*;

/** Create domain in Resend. */
public final class CreateDomainFlow implements Flow<CreateDomainInput> {
    private final MutationStep<
                    CreateDomainInput, CreateDomainInput, DomainReference, CreateDomainResult>
            action;
    private final ReturnDomainReference complete = new ReturnDomainReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public CreateDomainFlow(Mutation<CreateDomainInput, DomainReference> operation) {
        action =
                new MutationStep<
                        CreateDomainInput, CreateDomainInput, DomainReference, CreateDomainResult>(
                        ResourceCreationSteps.newCreateDomainStep(
                                        "CreateDomain",
                                        CreateDomainInput.class,
                                        new StepAnnotations(
                                                "create-domain",
                                                "Resend",
                                                "Create domain in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("created", ReturnDomainReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendCreateDomain";
    }

    @Override
    public StepList<CreateDomainInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:create-domain group-label:"Resend"
    // dex:explanation text:"Return the DomainReference result."
    public static final class ReturnDomainReference implements Step<CreateDomainResult> {
        @Override
        public Class<CreateDomainResult> getInputType() {
            return CreateDomainResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateDomainResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

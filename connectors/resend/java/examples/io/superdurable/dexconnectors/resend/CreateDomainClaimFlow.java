// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.AccountReadsModels.DomainClaim;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.CreateDomainClaimInput;
import io.superdurable.dexconnectors.resend.ResourceCreationSteps.CreateDomainClaimResult;
import io.superdurable.dexconnectors.sdk.*;

/** Create domain claim in Resend. */
public final class CreateDomainClaimFlow implements Flow<CreateDomainClaimInput> {
    private final MutationStep<
                    CreateDomainClaimInput,
                    CreateDomainClaimInput,
                    DomainClaim,
                    CreateDomainClaimResult>
            action;
    private final ReturnDomainClaim complete = new ReturnDomainClaim();

    /** Bind the Resend action when the Worker registers this Flow. */
    public CreateDomainClaimFlow(Mutation<CreateDomainClaimInput, DomainClaim> operation) {
        action =
                new MutationStep<
                        CreateDomainClaimInput,
                        CreateDomainClaimInput,
                        DomainClaim,
                        CreateDomainClaimResult>(
                        ResourceCreationSteps.newCreateDomainClaimStep(
                                        "CreateDomainClaim",
                                        CreateDomainClaimInput.class,
                                        new StepAnnotations(
                                                "create-domain-claim",
                                                "Resend",
                                                "Create domain claim in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("created", ReturnDomainClaim.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendCreateDomainClaim";
    }

    @Override
    public StepList<CreateDomainClaimInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:create-domain-claim group-label:"Resend"
    // dex:explanation text:"Return the DomainClaim result."
    public static final class ReturnDomainClaim implements Step<CreateDomainClaimResult> {
        @Override
        public Class<CreateDomainClaimResult> getInputType() {
            return CreateDomainClaimResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateDomainClaimResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

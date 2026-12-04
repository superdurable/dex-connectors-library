// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.AccountReadsModels.DomainClaim;
import io.superdurable.dexconnectors.resend.ResourceActionModels.*;
import io.superdurable.dexconnectors.resend.ResourceActionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Verify domain claim from Resend. */
public final class VerifyDomainClaimFlow implements Flow<VerifyDomainClaimInput> {
    private final MutationStep<
                    VerifyDomainClaimInput,
                    VerifyDomainClaimInput,
                    DomainClaim,
                    VerifyDomainClaimResult>
            action;
    private final ReturnDomainClaim complete = new ReturnDomainClaim();

    /** Bind the Resend action when the Worker registers this Flow. */
    public VerifyDomainClaimFlow(Mutation<VerifyDomainClaimInput, DomainClaim> operation) {
        action =
                new MutationStep<
                        VerifyDomainClaimInput,
                        VerifyDomainClaimInput,
                        DomainClaim,
                        VerifyDomainClaimResult>(
                        ResourceActionSteps.newVerifyDomainClaimStep(
                                        "VerifyDomainClaim",
                                        VerifyDomainClaimInput.class,
                                        new StepAnnotations(
                                                "verify-domain-claim",
                                                "Resend",
                                                "Verify domain claim from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("verificationStarted", ReturnDomainClaim.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendVerifyDomainClaim";
    }

    @Override
    public StepList<VerifyDomainClaimInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:verify-domain-claim group-label:"Resend"
    // dex:explanation text:"Return the DomainClaim result."
    public static final class ReturnDomainClaim implements Step<VerifyDomainClaimResult> {
        @Override
        public Class<VerifyDomainClaimResult> getInputType() {
            return VerifyDomainClaimResult.class;
        }

        @Override
        public StepDecision execute(Context context, VerifyDomainClaimResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

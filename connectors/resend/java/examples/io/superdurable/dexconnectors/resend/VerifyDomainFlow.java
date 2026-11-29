// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.*;
import io.superdurable.dexconnectors.resend.ResourceActionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Verify domain from Resend. */
public final class VerifyDomainFlow implements Flow<VerifyDomainInput> {
    private final MutationStep<
                    VerifyDomainInput, VerifyDomainInput, DomainReference, VerifyDomainResult>
            action;
    private final ReturnDomainReference complete = new ReturnDomainReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public VerifyDomainFlow(Mutation<VerifyDomainInput, DomainReference> operation) {
        action =
                new MutationStep<
                        VerifyDomainInput, VerifyDomainInput, DomainReference, VerifyDomainResult>(
                        ResourceActionSteps.newVerifyDomainStep(
                                        "VerifyDomain",
                                        VerifyDomainInput.class,
                                        new StepAnnotations(
                                                "verify-domain",
                                                "Resend",
                                                "Verify domain from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("verificationStarted", ReturnDomainReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendVerifyDomain";
    }

    @Override
    public StepList<VerifyDomainInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:verify-domain group-label:"Resend"
    // dex:explanation text:"Return the DomainReference result."
    public static final class ReturnDomainReference implements Step<VerifyDomainResult> {
        @Override
        public Class<VerifyDomainResult> getInputType() {
            return VerifyDomainResult.class;
        }

        @Override
        public StepDecision execute(Context context, VerifyDomainResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

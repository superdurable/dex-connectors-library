// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.*;
import io.superdurable.dexconnectors.resend.ResourceActionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Cancel scheduled email from Resend. */
public final class CancelScheduledEmailFlow implements Flow<CancelScheduledEmailInput> {
    private final MutationStep<
                    CancelScheduledEmailInput,
                    CancelScheduledEmailInput,
                    EmailReference,
                    CancelScheduledEmailResult>
            action;
    private final ReturnEmailReference complete = new ReturnEmailReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public CancelScheduledEmailFlow(Mutation<CancelScheduledEmailInput, EmailReference> operation) {
        action =
                new MutationStep<
                        CancelScheduledEmailInput,
                        CancelScheduledEmailInput,
                        EmailReference,
                        CancelScheduledEmailResult>(
                        ResourceActionSteps.newCancelScheduledEmailStep(
                                        "CancelScheduledEmail",
                                        CancelScheduledEmailInput.class,
                                        new StepAnnotations(
                                                "cancel-scheduled-email",
                                                "Resend",
                                                "Cancel scheduled email from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("cancelled", ReturnEmailReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendCancelScheduledEmail";
    }

    @Override
    public StepList<CancelScheduledEmailInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:cancel-scheduled-email group-label:"Resend"
    // dex:explanation text:"Return the EmailReference result."
    public static final class ReturnEmailReference implements Step<CancelScheduledEmailResult> {
        @Override
        public Class<CancelScheduledEmailResult> getInputType() {
            return CancelScheduledEmailResult.class;
        }

        @Override
        public StepDecision execute(Context context, CancelScheduledEmailResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

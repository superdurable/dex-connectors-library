// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.EmailReference;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update scheduled email in Resend. */
public final class UpdateScheduledEmailFlow implements Flow<UpdateScheduledEmailInput> {
    private final MutationStep<
                    UpdateScheduledEmailInput,
                    UpdateScheduledEmailInput,
                    EmailReference,
                    UpdateScheduledEmailResult>
            action;
    private final ReturnEmailReference complete = new ReturnEmailReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public UpdateScheduledEmailFlow(Mutation<UpdateScheduledEmailInput, EmailReference> operation) {
        action =
                new MutationStep<
                        UpdateScheduledEmailInput,
                        UpdateScheduledEmailInput,
                        EmailReference,
                        UpdateScheduledEmailResult>(
                        ResourceUpdateSteps.newUpdateScheduledEmailStep(
                                        "UpdateScheduledEmail",
                                        UpdateScheduledEmailInput.class,
                                        new StepAnnotations(
                                                "update-scheduled-email",
                                                "Resend",
                                                "Update scheduled email in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnEmailReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendUpdateScheduledEmail";
    }

    @Override
    public StepList<UpdateScheduledEmailInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:update-scheduled-email group-label:"Resend"
    // dex:explanation text:"Return the EmailReference result."
    public static final class ReturnEmailReference implements Step<UpdateScheduledEmailResult> {
        @Override
        public Class<UpdateScheduledEmailResult> getInputType() {
            return UpdateScheduledEmailResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateScheduledEmailResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.EmailDeliveryModels.*;
import io.superdurable.dexconnectors.resend.EmailDeliverySteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Send one email through Resend. */
public final class SendEmailFlow implements Flow<SendEmailInput> {
    private final MutationStep<SendEmailInput, SendEmailInput, SentEmail, SendEmailResult> action;
    private final ReturnSentEmail complete = new ReturnSentEmail();

    /** Bind the Resend action when the Worker registers this Flow. */
    public SendEmailFlow(Mutation<SendEmailInput, SentEmail> operation) {
        action =
                new MutationStep<SendEmailInput, SendEmailInput, SentEmail, SendEmailResult>(
                        EmailDeliverySteps.newSendEmailStep(
                                        "SendEmail",
                                        SendEmailInput.class,
                                        new StepAnnotations(
                                                "send-email",
                                                "Resend",
                                                "Send one email through Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("sent", ReturnSentEmail.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendSendEmail";
    }

    @Override
    public StepList<SendEmailInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:send-email group-label:"Resend"
    // dex:explanation text:"Return the SentEmail result."
    public static final class ReturnSentEmail implements Step<SendEmailResult> {
        @Override
        public Class<SendEmailResult> getInputType() {
            return SendEmailResult.class;
        }

        @Override
        public StepDecision execute(Context context, SendEmailResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

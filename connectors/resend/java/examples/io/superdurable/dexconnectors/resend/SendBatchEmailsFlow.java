// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.EmailDeliveryModels.*;
import io.superdurable.dexconnectors.resend.EmailDeliverySteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Send an ordered batch of emails through Resend. */
public final class SendBatchEmailsFlow implements Flow<SendBatchEmailsInput> {
    private final MutationStep<
                    SendBatchEmailsInput,
                    SendBatchEmailsInput,
                    SentEmailPage,
                    SendBatchEmailsResult>
            action;
    private final ReturnSentEmailPage complete = new ReturnSentEmailPage();

    /** Bind the Resend action when the Worker registers this Flow. */
    public SendBatchEmailsFlow(Mutation<SendBatchEmailsInput, SentEmailPage> operation) {
        action =
                new MutationStep<
                        SendBatchEmailsInput,
                        SendBatchEmailsInput,
                        SentEmailPage,
                        SendBatchEmailsResult>(
                        EmailDeliverySteps.newSendBatchEmailsStep(
                                        "SendBatchEmails",
                                        SendBatchEmailsInput.class,
                                        new StepAnnotations(
                                                "send-batch-emails",
                                                "Resend",
                                                "Send an ordered batch of emails through Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("sent", ReturnSentEmailPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendSendBatchEmails";
    }

    @Override
    public StepList<SendBatchEmailsInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:send-batch-emails group-label:"Resend"
    // dex:explanation text:"Return the SentEmailPage result."
    public static final class ReturnSentEmailPage implements Step<SendBatchEmailsResult> {
        @Override
        public Class<SendBatchEmailsResult> getInputType() {
            return SendBatchEmailsResult.class;
        }

        @Override
        public StepDecision execute(Context context, SendBatchEmailsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

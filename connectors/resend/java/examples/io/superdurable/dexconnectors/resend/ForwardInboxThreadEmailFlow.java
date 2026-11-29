// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.InboxMessageWriteModels.*;
import io.superdurable.dexconnectors.resend.InboxMessageWriteSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Forward inbox thread email in Resend. */
public final class ForwardInboxThreadEmailFlow implements Flow<ForwardInboxThreadEmailInput> {
    private final MutationStep<
                    ForwardInboxThreadEmailInput,
                    ForwardInboxThreadEmailInput,
                    SentInboxThreadEmail,
                    ForwardInboxThreadEmailResult>
            action;
    private final ReturnSentInboxThreadEmail complete = new ReturnSentInboxThreadEmail();

    /** Bind the Resend action when the Worker registers this Flow. */
    public ForwardInboxThreadEmailFlow(
            Mutation<ForwardInboxThreadEmailInput, SentInboxThreadEmail> operation) {
        action =
                new MutationStep<
                        ForwardInboxThreadEmailInput,
                        ForwardInboxThreadEmailInput,
                        SentInboxThreadEmail,
                        ForwardInboxThreadEmailResult>(
                        InboxMessageWriteSteps.newForwardInboxThreadEmailStep(
                                        "ForwardInboxThreadEmail",
                                        ForwardInboxThreadEmailInput.class,
                                        new StepAnnotations(
                                                "forward-inbox-thread-email",
                                                "Resend",
                                                "Forward inbox thread email in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("sent", ReturnSentInboxThreadEmail.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendForwardInboxThreadEmail";
    }

    @Override
    public StepList<ForwardInboxThreadEmailInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:forward-inbox-thread-email group-label:"Resend"
    // dex:explanation text:"Return the SentInboxThreadEmail result."
    public static final class ReturnSentInboxThreadEmail
            implements Step<ForwardInboxThreadEmailResult> {
        @Override
        public Class<ForwardInboxThreadEmailResult> getInputType() {
            return ForwardInboxThreadEmailResult.class;
        }

        @Override
        public StepDecision execute(Context context, ForwardInboxThreadEmailResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

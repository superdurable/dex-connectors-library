// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.InboxMessageWriteModels.*;
import io.superdurable.dexconnectors.resend.InboxMessageWriteSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Reply inbox thread email in Resend. */
public final class ReplyInboxThreadEmailFlow implements Flow<ReplyInboxThreadEmailInput> {
    private final MutationStep<
                    ReplyInboxThreadEmailInput,
                    ReplyInboxThreadEmailInput,
                    SentInboxThreadEmail,
                    ReplyInboxThreadEmailResult>
            action;
    private final ReturnSentInboxThreadEmail complete = new ReturnSentInboxThreadEmail();

    /** Bind the Resend action when the Worker registers this Flow. */
    public ReplyInboxThreadEmailFlow(
            Mutation<ReplyInboxThreadEmailInput, SentInboxThreadEmail> operation) {
        action =
                new MutationStep<
                        ReplyInboxThreadEmailInput,
                        ReplyInboxThreadEmailInput,
                        SentInboxThreadEmail,
                        ReplyInboxThreadEmailResult>(
                        InboxMessageWriteSteps.newReplyInboxThreadEmailStep(
                                        "ReplyInboxThreadEmail",
                                        ReplyInboxThreadEmailInput.class,
                                        new StepAnnotations(
                                                "reply-inbox-thread-email",
                                                "Resend",
                                                "Reply inbox thread email in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("sent", ReturnSentInboxThreadEmail.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendReplyInboxThreadEmail";
    }

    @Override
    public StepList<ReplyInboxThreadEmailInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:reply-inbox-thread-email group-label:"Resend"
    // dex:explanation text:"Return the SentInboxThreadEmail result."
    public static final class ReturnSentInboxThreadEmail
            implements Step<ReplyInboxThreadEmailResult> {
        @Override
        public Class<ReplyInboxThreadEmailResult> getInputType() {
            return ReplyInboxThreadEmailResult.class;
        }

        @Override
        public StepDecision execute(Context context, ReplyInboxThreadEmailResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

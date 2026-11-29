// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.InboxMessageWriteModels.*;
import io.superdurable.dexconnectors.resend.InboxMessageWriteSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Send inbox draft in Resend. */
public final class SendInboxDraftFlow implements Flow<SendInboxDraftInput> {
    private final MutationStep<
                    SendInboxDraftInput, SendInboxDraftInput, SentInboxDraft, SendInboxDraftResult>
            action;
    private final ReturnSentInboxDraft complete = new ReturnSentInboxDraft();

    /** Bind the Resend action when the Worker registers this Flow. */
    public SendInboxDraftFlow(Mutation<SendInboxDraftInput, SentInboxDraft> operation) {
        action =
                new MutationStep<
                        SendInboxDraftInput,
                        SendInboxDraftInput,
                        SentInboxDraft,
                        SendInboxDraftResult>(
                        InboxMessageWriteSteps.newSendInboxDraftStep(
                                        "SendInboxDraft",
                                        SendInboxDraftInput.class,
                                        new StepAnnotations(
                                                "send-inbox-draft",
                                                "Resend",
                                                "Send inbox draft in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("sent", ReturnSentInboxDraft.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendSendInboxDraft";
    }

    @Override
    public StepList<SendInboxDraftInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:send-inbox-draft group-label:"Resend"
    // dex:explanation text:"Return the SentInboxDraft result."
    public static final class ReturnSentInboxDraft implements Step<SendInboxDraftResult> {
        @Override
        public Class<SendInboxDraftResult> getInputType() {
            return SendInboxDraftResult.class;
        }

        @Override
        public StepDecision execute(Context context, SendInboxDraftResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

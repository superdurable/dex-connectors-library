// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Send the selected Close Email draft. */
public final class SendEmailDraftFlow implements Flow<SendEmailDraftInput> {
    private final MutationStep<
                    SendEmailDraftInput, SendEmailDraftInput, EmailActivity, SendEmailDraftResult>
            write;
    private final ReturnEmailActivity complete = new ReturnEmailActivity();

    /** Bind the Close write when the Worker registers this Flow. */
    public SendEmailDraftFlow(Mutation<SendEmailDraftInput, EmailActivity> operation) {
        write =
                new MutationStep<
                        SendEmailDraftInput,
                        SendEmailDraftInput,
                        EmailActivity,
                        SendEmailDraftResult>(
                        CloseSteps.newSendEmailDraftStep(
                                        "SendEmailDraft",
                                        SendEmailDraftInput.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Send the selected Close Email draft."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("sent", ReturnEmailActivity.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseSendEmailDraft";
    }

    @Override
    public StepList<SendEmailDraftInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnEmailActivity implements Step<SendEmailDraftResult> {
        @Override
        public Class<SendEmailDraftResult> getInputType() {
            return SendEmailDraftResult.class;
        }

        @Override
        public StepDecision execute(Context context, SendEmailDraftResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

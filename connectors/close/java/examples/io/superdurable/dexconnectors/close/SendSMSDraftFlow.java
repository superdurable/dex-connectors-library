// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Send the selected Close SMS draft. */
public final class SendSMSDraftFlow implements Flow<SendSMSDraftInput> {
    private final MutationStep<
                    SendSMSDraftInput, SendSMSDraftInput, SMSActivity, SendSMSDraftResult>
            write;
    private final ReturnSMSActivity complete = new ReturnSMSActivity();

    /** Bind the Close write when the Worker registers this Flow. */
    public SendSMSDraftFlow(Mutation<SendSMSDraftInput, SMSActivity> operation) {
        write =
                new MutationStep<
                        SendSMSDraftInput, SendSMSDraftInput, SMSActivity, SendSMSDraftResult>(
                        CloseSteps.newSendSMSDraftStep(
                                        "SendSMSDraft",
                                        SendSMSDraftInput.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Send the selected Close SMS draft."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("sent", ReturnSMSActivity.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseSendSMSDraft";
    }

    @Override
    public StepList<SendSMSDraftInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnSMSActivity implements Step<SendSMSDraftResult> {
        @Override
        public Class<SendSMSDraftResult> getInputType() {
            return SendSMSDraftResult.class;
        }

        @Override
        public StepDecision execute(Context context, SendSMSDraftResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

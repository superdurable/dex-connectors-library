// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wecom;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.wecom.WeComSteps.*;

/** Send text or markdown to the selected application recipients. */
public final class SendApplicationMessageFlow implements Flow<SendApplicationMessageInput> {
    private final MutationStep<
                    SendApplicationMessageInput,
                    SendApplicationMessageInput,
                    SentApplicationMessage,
                    SendApplicationMessageResult>
            write;
    private final ReturnSentApplicationMessage complete = new ReturnSentApplicationMessage();

    /** Bind the WeCom operation when the Worker registers this Flow. */
    public SendApplicationMessageFlow(
            Mutation<SendApplicationMessageInput, SentApplicationMessage> operation) {
        write =
                new MutationStep<
                        SendApplicationMessageInput,
                        SendApplicationMessageInput,
                        SentApplicationMessage,
                        SendApplicationMessageResult>(
                        WeComSteps.newSendApplicationMessageStep(
                                        "SendApplicationMessage",
                                        SendApplicationMessageInput.class,
                                        new StepAnnotations(
                                                "wecom",
                                                "WeCom",
                                                "Send the application message to its selected"
                                                    + " recipients."),
                                        operation,
                                        new ConnectionRef("wecom", "wecom-app"),
                                        input -> input)
                                .branch("sent", ReturnSentApplicationMessage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaWeComSendApplicationMessage";
    }

    @Override
    public StepList<SendApplicationMessageInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:wecom group-label:"WeCom"
    // dex:explanation text:"Return the selected WeCom result."
    public static final class ReturnSentApplicationMessage
            implements Step<SendApplicationMessageResult> {
        @Override
        public Class<SendApplicationMessageResult> getInputType() {
            return SendApplicationMessageResult.class;
        }

        @Override
        public StepDecision execute(Context context, SendApplicationMessageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

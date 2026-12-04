// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wecom;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.wecom.WeComSteps.*;

/** Post text or markdown to the configured WeCom group robot. */
public final class SendGroupRobotMessageFlow implements Flow<SendGroupRobotMessageInput> {
    private final MutationStep<
                    SendGroupRobotMessageInput,
                    SendGroupRobotMessageInput,
                    SentGroupRobotMessage,
                    SendGroupRobotMessageResult>
            write;
    private final ReturnSentGroupRobotMessage complete = new ReturnSentGroupRobotMessage();

    /** Bind the WeCom operation when the Worker registers this Flow. */
    public SendGroupRobotMessageFlow(
            Mutation<SendGroupRobotMessageInput, SentGroupRobotMessage> operation) {
        write =
                new MutationStep<
                        SendGroupRobotMessageInput,
                        SendGroupRobotMessageInput,
                        SentGroupRobotMessage,
                        SendGroupRobotMessageResult>(
                        WeComSteps.newSendGroupRobotMessageStep(
                                        "SendGroupRobotMessage",
                                        SendGroupRobotMessageInput.class,
                                        new StepAnnotations(
                                                "wecom",
                                                "WeCom",
                                                "Post text or markdown to the configured group"
                                                    + " robot."),
                                        operation,
                                        new ConnectionRef("wecom", "wecom-robot"),
                                        input -> input)
                                .branch("sent", ReturnSentGroupRobotMessage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaWeComSendGroupRobotMessage";
    }

    @Override
    public StepList<SendGroupRobotMessageInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:wecom group-label:"WeCom"
    // dex:explanation text:"Return the selected WeCom result."
    public static final class ReturnSentGroupRobotMessage
            implements Step<SendGroupRobotMessageResult> {
        @Override
        public Class<SendGroupRobotMessageResult> getInputType() {
            return SendGroupRobotMessageResult.class;
        }

        @Override
        public StepDecision execute(Context context, SendGroupRobotMessageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

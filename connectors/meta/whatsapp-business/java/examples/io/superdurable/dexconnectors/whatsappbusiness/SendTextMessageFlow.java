// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.whatsappbusiness.WhatsAppSteps.*;

/** Send a WhatsApp text message through a registered sender. */
public final class SendTextMessageFlow implements Flow<SendTextMessageInput> {
    private final MutationStep<
                    SendTextMessageInput, SendTextMessageInput, SentMessage, SendTextMessageResult>
            write;
    private final ReturnSentMessage complete = new ReturnSentMessage();

    /** Bind the WhatsApp operation when the Worker registers this Flow. */
    public SendTextMessageFlow(Mutation<SendTextMessageInput, SentMessage> operation) {
        write =
                new MutationStep<
                        SendTextMessageInput,
                        SendTextMessageInput,
                        SentMessage,
                        SendTextMessageResult>(
                        WhatsAppSteps.newSendTextMessageStep(
                                        "SendTextMessage",
                                        SendTextMessageInput.class,
                                        new StepAnnotations(
                                                "whatsapp-business",
                                                "WhatsApp",
                                                "Send a text message from the registered WhatsApp"
                                                    + " sender."),
                                        operation,
                                        new ConnectionRef("whatsapp-business", "whatsapp-business"),
                                        input -> input)
                                .branch("sent", ReturnSentMessage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaWhatsAppSendTextMessage";
    }

    @Override
    public StepList<SendTextMessageInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:whatsapp-business group-label:"WhatsApp"
    // dex:explanation text:"Return the selected WhatsApp result."
    public static final class ReturnSentMessage implements Step<SendTextMessageResult> {
        @Override
        public Class<SendTextMessageResult> getInputType() {
            return SendTextMessageResult.class;
        }

        @Override
        public StepDecision execute(Context context, SendTextMessageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

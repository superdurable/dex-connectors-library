// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.whatsappbusiness.WhatsAppSteps.*;

/** Send a WhatsApp template message through a registered sender. */
public final class SendTemplateMessageFlow implements Flow<SendTemplateMessageInput> {
    private final MutationStep<
                    SendTemplateMessageInput,
                    SendTemplateMessageInput,
                    SentMessage,
                    SendTemplateMessageResult>
            write;
    private final ReturnSentMessage complete = new ReturnSentMessage();

    /** Bind the WhatsApp operation when the Worker registers this Flow. */
    public SendTemplateMessageFlow(Mutation<SendTemplateMessageInput, SentMessage> operation) {
        write =
                new MutationStep<
                        SendTemplateMessageInput,
                        SendTemplateMessageInput,
                        SentMessage,
                        SendTemplateMessageResult>(
                        WhatsAppSteps.newSendTemplateMessageStep(
                                        "SendTemplateMessage",
                                        SendTemplateMessageInput.class,
                                        new StepAnnotations(
                                                "whatsapp-business",
                                                "WhatsApp",
                                                "Send a template message from the registered"
                                                    + " WhatsApp sender."),
                                        operation,
                                        new ConnectionRef("whatsapp-business", "whatsapp-business"),
                                        input -> input)
                                .branch("sent", ReturnSentMessage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaWhatsAppSendTemplateMessage";
    }

    @Override
    public StepList<SendTemplateMessageInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:whatsapp-business group-label:"WhatsApp"
    // dex:explanation text:"Return the selected WhatsApp result."
    public static final class ReturnSentMessage implements Step<SendTemplateMessageResult> {
        @Override
        public Class<SendTemplateMessageResult> getInputType() {
            return SendTemplateMessageResult.class;
        }

        @Override
        public StepDecision execute(Context context, SendTemplateMessageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

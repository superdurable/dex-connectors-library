// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import io.superdurable.dex.Context;
import io.superdurable.dex.Flow;
import io.superdurable.dex.PersistenceSchema;
import io.superdurable.dex.Step;
import io.superdurable.dex.StepDecision;
import io.superdurable.dex.StepList;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationResult;

/** Send a new plain-text Outlook Mail message. */
public final class SendMessageFlow implements Flow<SendMessageFlow.Request> {
    private final Mutation<SendMessageInput, SentMessage> operation;

    /** Bind the Outlook Mail send when registering the Flow. */
    public SendMessageFlow(Mutation<SendMessageInput, SentMessage> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaOutlookMailSendMessage";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new SendMessageStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Primary recipient addresses. */
        public java.util.List<String> to;

        /** Addresses that receive a copy. */
        public java.util.List<String> cc;

        /** Addresses that receive a blind copy. */
        public java.util.List<String> bcc;

        /** Addresses that receive replies. */
        public java.util.List<String> replyTo;

        /** One subject line. */
        public String subject;

        /** Plain-text message body. */
        public String text;
    }

    // dex:group group-id:outlook-mail group-label:"Outlook Mail"
    // dex:explanation text:"Send a new plain-text Outlook Mail message."
    public static final class SendMessageStep implements Step<Request> {
        private final Mutation<SendMessageInput, SentMessage> operation;

        SendMessageStep(Mutation<SendMessageInput, SentMessage> operation) {
            this.operation = operation;
        }

        @Override
        public Class<Request> getInputType() {
            return Request.class;
        }

        @Override
        public StepOptions getStepOptions() {
            return OutlookMailExampleOperations.stepOptions(operation.definition().getStepDefaults());
        }

        @Override
        public StepDecision execute(Context context, Request input) {
            MutationResult<SentMessage> result = OutlookMailExampleOperations.write(
                    context, operation, new SendMessageInput(input.to, input.cc, input.bcc, input.replyTo, input.subject, input.text));
            if (!"sent".equals(result.getBranch())) {
                return StepDecision.forceFail("Outlook Mail sendMessage selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

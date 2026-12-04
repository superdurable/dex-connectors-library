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

/** Send a threaded reply to one Outlook Mail message. */
public final class ReplyToMessageFlow implements Flow<ReplyToMessageFlow.Request> {
    private final Mutation<ReplyToMessageInput, SentMessage> operation;

    /** Bind the Outlook Mail send when registering the Flow. */
    public ReplyToMessageFlow(Mutation<ReplyToMessageInput, SentMessage> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaOutlookMailReplyToMessage";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReplyToMessageStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Immutable Graph ID of the original message. */
        public String messageId;

        /** Plain-text reply. */
        public String text;

        /** Whether to include the original To and Cc recipients. */
        public boolean isReplyAll;
    }

    // dex:group group-id:outlook-mail group-label:"Outlook Mail"
    // dex:explanation text:"Send a threaded reply to one Outlook Mail message."
    public static final class ReplyToMessageStep implements Step<Request> {
        private final Mutation<ReplyToMessageInput, SentMessage> operation;

        ReplyToMessageStep(Mutation<ReplyToMessageInput, SentMessage> operation) {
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
                    context, operation, new ReplyToMessageInput(input.messageId, input.text, input.isReplyAll));
            if (!"sent".equals(result.getBranch())) {
                return StepDecision.forceFail("Outlook Mail replyToMessage selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

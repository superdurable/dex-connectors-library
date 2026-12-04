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

/** Move a message to another existing folder. */
public final class MoveMessageFlow implements Flow<MoveMessageFlow.Request> {
    private final Mutation<MoveMessageInput, MovedMessage> operation;

    /** Bind the Outlook Mail move when registering the Flow. */
    public MoveMessageFlow(Mutation<MoveMessageInput, MovedMessage> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaOutlookMailMoveMessage";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new MoveMessageStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** The immutable message ID from an earlier search or read. */
        public String messageId;

        /** The destination folder ID or a well-known name such as archive. */
        public String destinationFolder;
    }

    // dex:group group-id:outlook-mail group-label:"Outlook Mail"
    // dex:explanation text:"Move a message to another existing folder."
    public static final class MoveMessageStep implements Step<Request> {
        private final Mutation<MoveMessageInput, MovedMessage> operation;

        MoveMessageStep(Mutation<MoveMessageInput, MovedMessage> operation) {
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
            MutationResult<MovedMessage> result = OutlookMailExampleOperations.write(
                    context, operation, new MoveMessageInput(input.messageId, input.destinationFolder));
            if (!"moved".equals(result.getBranch())) {
                return StepDecision.forceFail("Outlook Mail moveMessage selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

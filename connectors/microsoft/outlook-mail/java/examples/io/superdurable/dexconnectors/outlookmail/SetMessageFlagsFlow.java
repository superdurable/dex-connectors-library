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

/** Set the read state, follow-up flag, or categories on a message. */
public final class SetMessageFlagsFlow implements Flow<SetMessageFlagsFlow.Request> {
    private final Mutation<SetMessageFlagsInput, MessageFlags> operation;

    /** Bind the Outlook Mail state update when registering the Flow. */
    public SetMessageFlagsFlow(Mutation<SetMessageFlagsInput, MessageFlags> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaOutlookMailSetMessageFlags";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new SetMessageFlagsStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** The immutable message ID from an earlier search or read. */
        public String messageId;

        /** True marks read, false marks unread, and blank preserves the current state. */
        public Boolean isRead;

        /** One of notFlagged, flagged, or complete. Blank preserves the current flag. */
        public String flagStatus;

        /** Replacement categories. An empty list clears them and blank preserves them. */
        public java.util.List<String> categories;
    }

    // dex:group group-id:outlook-mail group-label:"Outlook Mail"
    // dex:explanation text:"Set the read state, follow-up flag, or categories on a message."
    public static final class SetMessageFlagsStep implements Step<Request> {
        private final Mutation<SetMessageFlagsInput, MessageFlags> operation;

        SetMessageFlagsStep(Mutation<SetMessageFlagsInput, MessageFlags> operation) {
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
            MutationResult<MessageFlags> result = OutlookMailExampleOperations.write(
                    context, operation, new SetMessageFlagsInput(input.messageId, input.isRead, input.flagStatus, input.categories));
            if (!"updated".equals(result.getBranch())) {
                return StepDecision.forceFail("Outlook Mail setMessageFlags selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

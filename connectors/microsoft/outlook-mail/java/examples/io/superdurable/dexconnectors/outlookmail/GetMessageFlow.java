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
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;

/** Read one Outlook Mail message and its attachment metadata. */
public final class GetMessageFlow implements Flow<GetMessageFlow.Request> {
    private final Query<GetMessageInput, Message> operation;

    /** Bind the Outlook Mail query when registering the Flow. */
    public GetMessageFlow(Query<GetMessageInput, Message> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaOutlookMailGetMessage";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new GetMessageStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** The immutable Microsoft Graph message ID from a previous read or search. */
        public String messageId;
    }

    // dex:group group-id:outlook-mail group-label:"Outlook Mail"
    // dex:explanation text:"Read one Outlook Mail message and its attachment metadata."
    public static final class GetMessageStep implements Step<Request> {
        private final Query<GetMessageInput, Message> operation;

        GetMessageStep(Query<GetMessageInput, Message> operation) {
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
            QueryResult<Message> result = OutlookMailExampleOperations.read(
                    context, operation, new GetMessageInput(input.messageId));
            if (!"found".equals(result.getBranch())) {
                return StepDecision.forceFail("Outlook Mail getMessage selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

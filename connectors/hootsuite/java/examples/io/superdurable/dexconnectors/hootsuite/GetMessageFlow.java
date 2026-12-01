// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.hootsuite.GetMessageFlow.Request;
import io.superdurable.dexconnectors.hootsuite.HootsuiteSteps.GetMessageResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read the state of one Hootsuite message. */
public final class GetMessageFlow implements Flow<Request> {
    /** Input for this Hootsuite query. */
    public static final class Request {
        /** Decimal Hootsuite message ID. */
        public String id;
    }

    private final QueryStep<Request, GetMessageInput, OutboundMessage, GetMessageResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public GetMessageFlow(Query<GetMessageInput, OutboundMessage> operation) {
        read =
                new QueryStep<Request, GetMessageInput, OutboundMessage, GetMessageResult>(
                        HootsuiteSteps.newGetMessageStep(
                                        "GetMessage",
                                        Request.class,
                                        new StepAnnotations(
                                                "hootsuite",
                                                "Hootsuite",
                                                "Read the state of one Hootsuite message."),
                                        operation,
                                        new ConnectionRef("hootsuite", "hootsuite"),
                                        input -> new GetMessageInput(input.id))
                                .branch("found", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHootsuiteGetMessage";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:hootsuite group-label:"Hootsuite"
    // dex:explanation text:"Return the Hootsuite getMessage result."
    public static final class ReturnResult implements Step<GetMessageResult> {
        @Override
        public Class<GetMessageResult> getInputType() {
            return GetMessageResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetMessageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

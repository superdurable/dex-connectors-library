// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected message. */
public final class GetMessageFlow implements Flow<GetMessageInput> {
    private final QueryStep<GetMessageInput, GetMessageInput, Message, MessageResult> query;
    private final ReturnMessage complete = new ReturnMessage();

    /** Bind the Basecamp query when the Worker registers this Flow. */
    public GetMessageFlow(Query<GetMessageInput, Message> operation) {
        query =
                new QueryStep<GetMessageInput, GetMessageInput, Message, MessageResult>(
                        ResourceSteps.newGetMessageStep(
                                        "GetMessage",
                                        GetMessageInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Read the selected message."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("found", ReturnMessage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampGetMessage";
    }

    @Override
    public StepList<GetMessageInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnMessage implements Step<MessageResult> {
        @Override
        public Class<MessageResult> getInputType() {
            return MessageResult.class;
        }

        @Override
        public StepDecision execute(Context context, MessageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

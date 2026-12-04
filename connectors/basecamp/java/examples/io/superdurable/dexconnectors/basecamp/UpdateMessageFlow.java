// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Replace a message's subject and content. */
public final class UpdateMessageFlow implements Flow<UpdateMessageInput> {
    private final MutationStep<UpdateMessageInput, UpdateMessageInput, Message, MessageBranch>
            action;
    private final ReturnMessage complete = new ReturnMessage();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public UpdateMessageFlow(Mutation<UpdateMessageInput, Message> operation) {
        action =
                new MutationStep<UpdateMessageInput, UpdateMessageInput, Message, MessageBranch>(
                        ResourceSteps.newUpdateMessageStep(
                                        "UpdateMessage",
                                        UpdateMessageInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Replace a message's subject and content."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("updated", ReturnMessage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampUpdateMessage";
    }

    @Override
    public StepList<UpdateMessageInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the acknowledged change to the caller."
    public static final class ReturnMessage implements Step<MessageBranch> {
        @Override
        public Class<MessageBranch> getInputType() {
            return MessageBranch.class;
        }

        @Override
        public StepDecision execute(Context context, MessageBranch result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

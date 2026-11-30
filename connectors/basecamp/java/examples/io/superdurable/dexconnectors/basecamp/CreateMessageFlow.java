// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a message as a draft or published post. */
public final class CreateMessageFlow implements Flow<CreateMessageInput> {
    private final MutationStep<CreateMessageInput, CreateMessageInput, Message, MessageBranch>
            action;
    private final ReturnMessage complete = new ReturnMessage();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public CreateMessageFlow(Mutation<CreateMessageInput, Message> operation) {
        action =
                new MutationStep<CreateMessageInput, CreateMessageInput, Message, MessageBranch>(
                        ResourceSteps.newCreateMessageStep(
                                        "CreateMessage",
                                        CreateMessageInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Create a message as a draft or published post."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("created", ReturnMessage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampCreateMessage";
    }

    @Override
    public StepList<CreateMessageInput> getSteps() {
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

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Publish a draft message once. */
public final class PublishMessageFlow implements Flow<GetMessageInput> {
    private final MutationStep<GetMessageInput, GetMessageInput, Message, MessageBranch> action;
    private final ReturnMessage complete = new ReturnMessage();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public PublishMessageFlow(Mutation<GetMessageInput, Message> operation) {
        action =
                new MutationStep<GetMessageInput, GetMessageInput, Message, MessageBranch>(
                        ResourceSteps.newPublishMessageStep(
                                        "PublishMessage",
                                        GetMessageInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Publish a draft message once."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("published", ReturnMessage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampPublishMessage";
    }

    @Override
    public StepList<GetMessageInput> getSteps() {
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

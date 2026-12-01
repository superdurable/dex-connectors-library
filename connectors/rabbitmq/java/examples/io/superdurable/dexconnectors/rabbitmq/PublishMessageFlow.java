// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rabbitmq;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.rabbitmq.RabbitMQSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Publish a UTF-8 message through the selected exchange. */
public final class PublishMessageFlow implements Flow<PublishMessageInput> {
    private final MutationStep<
                    PublishMessageInput,
                    PublishMessageInput,
                    PublishedMessage,
                    PublishMessageResult>
            write;
    private final ReturnPublishedMessage complete = new ReturnPublishedMessage();

    /** Bind the RabbitMQ operation when the Worker registers this Flow. */
    public PublishMessageFlow(Mutation<PublishMessageInput, PublishedMessage> operation) {
        write =
                new MutationStep<
                        PublishMessageInput,
                        PublishMessageInput,
                        PublishedMessage,
                        PublishMessageResult>(
                        RabbitMQSteps.newPublishMessageStep(
                                        "PublishMessage",
                                        PublishMessageInput.class,
                                        new StepAnnotations(
                                                "rabbitmq",
                                                "RabbitMQ",
                                                "Publish a UTF-8 message through the selected"
                                                    + " exchange."),
                                        operation,
                                        new ConnectionRef("rabbitmq", "rabbitmq"),
                                        input -> input)
                                .branch("published", ReturnPublishedMessage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaRabbitMQPublishMessage";
    }

    @Override
    public StepList<PublishMessageInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:rabbitmq group-label:"RabbitMQ"
    // dex:explanation text:"Return the selected RabbitMQ result."
    public static final class ReturnPublishedMessage implements Step<PublishMessageResult> {
        @Override
        public Class<PublishMessageResult> getInputType() {
            return PublishMessageResult.class;
        }

        @Override
        public StepDecision execute(Context context, PublishMessageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

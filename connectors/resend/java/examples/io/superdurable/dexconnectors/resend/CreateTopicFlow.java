// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.CreateTopicInput;
import io.superdurable.dexconnectors.resend.ResourceCreationSteps.CreateTopicResult;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.TopicReference;
import io.superdurable.dexconnectors.sdk.*;

/** Create topic in Resend. */
public final class CreateTopicFlow implements Flow<CreateTopicInput> {
    private final MutationStep<
                    CreateTopicInput, CreateTopicInput, TopicReference, CreateTopicResult>
            action;
    private final ReturnTopicReference complete = new ReturnTopicReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public CreateTopicFlow(Mutation<CreateTopicInput, TopicReference> operation) {
        action =
                new MutationStep<
                        CreateTopicInput, CreateTopicInput, TopicReference, CreateTopicResult>(
                        ResourceCreationSteps.newCreateTopicStep(
                                        "CreateTopic",
                                        CreateTopicInput.class,
                                        new StepAnnotations(
                                                "create-topic",
                                                "Resend",
                                                "Create topic in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("created", ReturnTopicReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendCreateTopic";
    }

    @Override
    public StepList<CreateTopicInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:create-topic group-label:"Resend"
    // dex:explanation text:"Return the TopicReference result."
    public static final class ReturnTopicReference implements Step<CreateTopicResult> {
        @Override
        public Class<CreateTopicResult> getInputType() {
            return CreateTopicResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateTopicResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

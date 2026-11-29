// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update topic in Resend. */
public final class UpdateTopicFlow implements Flow<UpdateTopicInput> {
    private final MutationStep<
                    UpdateTopicInput, UpdateTopicInput, TopicReference, UpdateTopicResult>
            action;
    private final ReturnTopicReference complete = new ReturnTopicReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public UpdateTopicFlow(Mutation<UpdateTopicInput, TopicReference> operation) {
        action =
                new MutationStep<
                        UpdateTopicInput, UpdateTopicInput, TopicReference, UpdateTopicResult>(
                        ResourceUpdateSteps.newUpdateTopicStep(
                                        "UpdateTopic",
                                        UpdateTopicInput.class,
                                        new StepAnnotations(
                                                "update-topic",
                                                "Resend",
                                                "Update topic in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnTopicReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendUpdateTopic";
    }

    @Override
    public StepList<UpdateTopicInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:update-topic group-label:"Resend"
    // dex:explanation text:"Return the TopicReference result."
    public static final class ReturnTopicReference implements Step<UpdateTopicResult> {
        @Override
        public Class<UpdateTopicResult> getInputType() {
            return UpdateTopicResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateTopicResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

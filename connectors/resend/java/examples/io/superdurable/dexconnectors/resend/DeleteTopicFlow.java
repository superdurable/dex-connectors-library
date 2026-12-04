// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionModels.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete topic from Resend. */
public final class DeleteTopicFlow implements Flow<DeleteTopicInput> {
    private final MutationStep<DeleteTopicInput, DeleteTopicInput, DeletedTopic, DeleteTopicResult>
            deletion;
    private final ReturnDeletedTopic complete = new ReturnDeletedTopic();

    /** Bind the Resend deletion when the Worker registers this Flow. */
    public DeleteTopicFlow(Mutation<DeleteTopicInput, DeletedTopic> operation) {
        deletion =
                new MutationStep<
                        DeleteTopicInput, DeleteTopicInput, DeletedTopic, DeleteTopicResult>(
                        ResourceDeletionSteps.newDeleteTopicStep(
                                        "DeleteTopic",
                                        DeleteTopicInput.class,
                                        new StepAnnotations(
                                                "delete-topic",
                                                "Resend",
                                                "Delete topic from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedTopic.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendDeleteTopic";
    }

    @Override
    public StepList<DeleteTopicInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:delete-topic group-label:"Resend"
    // dex:explanation text:"Return the DeletedTopic result."
    public static final class ReturnDeletedTopic implements Step<DeleteTopicResult> {
        @Override
        public Class<DeleteTopicResult> getInputType() {
            return DeleteTopicResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteTopicResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

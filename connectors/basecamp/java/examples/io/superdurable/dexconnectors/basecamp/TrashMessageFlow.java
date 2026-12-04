// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Trash a message recording. */
public final class TrashMessageFlow implements Flow<GetMessageInput> {
    private final MutationStep<
                    GetMessageInput,
                    GetMessageInput,
                    MessageActionResult,
                    MessageActionResultBranch>
            action;
    private final ReturnMessageActionResult complete = new ReturnMessageActionResult();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public TrashMessageFlow(Mutation<GetMessageInput, MessageActionResult> operation) {
        action =
                new MutationStep<
                        GetMessageInput,
                        GetMessageInput,
                        MessageActionResult,
                        MessageActionResultBranch>(
                        ResourceSteps.newTrashMessageStep(
                                        "TrashMessage",
                                        GetMessageInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Trash a message recording."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("trashed", ReturnMessageActionResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampTrashMessage";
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
    public static final class ReturnMessageActionResult implements Step<MessageActionResultBranch> {
        @Override
        public Class<MessageActionResultBranch> getInputType() {
            return MessageActionResultBranch.class;
        }

        @Override
        public StepDecision execute(Context context, MessageActionResultBranch result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

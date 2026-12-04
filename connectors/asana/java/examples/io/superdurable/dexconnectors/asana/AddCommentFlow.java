// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.asana.AsanaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Add a plain-text comment and return its confirmed story. */
public final class AddCommentFlow implements Flow<AddCommentInput> {
    private final MutationStep<AddCommentInput, AddCommentInput, AddCommentOutput, AddCommentResult>
            write;
    private final ReturnAddedComment complete = new ReturnAddedComment();

    /** Bind the Asana addComment mutation when the Worker registers this Flow. */
    public AddCommentFlow(Mutation<AddCommentInput, AddCommentOutput> operation) {
        write =
                new MutationStep<
                        AddCommentInput, AddCommentInput, AddCommentOutput, AddCommentResult>(
                        AsanaSteps.newAddCommentStep(
                                        "AddComment",
                                        AddCommentInput.class,
                                        new StepAnnotations(
                                                "asana",
                                                "Asana",
                                                "Add a plain-text comment and return its confirmed"
                                                    + " story."),
                                        operation,
                                        new ConnectionRef("asana", "asana"),
                                        input -> input)
                                .branch("added", ReturnAddedComment.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaAsanaAddComment";
    }

    @Override
    public StepList<AddCommentInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:asana group-label:"Asana"
    // dex:explanation text:"Return the addComment result."
    public static final class ReturnAddedComment implements Step<AddCommentResult> {
        @Override
        public Class<AddCommentResult> getInputType() {
            return AddCommentResult.class;
        }

        @Override
        public StepDecision execute(Context context, AddCommentResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

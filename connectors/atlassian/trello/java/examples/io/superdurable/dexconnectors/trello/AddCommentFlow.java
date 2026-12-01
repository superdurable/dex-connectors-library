// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.trello.TrelloSteps.AddCommentResult;

/** Add a comment to the selected Trello card. */
public final class AddCommentFlow implements Flow<AddCommentInput> {
    private final MutationStep<AddCommentInput, AddCommentInput, AddCommentOutput, AddCommentResult>
            write;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Mutation when registering the Worker. */
    public AddCommentFlow(Mutation<AddCommentInput, AddCommentOutput> operation) {
        write =
                new MutationStep<
                        AddCommentInput, AddCommentInput, AddCommentOutput, AddCommentResult>(
                        TrelloSteps.newAddCommentStep(
                                        "AddComment",
                                        AddCommentInput.class,
                                        new StepAnnotations(
                                                "trello",
                                                "Trello",
                                                "Add a comment to the selected Trello card."),
                                        operation,
                                        new ConnectionRef("trello", "trello"),
                                        input -> input)
                                .branch("added", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaTrelloAddComment";
    }

    @Override
    public StepList<AddCommentInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:trello group-label:"Trello"
    // dex:explanation text:"Return the Trello addComment result."
    public static final class ReturnResult implements Step<AddCommentResult> {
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

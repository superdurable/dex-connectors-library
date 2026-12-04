// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.confluence.ConfluenceSteps.AddCommentResult;
import io.superdurable.dexconnectors.sdk.*;

/** Add a footer comment to a Confluence page. */
public final class AddCommentFlow implements Flow<AddCommentInput> {
    private final MutationStep<AddCommentInput, AddCommentInput, AddCommentOutput, AddCommentResult> query;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the operation to the example's Confluence connection. */
    public AddCommentFlow(Mutation<AddCommentInput, AddCommentOutput> operation) {
        query = new MutationStep<AddCommentInput, AddCommentInput, AddCommentOutput, AddCommentResult>(
                ConfluenceSteps.newAddCommentStep("AddComment", AddCommentInput.class,
                        new StepAnnotations("confluence-pages", "Confluence pages", "Add a footer comment to a Confluence page."),
                        operation, new ConnectionRef("atlassian", "confluence"), input -> input)
                        .branch("added", ReturnResult.class).build()) {};
    }

    @Override public String getFlowType() {
        return "JavaConfluenceAddComment";
    }

    @Override public StepList<AddCommentInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:confluence-pages group-label:"Confluence pages"
    // dex:explanation text:"Return the Confluence comment reference."
    public static final class ReturnResult implements Step<AddCommentResult> {
        @Override public Class<AddCommentResult> getInputType() {
            return AddCommentResult.class;
        }

        @Override public StepDecision execute(Context context, AddCommentResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

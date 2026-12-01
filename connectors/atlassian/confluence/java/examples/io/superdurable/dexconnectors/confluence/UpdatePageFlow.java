// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.confluence.ConfluenceSteps.UpdatePageResult;
import io.superdurable.dexconnectors.sdk.*;

/** Replace a page title and body at the next Confluence version. */
public final class UpdatePageFlow implements Flow<UpdatePageInput> {
    private final MutationStep<UpdatePageInput, UpdatePageInput, UpdatePageOutput, UpdatePageResult> query;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the operation to the example's Confluence connection. */
    public UpdatePageFlow(Mutation<UpdatePageInput, UpdatePageOutput> operation) {
        query = new MutationStep<UpdatePageInput, UpdatePageInput, UpdatePageOutput, UpdatePageResult>(
                ConfluenceSteps.newUpdatePageStep("UpdatePage", UpdatePageInput.class,
                        new StepAnnotations("confluence-pages", "Confluence pages", "Replace a page title and body at the next Confluence version."),
                        operation, new ConnectionRef("atlassian", "confluence"), input -> input)
                        .branch("updated", ReturnResult.class).build()) {};
    }

    @Override public String getFlowType() {
        return "JavaConfluenceUpdatePage";
    }

    @Override public StepList<UpdatePageInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:confluence-pages group-label:"Confluence pages"
    // dex:explanation text:"Return the Confluence page data."
    public static final class ReturnResult implements Step<UpdatePageResult> {
        @Override public Class<UpdatePageResult> getInputType() {
            return UpdatePageResult.class;
        }

        @Override public StepDecision execute(Context context, UpdatePageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

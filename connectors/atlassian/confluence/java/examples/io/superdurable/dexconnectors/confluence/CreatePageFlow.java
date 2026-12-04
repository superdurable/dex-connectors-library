// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.confluence.ConfluenceSteps.CreatePageResult;
import io.superdurable.dexconnectors.sdk.*;

/** Publish a page with a new title in the destination Confluence space. */
public final class CreatePageFlow implements Flow<CreatePageInput> {
    private final MutationStep<CreatePageInput, CreatePageInput, CreatePageOutput, CreatePageResult> query;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the operation to the example's Confluence connection. */
    public CreatePageFlow(Mutation<CreatePageInput, CreatePageOutput> operation) {
        query = new MutationStep<CreatePageInput, CreatePageInput, CreatePageOutput, CreatePageResult>(
                ConfluenceSteps.newCreatePageStep("CreatePage", CreatePageInput.class,
                        new StepAnnotations("confluence-pages", "Confluence pages", "Publish a page with a new title in the destination Confluence space."),
                        operation, new ConnectionRef("atlassian", "confluence"), input -> input)
                        .branch("created", ReturnResult.class).build()) {};
    }

    @Override public String getFlowType() {
        return "JavaConfluenceCreatePage";
    }

    @Override public StepList<CreatePageInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:confluence-pages group-label:"Confluence pages"
    // dex:explanation text:"Return the Confluence page data."
    public static final class ReturnResult implements Step<CreatePageResult> {
        @Override public Class<CreatePageResult> getInputType() {
            return CreatePageResult.class;
        }

        @Override public StepDecision execute(Context context, CreatePageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

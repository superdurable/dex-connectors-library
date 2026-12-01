// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.confluence.ConfluenceSteps.GetPageResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read page metadata and convert its body. */
public final class GetPageFlow implements Flow<GetPageInput> {
    private final QueryStep<GetPageInput, GetPageInput, Page, GetPageResult> query;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the operation to the example's Confluence connection. */
    public GetPageFlow(Query<GetPageInput, Page> operation) {
        query = new QueryStep<GetPageInput, GetPageInput, Page, GetPageResult>(
                ConfluenceSteps.newGetPageStep("GetPage", GetPageInput.class,
                        new StepAnnotations("confluence-pages", "Confluence pages", "Read page metadata and convert its body."),
                        operation, new ConnectionRef("atlassian", "confluence"), input -> input)
                        .branch("found", ReturnResult.class).build()) {};
    }

    @Override public String getFlowType() {
        return "JavaConfluenceGetPage";
    }

    @Override public StepList<GetPageInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:confluence-pages group-label:"Confluence pages"
    // dex:explanation text:"Return the Confluence page data."
    public static final class ReturnResult implements Step<GetPageResult> {
        @Override public Class<GetPageResult> getInputType() {
            return GetPageResult.class;
        }

        @Override public StepDecision execute(Context context, GetPageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

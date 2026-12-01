// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.confluence.ConfluenceSteps.SearchPagesResult;
import io.superdurable.dexconnectors.sdk.*;

/** Search matching pages and return their metadata and continuation cursor. */
public final class SearchPagesFlow implements Flow<SearchPagesInput> {
    private final QueryStep<SearchPagesInput, SearchPagesInput, SearchPagesOutput, SearchPagesResult> query;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the operation to the example's Confluence connection. */
    public SearchPagesFlow(Query<SearchPagesInput, SearchPagesOutput> operation) {
        query = new QueryStep<SearchPagesInput, SearchPagesInput, SearchPagesOutput, SearchPagesResult>(
                ConfluenceSteps.newSearchPagesStep("SearchPages", SearchPagesInput.class,
                        new StepAnnotations("confluence-pages", "Confluence pages", "Search matching pages and return their metadata and continuation cursor."),
                        operation, new ConnectionRef("atlassian", "confluence"), input -> input)
                        .branch("searched", ReturnResult.class).build()) {};
    }

    @Override public String getFlowType() {
        return "JavaConfluenceSearchPages";
    }

    @Override public StepList<SearchPagesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:confluence-pages group-label:"Confluence pages"
    // dex:explanation text:"Return the Confluence page data."
    public static final class ReturnResult implements Step<SearchPagesResult> {
        @Override public Class<SearchPagesResult> getInputType() {
            return SearchPagesResult.class;
        }

        @Override public StepDecision execute(Context context, SearchPagesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

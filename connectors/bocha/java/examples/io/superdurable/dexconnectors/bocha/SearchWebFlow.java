// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.bocha;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.bocha.WebResultSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Search ranked public web pages. */
public final class SearchWebFlow implements Flow<SearchWebInput> {
    private final QueryStep<SearchWebInput, SearchWebInput, SearchWebOutput, SearchWebResult> query;
    private final ReturnSearchWebOutput complete = new ReturnSearchWebOutput();

    /** Bind the Bocha query when the Worker registers this Flow. */
    public SearchWebFlow(Query<SearchWebInput, SearchWebOutput> operation) {
        query =
                new QueryStep<SearchWebInput, SearchWebInput, SearchWebOutput, SearchWebResult>(
                        WebResultSteps.newSearchWebStep(
                                        "SearchWeb",
                                        SearchWebInput.class,
                                        new StepAnnotations(
                                                "bocha",
                                                "Bocha",
                                                "Search ranked public web pages."),
                                        operation,
                                        new ConnectionRef("bocha", "bocha"),
                                        input -> input)
                                .branch("found", ReturnSearchWebOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBochaSearchWeb";
    }

    @Override
    public StepList<SearchWebInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:bocha group-label:"Bocha"
    // dex:explanation text:"Return the searchWeb result."
    public static final class ReturnSearchWebOutput implements Step<SearchWebResult> {
        @Override
        public Class<SearchWebResult> getInputType() {
            return SearchWebResult.class;
        }

        @Override
        public StepDecision execute(Context context, SearchWebResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

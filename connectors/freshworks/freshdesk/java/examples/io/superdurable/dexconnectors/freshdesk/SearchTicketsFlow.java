// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.freshdesk.FreshdeskSteps.SearchTicketsResult;
import io.superdurable.dexconnectors.sdk.*;

/** Search Freshdesk tickets by filters and optional requester. */
public final class SearchTicketsFlow implements Flow<SearchTicketsInput> {
    private final QueryStep<
                    SearchTicketsInput,
                    SearchTicketsInput,
                    SearchTicketsOutput,
                    SearchTicketsResult>
            read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public SearchTicketsFlow(Query<SearchTicketsInput, SearchTicketsOutput> operation) {
        read =
                new QueryStep<
                        SearchTicketsInput,
                        SearchTicketsInput,
                        SearchTicketsOutput,
                        SearchTicketsResult>(
                        FreshdeskSteps.newSearchTicketsStep(
                                        "SearchTickets",
                                        SearchTicketsInput.class,
                                        new StepAnnotations(
                                                "freshdesk",
                                                "Freshdesk",
                                                "Search Freshdesk tickets by filters and optional"
                                                        + " requester."),
                                        operation,
                                        new ConnectionRef("freshdesk", "freshdesk"),
                                        input -> input)
                                .branch("searched", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaFreshdeskSearchTickets";
    }

    @Override
    public StepList<SearchTicketsInput> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:freshdesk group-label:"Freshdesk"
    // dex:explanation text:"Return the Freshdesk searchTickets result."
    public static final class ReturnResult implements Step<SearchTicketsResult> {
        @Override
        public Class<SearchTicketsResult> getInputType() {
            return SearchTicketsResult.class;
        }

        @Override
        public StepDecision execute(Context context, SearchTicketsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

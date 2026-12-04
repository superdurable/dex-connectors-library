// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.trello.TrelloSteps.ListCardsResult;

/** List one page of Trello cards with optional due filters. */
public final class ListCardsFlow implements Flow<ListCardsInput> {
    private final QueryStep<ListCardsInput, ListCardsInput, ListCardsOutput, ListCardsResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public ListCardsFlow(Query<ListCardsInput, ListCardsOutput> operation) {
        read =
                new QueryStep<ListCardsInput, ListCardsInput, ListCardsOutput, ListCardsResult>(
                        TrelloSteps.newListCardsStep(
                                        "ListCards",
                                        ListCardsInput.class,
                                        new StepAnnotations(
                                                "trello",
                                                "Trello",
                                                "List one page of Trello cards with optional due"
                                                    + " filters."),
                                        operation,
                                        new ConnectionRef("trello", "trello"),
                                        input -> input)
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaTrelloListCards";
    }

    @Override
    public StepList<ListCardsInput> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:trello group-label:"Trello"
    // dex:explanation text:"Return the Trello listCards result."
    public static final class ReturnResult implements Step<ListCardsResult> {
        @Override
        public Class<ListCardsResult> getInputType() {
            return ListCardsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListCardsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

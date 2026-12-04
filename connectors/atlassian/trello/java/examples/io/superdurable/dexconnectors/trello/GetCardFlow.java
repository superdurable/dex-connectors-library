// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.trello.TrelloSteps.GetCardResult;

/** Read one Trello card including its public member profiles and list. */
public final class GetCardFlow implements Flow<GetCardInput> {
    private final QueryStep<GetCardInput, GetCardInput, Card, GetCardResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public GetCardFlow(Query<GetCardInput, Card> operation) {
        read =
                new QueryStep<GetCardInput, GetCardInput, Card, GetCardResult>(
                        TrelloSteps.newGetCardStep(
                                        "GetCard",
                                        GetCardInput.class,
                                        new StepAnnotations(
                                                "trello",
                                                "Trello",
                                                "Read a Trello card with its public members and"
                                                    + " list."),
                                        operation,
                                        new ConnectionRef("trello", "trello"),
                                        input -> input)
                                .branch("found", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaTrelloGetCard";
    }

    @Override
    public StepList<GetCardInput> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:trello group-label:"Trello"
    // dex:explanation text:"Return the Trello getCard result."
    public static final class ReturnResult implements Step<GetCardResult> {
        @Override
        public Class<GetCardResult> getInputType() {
            return GetCardResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetCardResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

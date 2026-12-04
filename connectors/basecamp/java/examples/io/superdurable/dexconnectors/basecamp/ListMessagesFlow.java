// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List messages on the selected message board. */
public final class ListMessagesFlow implements Flow<ListMessagesInput> {
    private final QueryStep<ListMessagesInput, ListMessagesInput, MessagesPage, MessagesPageResult>
            query;
    private final ReturnMessagesPage complete = new ReturnMessagesPage();

    /** Bind the Basecamp query when the Worker registers this Flow. */
    public ListMessagesFlow(Query<ListMessagesInput, MessagesPage> operation) {
        query =
                new QueryStep<
                        ListMessagesInput, ListMessagesInput, MessagesPage, MessagesPageResult>(
                        ResourceSteps.newListMessagesStep(
                                        "ListMessages",
                                        ListMessagesInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "List messages on the selected message board."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("listed", ReturnMessagesPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampListMessages";
    }

    @Override
    public StepList<ListMessagesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the page of resources to the caller."
    public static final class ReturnMessagesPage implements Step<MessagesPageResult> {
        @Override
        public Class<MessagesPageResult> getInputType() {
            return MessagesPageResult.class;
        }

        @Override
        public StepDecision execute(Context context, MessagesPageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

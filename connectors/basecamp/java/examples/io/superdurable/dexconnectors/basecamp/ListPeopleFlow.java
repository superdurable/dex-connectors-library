// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List the people visible in the selected account. */
public final class ListPeopleFlow implements Flow<ListPeopleInput> {
    private final QueryStep<ListPeopleInput, ListPeopleInput, PeoplePage, PeoplePageResult> query;
    private final ReturnPeoplePage complete = new ReturnPeoplePage();

    /** Bind the Basecamp query when the Worker registers this Flow. */
    public ListPeopleFlow(Query<ListPeopleInput, PeoplePage> operation) {
        query =
                new QueryStep<ListPeopleInput, ListPeopleInput, PeoplePage, PeoplePageResult>(
                        ResourceSteps.newListPeopleStep(
                                        "ListPeople",
                                        ListPeopleInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "List the people visible in the selected account."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("listed", ReturnPeoplePage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampListPeople";
    }

    @Override
    public StepList<ListPeopleInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the page of resources to the caller."
    public static final class ReturnPeoplePage implements Step<PeoplePageResult> {
        @Override
        public Class<PeoplePageResult> getInputType() {
            return PeoplePageResult.class;
        }

        @Override
        public StepDecision execute(Context context, PeoplePageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

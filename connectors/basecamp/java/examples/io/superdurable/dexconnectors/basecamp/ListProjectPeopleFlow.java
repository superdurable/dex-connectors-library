// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List the people assigned to the project. */
public final class ListProjectPeopleFlow implements Flow<ListProjectPeopleInput> {
    private final QueryStep<
                    ListProjectPeopleInput, ListProjectPeopleInput, PeoplePage, PeoplePageResult>
            query;
    private final ReturnPeoplePage complete = new ReturnPeoplePage();

    /** Bind the Basecamp query when the Worker registers this Flow. */
    public ListProjectPeopleFlow(Query<ListProjectPeopleInput, PeoplePage> operation) {
        query =
                new QueryStep<
                        ListProjectPeopleInput,
                        ListProjectPeopleInput,
                        PeoplePage,
                        PeoplePageResult>(
                        ResourceSteps.newListProjectPeopleStep(
                                        "ListProjectPeople",
                                        ListProjectPeopleInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "List the people assigned to the project."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("listed", ReturnPeoplePage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampListProjectPeople";
    }

    @Override
    public StepList<ListProjectPeopleInput> getSteps() {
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

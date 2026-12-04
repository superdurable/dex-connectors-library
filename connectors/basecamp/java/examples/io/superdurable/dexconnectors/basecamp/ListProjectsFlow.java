// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List the active projects in the selected account. */
public final class ListProjectsFlow implements Flow<ListProjectsInput> {
    private final QueryStep<ListProjectsInput, ListProjectsInput, ProjectsPage, ProjectsPageResult>
            query;
    private final ReturnProjectsPage complete = new ReturnProjectsPage();

    /** Bind the Basecamp query when the Worker registers this Flow. */
    public ListProjectsFlow(Query<ListProjectsInput, ProjectsPage> operation) {
        query =
                new QueryStep<
                        ListProjectsInput, ListProjectsInput, ProjectsPage, ProjectsPageResult>(
                        ResourceSteps.newListProjectsStep(
                                        "ListProjects",
                                        ListProjectsInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "List the active projects in the selected"
                                                    + " account."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("listed", ReturnProjectsPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampListProjects";
    }

    @Override
    public StepList<ListProjectsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the page of resources to the caller."
    public static final class ReturnProjectsPage implements Step<ProjectsPageResult> {
        @Override
        public Class<ProjectsPageResult> getInputType() {
            return ProjectsPageResult.class;
        }

        @Override
        public StepDecision execute(Context context, ProjectsPageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

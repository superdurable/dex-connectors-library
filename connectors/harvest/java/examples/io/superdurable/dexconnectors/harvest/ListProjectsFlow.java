// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one page of projects. */
public final class ListProjectsFlow implements Flow<ListProjectsInput> {
    private final QueryStep<ListProjectsInput, ListProjectsInput, ProjectPage, ListProjectsResult>
            query;
    private final ReturnProjectPage complete = new ReturnProjectPage();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public ListProjectsFlow(Query<ListProjectsInput, ProjectPage> operation) {
        query =
                new QueryStep<
                        ListProjectsInput, ListProjectsInput, ProjectPage, ListProjectsResult>(
                        HarvestSteps.newListProjectsStep(
                                        "ListProjects",
                                        ListProjectsInput.class,
                                        new StepAnnotations(
                                                "records", "Records", "Read one page of projects."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("listed", ReturnProjectPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestListProjects";
    }

    @Override
    public StepList<ListProjectsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the page of projects."
    public static final class ReturnProjectPage implements Step<ListProjectsResult> {
        @Override
        public Class<ListProjectsResult> getInputType() {
            return ListProjectsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListProjectsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.azuredevops;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.azuredevops.AzureDevOpsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List a page of Azure DevOps projects. */
public final class ListProjectsFlow implements Flow<ListProjectsInput> {
    private final QueryStep<ListProjectsInput, ListProjectsInput, Projects, ListProjectsResult>
            query;
    private final ReturnProjects complete = new ReturnProjects();

    /** Bind the Azure DevOps query when the Worker registers this Flow. */
    public ListProjectsFlow(Query<ListProjectsInput, Projects> operation) {
        query =
                new QueryStep<ListProjectsInput, ListProjectsInput, Projects, ListProjectsResult>(
                        AzureDevOpsSteps.newListProjectsStep(
                                        "ListProjects",
                                        ListProjectsInput.class,
                                        new StepAnnotations(
                                                "work-items",
                                                "Work items",
                                                "List a page of Azure DevOps projects."),
                                        operation,
                                        new ConnectionRef("azure-devops", "azure-devops"),
                                        input -> input)
                                .branch("listed", ReturnProjects.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaAzureDevOpsListProjects";
    }

    @Override
    public StepList<ListProjectsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:work-items group-label:"Work items"
    // dex:explanation text:"Return the listProjects result."
    public static final class ReturnProjects implements Step<ListProjectsResult> {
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

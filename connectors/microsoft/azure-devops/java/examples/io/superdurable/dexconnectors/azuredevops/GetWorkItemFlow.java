// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.azuredevops;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.azuredevops.AzureDevOpsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one Azure DevOps work item. */
public final class GetWorkItemFlow implements Flow<GetWorkItemInput> {
    private final QueryStep<GetWorkItemInput, GetWorkItemInput, WorkItemMetadata, GetWorkItemResult>
            query;
    private final ReturnWorkItem complete = new ReturnWorkItem();

    /** Bind the Azure DevOps query when the Worker registers this Flow. */
    public GetWorkItemFlow(Query<GetWorkItemInput, WorkItemMetadata> operation) {
        query =
                new QueryStep<
                        GetWorkItemInput, GetWorkItemInput, WorkItemMetadata, GetWorkItemResult>(
                        AzureDevOpsSteps.newGetWorkItemStep(
                                        "GetWorkItem",
                                        GetWorkItemInput.class,
                                        new StepAnnotations(
                                                "work-items",
                                                "Work items",
                                                "Read one Azure DevOps work item."),
                                        operation,
                                        new ConnectionRef("azure-devops", "azure-devops"),
                                        input -> input)
                                .branch("found", ReturnWorkItem.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaAzureDevOpsGetWorkItem";
    }

    @Override
    public StepList<GetWorkItemInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:work-items group-label:"Work items"
    // dex:explanation text:"Return the getWorkItem result."
    public static final class ReturnWorkItem implements Step<GetWorkItemResult> {
        @Override
        public Class<GetWorkItemResult> getInputType() {
            return GetWorkItemResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetWorkItemResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

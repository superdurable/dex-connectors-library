// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.azuredevops;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.azuredevops.AzureDevOpsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Query work item IDs using WIQL. */
public final class QueryWorkItemsFlow implements Flow<QueryWorkItemsInput> {
    private final QueryStep<
                    QueryWorkItemsInput, QueryWorkItemsInput, WorkItemIDs, QueryWorkItemsResult>
            query;
    private final ReturnWorkItemIDs complete = new ReturnWorkItemIDs();

    /** Bind the Azure DevOps query when the Worker registers this Flow. */
    public QueryWorkItemsFlow(Query<QueryWorkItemsInput, WorkItemIDs> operation) {
        query =
                new QueryStep<
                        QueryWorkItemsInput,
                        QueryWorkItemsInput,
                        WorkItemIDs,
                        QueryWorkItemsResult>(
                        AzureDevOpsSteps.newQueryWorkItemsStep(
                                        "QueryWorkItems",
                                        QueryWorkItemsInput.class,
                                        new StepAnnotations(
                                                "work-items",
                                                "Work items",
                                                "Query work item IDs using WIQL."),
                                        operation,
                                        new ConnectionRef("azure-devops", "azure-devops"),
                                        input -> input)
                                .branch("listed", ReturnWorkItemIDs.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaAzureDevOpsQueryWorkItems";
    }

    @Override
    public StepList<QueryWorkItemsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:work-items group-label:"Work items"
    // dex:explanation text:"Return the queryWorkItems result."
    public static final class ReturnWorkItemIDs implements Step<QueryWorkItemsResult> {
        @Override
        public Class<QueryWorkItemsResult> getInputType() {
            return QueryWorkItemsResult.class;
        }

        @Override
        public StepDecision execute(Context context, QueryWorkItemsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

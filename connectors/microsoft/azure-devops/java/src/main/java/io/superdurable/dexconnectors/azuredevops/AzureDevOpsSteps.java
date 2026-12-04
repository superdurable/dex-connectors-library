// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.azuredevops;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for AzureDevOps. */
public final class AzureDevOpsSteps {
    private AzureDevOpsSteps() {}

    /** Concrete Dex Step input for a GetWorkItem result. */
    public static final class GetWorkItemResult extends QueryResult<WorkItemMetadata> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetWorkItemResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") WorkItemMetadata value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetWorkItem query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetWorkItemInput, WorkItemMetadata, GetWorkItemResult>
                    newGetWorkItemStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetWorkItemInput, WorkItemMetadata> operation,
                            ConnectionRef connection,
                            Function<I, GetWorkItemInput> mapInput) {
        if (!"azure-devops".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Azure DevOps connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetWorkItemResult::new);
    }

    /** Concrete Dex Step input for a ListProjects result. */
    public static final class ListProjectsResult extends QueryResult<Projects> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListProjectsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Projects value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListProjects query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListProjectsInput, Projects, ListProjectsResult>
                    newListProjectsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListProjectsInput, Projects> operation,
                            ConnectionRef connection,
                            Function<I, ListProjectsInput> mapInput) {
        if (!"azure-devops".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Azure DevOps connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListProjectsResult::new);
    }

    /** Concrete Dex Step input for a QueryWorkItems result. */
    public static final class QueryWorkItemsResult extends QueryResult<WorkItemIDs> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public QueryWorkItemsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") WorkItemIDs value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the QueryWorkItems query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, QueryWorkItemsInput, WorkItemIDs, QueryWorkItemsResult>
                    newQueryWorkItemsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<QueryWorkItemsInput, WorkItemIDs> operation,
                            ConnectionRef connection,
                            Function<I, QueryWorkItemsInput> mapInput) {
        if (!"azure-devops".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Azure DevOps connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                QueryWorkItemsResult::new);
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.apifox;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.apifox.GetProjectAPISummaryFlow.ProjectSummaryRequest;
import io.superdurable.dexconnectors.apifox.ProjectSummarySteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Summarize a project’s exported OpenAPI definition. */
public final class GetProjectAPISummaryFlow implements Flow<ProjectSummaryRequest> {
    /** Form input for this Apifox Flow. */
    public static final class ProjectSummaryRequest {
        /** Positive decimal project identifier from Apifox project settings. */
        public String projectID;

        /** Create a request for Dex Web. */
        public ProjectSummaryRequest() {}

        /** Select the project to summarize. */
        public ProjectSummaryRequest(String projectID) {
            this.projectID = projectID;
        }
    }

    private final QueryStep<
                    ProjectSummaryRequest,
                    GetProjectAPISummaryInput,
                    GetProjectAPISummaryOutput,
                    GetProjectAPISummaryResult>
            query;
    private final ReturnGetProjectAPISummaryOutput complete =
            new ReturnGetProjectAPISummaryOutput();

    /** Bind the Apifox query when the Worker registers this Flow. */
    public GetProjectAPISummaryFlow(
            Query<GetProjectAPISummaryInput, GetProjectAPISummaryOutput> operation) {
        query =
                new QueryStep<
                        ProjectSummaryRequest,
                        GetProjectAPISummaryInput,
                        GetProjectAPISummaryOutput,
                        GetProjectAPISummaryResult>(
                        ProjectSummarySteps.newGetProjectAPISummaryStep(
                                        "GetProjectAPISummary",
                                        ProjectSummaryRequest.class,
                                        new StepAnnotations(
                                                "projects",
                                                "Apifox project summary",
                                                "Summarize a project’s exported OpenAPI"
                                                    + " definition."),
                                        operation,
                                        new ConnectionRef("apifox", "apifox"),
                                        input -> new GetProjectAPISummaryInput(input.projectID))
                                .branch("found", ReturnGetProjectAPISummaryOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaApifoxGetProjectAPISummary";
    }

    @Override
    public StepList<ProjectSummaryRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:projects group-label:"Apifox project summary"
    // dex:explanation text:"Return the Apifox result."
    public static final class ReturnGetProjectAPISummaryOutput
            implements Step<GetProjectAPISummaryResult> {
        @Override
        public Class<GetProjectAPISummaryResult> getInputType() {
            return GetProjectAPISummaryResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetProjectAPISummaryResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

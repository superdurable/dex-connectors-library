// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.huaweicloud;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.huaweicloud.HuaweiCloudSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the accessible IAM projects. */
public final class ListAccessibleProjectsFlow
        implements Flow<ListAccessibleProjectsFlow.ProjectListRequest> {
    /** Start this query for the projects visible to this connection. */
    @com.fasterxml.jackson.annotation.JsonPropertyOrder
    public static final class ProjectListRequest {}

    private final QueryStep<
                    ProjectListRequest,
                    ListAccessibleProjectsInput,
                    ListAccessibleProjectsOutput,
                    ListAccessibleProjectsResult>
            query;
    private final ReturnProjects complete = new ReturnProjects();

    /** Bind the HuaweiCloud query when the Worker registers this Flow. */
    public ListAccessibleProjectsFlow(
            Query<ListAccessibleProjectsInput, ListAccessibleProjectsOutput> operation) {
        query =
                new QueryStep<
                        ProjectListRequest,
                        ListAccessibleProjectsInput,
                        ListAccessibleProjectsOutput,
                        ListAccessibleProjectsResult>(
                        HuaweiCloudSteps.newListAccessibleProjectsStep(
                                        "ListAccessibleProjects",
                                        ProjectListRequest.class,
                                        new StepAnnotations(
                                                "huaweicloud",
                                                "HuaweiCloud",
                                                "Read the accessible IAM projects."),
                                        operation,
                                        new ConnectionRef("huaweicloud", "huaweicloud"),
                                        input -> new ListAccessibleProjectsInput())
                                .branch("found", ReturnProjects.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHuaweiCloudListAccessibleProjects";
    }

    @Override
    public StepList<ProjectListRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:huaweicloud group-label:"HuaweiCloud"
    // dex:explanation text:"Return the accessible IAM projects."
    public static final class ReturnProjects implements Step<ListAccessibleProjectsResult> {
        @Override
        public Class<ListAccessibleProjectsResult> getInputType() {
            return ListAccessibleProjectsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListAccessibleProjectsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read a project and its tool IDs. */
public final class GetProjectFlow implements Flow<GetProjectInput> {
    private final QueryStep<GetProjectInput, GetProjectInput, Project, ProjectResult> query;
    private final ReturnProject complete = new ReturnProject();

    /** Bind the Basecamp query when the Worker registers this Flow. */
    public GetProjectFlow(Query<GetProjectInput, Project> operation) {
        query =
                new QueryStep<GetProjectInput, GetProjectInput, Project, ProjectResult>(
                        ResourceSteps.newGetProjectStep(
                                        "GetProject",
                                        GetProjectInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Read a project and its tool IDs."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("found", ReturnProject.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampGetProject";
    }

    @Override
    public StepList<GetProjectInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnProject implements Step<ProjectResult> {
        @Override
        public Class<ProjectResult> getInputType() {
            return ProjectResult.class;
        }

        @Override
        public StepDecision execute(Context context, ProjectResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

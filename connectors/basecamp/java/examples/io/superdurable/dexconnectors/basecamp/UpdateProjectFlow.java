// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Replace a project's name and description. */
public final class UpdateProjectFlow implements Flow<UpdateProjectInput> {
    private final MutationStep<UpdateProjectInput, UpdateProjectInput, Project, ProjectBranch>
            action;
    private final ReturnProject complete = new ReturnProject();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public UpdateProjectFlow(Mutation<UpdateProjectInput, Project> operation) {
        action =
                new MutationStep<UpdateProjectInput, UpdateProjectInput, Project, ProjectBranch>(
                        ResourceSteps.newUpdateProjectStep(
                                        "UpdateProject",
                                        UpdateProjectInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Replace a project's name and description."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("updated", ReturnProject.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampUpdateProject";
    }

    @Override
    public StepList<UpdateProjectInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the acknowledged change to the caller."
    public static final class ReturnProject implements Step<ProjectBranch> {
        @Override
        public Class<ProjectBranch> getInputType() {
            return ProjectBranch.class;
        }

        @Override
        public StepDecision execute(Context context, ProjectBranch result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

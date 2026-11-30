// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Basecamp project with a name and optional description. */
public final class CreateProjectFlow implements Flow<CreateProjectInput> {
    private final MutationStep<CreateProjectInput, CreateProjectInput, Project, ProjectBranch>
            action;
    private final ReturnProject complete = new ReturnProject();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public CreateProjectFlow(Mutation<CreateProjectInput, Project> operation) {
        action =
                new MutationStep<CreateProjectInput, CreateProjectInput, Project, ProjectBranch>(
                        ResourceSteps.newCreateProjectStep(
                                        "CreateProject",
                                        CreateProjectInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Create a Basecamp project with a name and optional"
                                                        + " description."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("created", ReturnProject.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampCreateProject";
    }

    @Override
    public StepList<CreateProjectInput> getSteps() {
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

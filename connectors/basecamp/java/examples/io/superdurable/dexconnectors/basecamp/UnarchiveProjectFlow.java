// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Restore a Basecamp project to active status. */
public final class UnarchiveProjectFlow implements Flow<GetProjectInput> {
    private final MutationStep<
                    GetProjectInput,
                    GetProjectInput,
                    ProjectActionResult,
                    ProjectActionResultBranch>
            action;
    private final ReturnProjectActionResult complete = new ReturnProjectActionResult();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public UnarchiveProjectFlow(Mutation<GetProjectInput, ProjectActionResult> operation) {
        action =
                new MutationStep<
                        GetProjectInput,
                        GetProjectInput,
                        ProjectActionResult,
                        ProjectActionResultBranch>(
                        ResourceSteps.newUnarchiveProjectStep(
                                        "UnarchiveProject",
                                        GetProjectInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Restore a Basecamp project to active status."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("active", ReturnProjectActionResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampUnarchiveProject";
    }

    @Override
    public StepList<GetProjectInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the acknowledged change to the caller."
    public static final class ReturnProjectActionResult implements Step<ProjectActionResultBranch> {
        @Override
        public Class<ProjectActionResultBranch> getInputType() {
            return ProjectActionResultBranch.class;
        }

        @Override
        public StepDecision execute(Context context, ProjectActionResultBranch result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

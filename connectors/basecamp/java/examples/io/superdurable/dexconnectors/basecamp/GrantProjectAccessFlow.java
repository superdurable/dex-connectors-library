// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Grant an existing person access to a project. */
public final class GrantProjectAccessFlow implements Flow<ProjectPersonAccessInput> {
    private final MutationStep<
                    ProjectPersonAccessInput,
                    ProjectPersonAccessInput,
                    ProjectPersonAccessResult,
                    ProjectPersonAccessResultBranch>
            action;
    private final ReturnProjectPersonAccessResult complete = new ReturnProjectPersonAccessResult();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public GrantProjectAccessFlow(
            Mutation<ProjectPersonAccessInput, ProjectPersonAccessResult> operation) {
        action =
                new MutationStep<
                        ProjectPersonAccessInput,
                        ProjectPersonAccessInput,
                        ProjectPersonAccessResult,
                        ProjectPersonAccessResultBranch>(
                        ResourceSteps.newGrantProjectAccessStep(
                                        "GrantProjectAccess",
                                        ProjectPersonAccessInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Grant an existing person access to a project."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("granted", ReturnProjectPersonAccessResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampGrantProjectAccess";
    }

    @Override
    public StepList<ProjectPersonAccessInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the acknowledged change to the caller."
    public static final class ReturnProjectPersonAccessResult
            implements Step<ProjectPersonAccessResultBranch> {
        @Override
        public Class<ProjectPersonAccessResultBranch> getInputType() {
            return ProjectPersonAccessResultBranch.class;
        }

        @Override
        public StepDecision execute(Context context, ProjectPersonAccessResultBranch result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

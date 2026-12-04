// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Revoke a person's project access. */
public final class RevokeProjectAccessFlow implements Flow<ProjectPersonAccessInput> {
    private final MutationStep<
                    ProjectPersonAccessInput,
                    ProjectPersonAccessInput,
                    ProjectPersonAccessResult,
                    ProjectPersonAccessResultBranch>
            action;
    private final ReturnProjectPersonAccessResult complete = new ReturnProjectPersonAccessResult();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public RevokeProjectAccessFlow(
            Mutation<ProjectPersonAccessInput, ProjectPersonAccessResult> operation) {
        action =
                new MutationStep<
                        ProjectPersonAccessInput,
                        ProjectPersonAccessInput,
                        ProjectPersonAccessResult,
                        ProjectPersonAccessResultBranch>(
                        ResourceSteps.newRevokeProjectAccessStep(
                                        "RevokeProjectAccess",
                                        ProjectPersonAccessInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Revoke a person's project access."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("revoked", ReturnProjectPersonAccessResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampRevokeProjectAccess";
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

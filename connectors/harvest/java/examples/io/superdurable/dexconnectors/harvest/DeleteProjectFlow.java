// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Harvest project. */
public final class DeleteProjectFlow implements Flow<DeleteProjectInput> {
    private final MutationStep<
                    DeleteProjectInput, DeleteProjectInput, DeletedProject, DeleteProjectResult>
            deletion;
    private final ReturnDeletedProject complete = new ReturnDeletedProject();

    /** Bind the Harvest deletion when the Worker registers this Flow. */
    public DeleteProjectFlow(Mutation<DeleteProjectInput, DeletedProject> operation) {
        deletion =
                new MutationStep<
                        DeleteProjectInput,
                        DeleteProjectInput,
                        DeletedProject,
                        DeleteProjectResult>(
                        HarvestSteps.newDeleteProjectStep(
                                        "DeleteProject",
                                        DeleteProjectInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Delete the selected Harvest project."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedProject.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestDeleteProject";
    }

    @Override
    public StepList<DeleteProjectInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the deleted resource ID."
    public static final class ReturnDeletedProject implements Step<DeleteProjectResult> {
        @Override
        public Class<DeleteProjectResult> getInputType() {
            return DeleteProjectResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteProjectResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

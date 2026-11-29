// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update the selected Harvest project. */
public final class UpdateProjectFlow implements Flow<UpdateProjectInput> {
    private final MutationStep<UpdateProjectInput, UpdateProjectInput, Project, UpdateProjectResult>
            update;
    private final ReturnUpdateProjectRecord complete = new ReturnUpdateProjectRecord();

    /** Bind the Harvest update when the Worker registers this Flow. */
    public UpdateProjectFlow(Mutation<UpdateProjectInput, Project> operation) {
        update =
                new MutationStep<
                        UpdateProjectInput, UpdateProjectInput, Project, UpdateProjectResult>(
                        HarvestSteps.newUpdateProjectStep(
                                        "UpdateProject",
                                        UpdateProjectInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Update the selected Harvest project."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("updated", ReturnUpdateProjectRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestUpdateProject";
    }

    @Override
    public StepList<UpdateProjectInput> getSteps() {
        return StepList.startStep(update).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the updated record."
    public static final class ReturnUpdateProjectRecord implements Step<UpdateProjectResult> {
        @Override
        public Class<UpdateProjectResult> getInputType() {
            return UpdateProjectResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateProjectResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

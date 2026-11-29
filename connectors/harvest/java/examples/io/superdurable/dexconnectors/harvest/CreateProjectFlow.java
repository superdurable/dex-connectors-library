// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Harvest project. */
public final class CreateProjectFlow implements Flow<CreateProjectInput> {
    private final MutationStep<CreateProjectInput, CreateProjectInput, Project, CreateProjectResult>
            creation;
    private final ReturnCreateProjectRecord complete = new ReturnCreateProjectRecord();

    /** Bind the Harvest creation when the Worker registers this Flow. */
    public CreateProjectFlow(Mutation<CreateProjectInput, Project> operation) {
        creation =
                new MutationStep<
                        CreateProjectInput, CreateProjectInput, Project, CreateProjectResult>(
                        HarvestSteps.newCreateProjectStep(
                                        "CreateProject",
                                        CreateProjectInput.class,
                                        new StepAnnotations(
                                                "records", "Records", "Create a Harvest project."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("created", ReturnCreateProjectRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestCreateProject";
    }

    @Override
    public StepList<CreateProjectInput> getSteps() {
        return StepList.startStep(creation).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the created record."
    public static final class ReturnCreateProjectRecord implements Step<CreateProjectResult> {
        @Override
        public Class<CreateProjectResult> getInputType() {
            return CreateProjectResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateProjectResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

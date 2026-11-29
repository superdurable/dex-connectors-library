// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one project by Harvest ID. */
public final class GetProjectFlow implements Flow<GetProjectInput> {
    private final QueryStep<GetProjectInput, GetProjectInput, Project, GetProjectResult> query;
    private final ReturnProject complete = new ReturnProject();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public GetProjectFlow(Query<GetProjectInput, Project> operation) {
        query =
                new QueryStep<GetProjectInput, GetProjectInput, Project, GetProjectResult>(
                        HarvestSteps.newGetProjectStep(
                                        "GetProject",
                                        GetProjectInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Read one project by Harvest ID."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("found", ReturnProject.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestGetProject";
    }

    @Override
    public StepList<GetProjectInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the project record."
    public static final class ReturnProject implements Step<GetProjectResult> {
        @Override
        public Class<GetProjectResult> getInputType() {
            return GetProjectResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetProjectResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Harvest estimate. */
public final class DeleteEstimateFlow implements Flow<DeleteEstimateInput> {
    private final MutationStep<
                    DeleteEstimateInput, DeleteEstimateInput, DeletedEstimate, DeleteEstimateResult>
            deletion;
    private final ReturnDeletedEstimate complete = new ReturnDeletedEstimate();

    /** Bind the Harvest deletion when the Worker registers this Flow. */
    public DeleteEstimateFlow(Mutation<DeleteEstimateInput, DeletedEstimate> operation) {
        deletion =
                new MutationStep<
                        DeleteEstimateInput,
                        DeleteEstimateInput,
                        DeletedEstimate,
                        DeleteEstimateResult>(
                        HarvestSteps.newDeleteEstimateStep(
                                        "DeleteEstimate",
                                        DeleteEstimateInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Delete the selected Harvest estimate."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedEstimate.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestDeleteEstimate";
    }

    @Override
    public StepList<DeleteEstimateInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the deleted resource ID."
    public static final class ReturnDeletedEstimate implements Step<DeleteEstimateResult> {
        @Override
        public Class<DeleteEstimateResult> getInputType() {
            return DeleteEstimateResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteEstimateResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

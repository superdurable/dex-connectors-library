// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update the selected Harvest estimate. */
public final class UpdateEstimateFlow implements Flow<UpdateEstimateInput> {
    private final MutationStep<
                    UpdateEstimateInput, UpdateEstimateInput, EstimateRecord, UpdateEstimateResult>
            update;
    private final ReturnUpdateEstimateRecord complete = new ReturnUpdateEstimateRecord();

    /** Bind the Harvest update when the Worker registers this Flow. */
    public UpdateEstimateFlow(Mutation<UpdateEstimateInput, EstimateRecord> operation) {
        update =
                new MutationStep<
                        UpdateEstimateInput,
                        UpdateEstimateInput,
                        EstimateRecord,
                        UpdateEstimateResult>(
                        HarvestSteps.newUpdateEstimateStep(
                                        "UpdateEstimate",
                                        UpdateEstimateInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Update the selected Harvest estimate."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("updated", ReturnUpdateEstimateRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestUpdateEstimate";
    }

    @Override
    public StepList<UpdateEstimateInput> getSteps() {
        return StepList.startStep(update).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the updated record."
    public static final class ReturnUpdateEstimateRecord implements Step<UpdateEstimateResult> {
        @Override
        public Class<UpdateEstimateResult> getInputType() {
            return UpdateEstimateResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateEstimateResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

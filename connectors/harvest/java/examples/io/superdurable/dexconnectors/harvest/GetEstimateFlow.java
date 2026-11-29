// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one estimate by Harvest ID. */
public final class GetEstimateFlow implements Flow<GetEstimateInput> {
    private final QueryStep<GetEstimateInput, GetEstimateInput, EstimateRecord, GetEstimateResult>
            query;
    private final ReturnEstimateRecord complete = new ReturnEstimateRecord();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public GetEstimateFlow(Query<GetEstimateInput, EstimateRecord> operation) {
        query =
                new QueryStep<
                        GetEstimateInput, GetEstimateInput, EstimateRecord, GetEstimateResult>(
                        HarvestSteps.newGetEstimateStep(
                                        "GetEstimate",
                                        GetEstimateInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Read one estimate by Harvest ID."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("found", ReturnEstimateRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestGetEstimate";
    }

    @Override
    public StepList<GetEstimateInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the estimate record."
    public static final class ReturnEstimateRecord implements Step<GetEstimateResult> {
        @Override
        public Class<GetEstimateResult> getInputType() {
            return GetEstimateResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetEstimateResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

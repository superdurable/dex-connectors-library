// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Harvest estimate. */
public final class CreateEstimateFlow implements Flow<CreateEstimateInput> {
    private final MutationStep<
                    CreateEstimateInput, CreateEstimateInput, EstimateRecord, CreateEstimateResult>
            creation;
    private final ReturnCreateEstimateRecord complete = new ReturnCreateEstimateRecord();

    /** Bind the Harvest creation when the Worker registers this Flow. */
    public CreateEstimateFlow(Mutation<CreateEstimateInput, EstimateRecord> operation) {
        creation =
                new MutationStep<
                        CreateEstimateInput,
                        CreateEstimateInput,
                        EstimateRecord,
                        CreateEstimateResult>(
                        HarvestSteps.newCreateEstimateStep(
                                        "CreateEstimate",
                                        CreateEstimateInput.class,
                                        new StepAnnotations(
                                                "records", "Records", "Create a Harvest estimate."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("created", ReturnCreateEstimateRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestCreateEstimate";
    }

    @Override
    public StepList<CreateEstimateInput> getSteps() {
        return StepList.startStep(creation).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the created record."
    public static final class ReturnCreateEstimateRecord implements Step<CreateEstimateResult> {
        @Override
        public Class<CreateEstimateResult> getInputType() {
            return CreateEstimateResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateEstimateResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

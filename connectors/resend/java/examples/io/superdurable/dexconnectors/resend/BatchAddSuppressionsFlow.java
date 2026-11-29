// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.BatchAddSuppressionsInput;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.SuppressionBatch;
import io.superdurable.dexconnectors.resend.ResourceCreationSteps.BatchAddSuppressionsResult;
import io.superdurable.dexconnectors.sdk.*;

/** Batch add suppressions in Resend. */
public final class BatchAddSuppressionsFlow implements Flow<BatchAddSuppressionsInput> {
    private final MutationStep<
                    BatchAddSuppressionsInput,
                    BatchAddSuppressionsInput,
                    SuppressionBatch,
                    BatchAddSuppressionsResult>
            action;
    private final ReturnSuppressionBatch complete = new ReturnSuppressionBatch();

    /** Bind the Resend action when the Worker registers this Flow. */
    public BatchAddSuppressionsFlow(
            Mutation<BatchAddSuppressionsInput, SuppressionBatch> operation) {
        action =
                new MutationStep<
                        BatchAddSuppressionsInput,
                        BatchAddSuppressionsInput,
                        SuppressionBatch,
                        BatchAddSuppressionsResult>(
                        ResourceCreationSteps.newBatchAddSuppressionsStep(
                                        "BatchAddSuppressions",
                                        BatchAddSuppressionsInput.class,
                                        new StepAnnotations(
                                                "batch-add-suppressions",
                                                "Resend",
                                                "Batch add suppressions in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("added", ReturnSuppressionBatch.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendBatchAddSuppressions";
    }

    @Override
    public StepList<BatchAddSuppressionsInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:batch-add-suppressions group-label:"Resend"
    // dex:explanation text:"Return the SuppressionBatch result."
    public static final class ReturnSuppressionBatch implements Step<BatchAddSuppressionsResult> {
        @Override
        public Class<BatchAddSuppressionsResult> getInputType() {
            return BatchAddSuppressionsResult.class;
        }

        @Override
        public StepDecision execute(Context context, BatchAddSuppressionsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

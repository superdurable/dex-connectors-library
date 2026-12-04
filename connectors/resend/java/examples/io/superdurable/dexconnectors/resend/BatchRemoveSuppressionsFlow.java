// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Batch remove suppressions in Resend. */
public final class BatchRemoveSuppressionsFlow implements Flow<BatchRemoveSuppressionsInput> {
    private final MutationStep<
                    BatchRemoveSuppressionsInput,
                    BatchRemoveSuppressionsInput,
                    RemovedSuppressionBatch,
                    BatchRemoveSuppressionsResult>
            action;
    private final ReturnRemovedSuppressionBatch complete = new ReturnRemovedSuppressionBatch();

    /** Bind the Resend action when the Worker registers this Flow. */
    public BatchRemoveSuppressionsFlow(
            Mutation<BatchRemoveSuppressionsInput, RemovedSuppressionBatch> operation) {
        action =
                new MutationStep<
                        BatchRemoveSuppressionsInput,
                        BatchRemoveSuppressionsInput,
                        RemovedSuppressionBatch,
                        BatchRemoveSuppressionsResult>(
                        ResourceUpdateSteps.newBatchRemoveSuppressionsStep(
                                        "BatchRemoveSuppressions",
                                        BatchRemoveSuppressionsInput.class,
                                        new StepAnnotations(
                                                "batch-remove-suppressions",
                                                "Resend",
                                                "Batch remove suppressions in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("removed", ReturnRemovedSuppressionBatch.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendBatchRemoveSuppressions";
    }

    @Override
    public StepList<BatchRemoveSuppressionsInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:batch-remove-suppressions group-label:"Resend"
    // dex:explanation text:"Return the RemovedSuppressionBatch result."
    public static final class ReturnRemovedSuppressionBatch
            implements Step<BatchRemoveSuppressionsResult> {
        @Override
        public Class<BatchRemoveSuppressionsResult> getInputType() {
            return BatchRemoveSuppressionsResult.class;
        }

        @Override
        public StepDecision execute(Context context, BatchRemoveSuppressionsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

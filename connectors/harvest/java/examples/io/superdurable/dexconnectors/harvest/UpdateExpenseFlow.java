// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update the selected Harvest expense. */
public final class UpdateExpenseFlow implements Flow<UpdateExpenseInput> {
    private final MutationStep<
                    UpdateExpenseInput, UpdateExpenseInput, ExpenseRecord, UpdateExpenseResult>
            update;
    private final ReturnUpdateExpenseRecord complete = new ReturnUpdateExpenseRecord();

    /** Bind the Harvest update when the Worker registers this Flow. */
    public UpdateExpenseFlow(Mutation<UpdateExpenseInput, ExpenseRecord> operation) {
        update =
                new MutationStep<
                        UpdateExpenseInput, UpdateExpenseInput, ExpenseRecord, UpdateExpenseResult>(
                        HarvestSteps.newUpdateExpenseStep(
                                        "UpdateExpense",
                                        UpdateExpenseInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Update the selected Harvest expense."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("updated", ReturnUpdateExpenseRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestUpdateExpense";
    }

    @Override
    public StepList<UpdateExpenseInput> getSteps() {
        return StepList.startStep(update).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the updated record."
    public static final class ReturnUpdateExpenseRecord implements Step<UpdateExpenseResult> {
        @Override
        public Class<UpdateExpenseResult> getInputType() {
            return UpdateExpenseResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateExpenseResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

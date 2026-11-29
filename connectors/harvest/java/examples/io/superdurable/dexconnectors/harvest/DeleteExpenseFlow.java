// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Harvest expense. */
public final class DeleteExpenseFlow implements Flow<DeleteExpenseInput> {
    private final MutationStep<
                    DeleteExpenseInput, DeleteExpenseInput, DeletedExpense, DeleteExpenseResult>
            deletion;
    private final ReturnDeletedExpense complete = new ReturnDeletedExpense();

    /** Bind the Harvest deletion when the Worker registers this Flow. */
    public DeleteExpenseFlow(Mutation<DeleteExpenseInput, DeletedExpense> operation) {
        deletion =
                new MutationStep<
                        DeleteExpenseInput,
                        DeleteExpenseInput,
                        DeletedExpense,
                        DeleteExpenseResult>(
                        HarvestSteps.newDeleteExpenseStep(
                                        "DeleteExpense",
                                        DeleteExpenseInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Delete the selected Harvest expense."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedExpense.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestDeleteExpense";
    }

    @Override
    public StepList<DeleteExpenseInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the deleted resource ID."
    public static final class ReturnDeletedExpense implements Step<DeleteExpenseResult> {
        @Override
        public Class<DeleteExpenseResult> getInputType() {
            return DeleteExpenseResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteExpenseResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

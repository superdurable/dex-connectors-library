// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Harvest expense. */
public final class CreateExpenseFlow implements Flow<CreateExpenseInput> {
    private final MutationStep<
                    CreateExpenseInput, CreateExpenseInput, ExpenseRecord, CreateExpenseResult>
            creation;
    private final ReturnCreateExpenseRecord complete = new ReturnCreateExpenseRecord();

    /** Bind the Harvest creation when the Worker registers this Flow. */
    public CreateExpenseFlow(Mutation<CreateExpenseInput, ExpenseRecord> operation) {
        creation =
                new MutationStep<
                        CreateExpenseInput, CreateExpenseInput, ExpenseRecord, CreateExpenseResult>(
                        HarvestSteps.newCreateExpenseStep(
                                        "CreateExpense",
                                        CreateExpenseInput.class,
                                        new StepAnnotations(
                                                "records", "Records", "Create a Harvest expense."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("created", ReturnCreateExpenseRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestCreateExpense";
    }

    @Override
    public StepList<CreateExpenseInput> getSteps() {
        return StepList.startStep(creation).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the created record."
    public static final class ReturnCreateExpenseRecord implements Step<CreateExpenseResult> {
        @Override
        public Class<CreateExpenseResult> getInputType() {
            return CreateExpenseResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateExpenseResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one expense by Harvest ID. */
public final class GetExpenseFlow implements Flow<GetExpenseInput> {
    private final QueryStep<GetExpenseInput, GetExpenseInput, ExpenseRecord, GetExpenseResult>
            query;
    private final ReturnExpenseRecord complete = new ReturnExpenseRecord();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public GetExpenseFlow(Query<GetExpenseInput, ExpenseRecord> operation) {
        query =
                new QueryStep<GetExpenseInput, GetExpenseInput, ExpenseRecord, GetExpenseResult>(
                        HarvestSteps.newGetExpenseStep(
                                        "GetExpense",
                                        GetExpenseInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Read one expense by Harvest ID."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("found", ReturnExpenseRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestGetExpense";
    }

    @Override
    public StepList<GetExpenseInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the expense record."
    public static final class ReturnExpenseRecord implements Step<GetExpenseResult> {
        @Override
        public Class<GetExpenseResult> getInputType() {
            return GetExpenseResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetExpenseResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

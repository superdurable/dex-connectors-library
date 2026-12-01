// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

import com.fasterxml.jackson.databind.node.TextNode;
import io.superdurable.dex.Context;
import io.superdurable.dex.Flow;
import io.superdurable.dex.PersistenceSchema;
import io.superdurable.dex.Step;
import io.superdurable.dex.StepDecision;
import io.superdurable.dex.StepList;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationResult;
import java.util.Arrays;

/** Adds a relative adjustment to the total for one refund date. */
public final class AddToDailyTotalFlow implements Flow<AddToDailyTotalFlow.Adjustment> {
    private final Mutation<ExecuteStatementInput, StatementExecution> operation;

    /** Bind the fenced mutation to the example. */
    public AddToDailyTotalFlow(Mutation<ExecuteStatementInput, StatementExecution> operation) {
        this.operation = operation;
    }

    @Override public String getFlowType() { return "JavaPostgresqlAddToDailyTotal"; }

    @Override public StepList<Adjustment> getSteps() { return StepList.startStep(new AddAdjustment(operation)); }

    @Override public PersistenceSchema getPersistenceSchema() { return PersistenceSchema.of(); }

    /** Date and amount for one adjustment to the daily total. */
    public static final class Adjustment {
        /** Calendar date in YYYY-MM-DD format. */
        public String refundDate;
        /** Exact decimal amount in USD. */
        public String amountUsd;

        /** Create an empty input for JSON decoding. */
        public Adjustment() {}

        /** Create a daily total adjustment with an exact decimal amount. */
        public Adjustment(String refundDate, String amountUsd) {
            this.refundDate = refundDate;
            this.amountUsd = amountUsd;
        }
    }

    // dex:group group-id:refund-totals group-label:"Refund totals"
    // dex:explanation text:"Add the adjustment at most once and send unknown commits to manual reconciliation."
    public static final class AddAdjustment implements Step<Adjustment> {
        private final Mutation<ExecuteStatementInput, StatementExecution> operation;

        AddAdjustment(Mutation<ExecuteStatementInput, StatementExecution> operation) {
            this.operation = operation;
        }

        @Override public Class<Adjustment> getInputType() { return Adjustment.class; }

        @Override public StepOptions getStepOptions() { return RefundWriteWorker.writeOptions(operation); }

        @Override public StepDecision execute(Context context, Adjustment input) {
            ExecuteStatementInput statement = new ExecuteStatementInput(
                    "insert into refund_daily_totals (refund_date, total_usd) values ($1, $2) "
                            + "on conflict (refund_date) do update "
                            + "set total_usd = refund_daily_totals.total_usd + excluded.total_usd returning total_usd",
                    Arrays.asList(TextNode.valueOf(input.refundDate), TextNode.valueOf(input.amountUsd)), 0, 1L);
            MutationResult<StatementExecution> result = RefundWriteWorker.runWrite(operation, context, statement);
            // An uncertain commit requires reconciliation before another adjustment.
            if ("uncertain".equals(result.getBranch())) {
                return StepDecision.forceFail("PostgreSQL commit is uncertain. Reconcile the daily total before resubmitting.");
            }
            if (!"completed".equals(result.getBranch())) {
                return StepDecision.forceFail("PostgreSQL daily total adjustment selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

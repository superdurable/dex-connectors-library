// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sqlserver;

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

/** Records one refund per order using a repeat-safe SQL Server insert. */
public final class RecordRefundFlow implements Flow<RecordRefundFlow.Refund> {
    private final Mutation<ExecuteStatementInput, StatementExecution> operation;

    /** Bind the repeat-safe mutation to the example. */
    public RecordRefundFlow(Mutation<ExecuteStatementInput, StatementExecution> operation) {
        this.operation = operation;
    }

    @Override public String getFlowType() { return "JavaSqlServerRecordRefund"; }

    @Override public StepList<Refund> getSteps() { return StepList.startStep(new InsertRefund(operation)); }

    @Override public PersistenceSchema getPersistenceSchema() { return PersistenceSchema.of(); }

    /** Order and currency amount for the ledger. */
    public static final class Refund {
        /** Order ID that uniquely identifies the refund. */
        public String orderId;
        /** Exact decimal amount in USD. */
        public String amountUsd;

        /** Create an empty input for JSON decoding. */
        public Refund() {}

        /** Create a refund for an order with an exact decimal amount. */
        public Refund(String orderId, String amountUsd) {
            this.orderId = orderId;
            this.amountUsd = amountUsd;
        }
    }

    // dex:group group-id:refund-ledger group-label:"Refund ledger"
    // dex:explanation text:"Record the refund if the order does not already have a ledger entry."
    public static final class InsertRefund implements Step<Refund> {
        private final Mutation<ExecuteStatementInput, StatementExecution> operation;

        InsertRefund(Mutation<ExecuteStatementInput, StatementExecution> operation) {
            this.operation = operation;
        }

        @Override public Class<Refund> getInputType() { return Refund.class; }

        @Override public StepOptions getStepOptions() { return RefundWriteWorker.writeOptions(operation); }

        @Override public StepDecision execute(Context context, Refund input) {
            ExecuteStatementInput statement = new ExecuteStatementInput(
                    "insert into dbo.refund_ledger (order_id, amount_usd, idempotency_key) "
                            + "output inserted.refund_id as refund_id, inserted.amount_usd as amount_usd "
                            + "select @p1, cast(@p2 as decimal(12,2)), cast(@p3 as uniqueidentifier) "
                            + "where not exists (select 1 from dbo.refund_ledger with (updlock,holdlock) where order_id = @p1)",
                    Arrays.asList(TextNode.valueOf(input.orderId), TextNode.valueOf(input.amountUsd)), 3, 1L, true);
            MutationResult<StatementExecution> result = RefundWriteWorker.runWrite(operation, context, statement);
            if (!"completed".equals(result.getBranch())) {
                return StepDecision.forceFail("SQL Server refund insert selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

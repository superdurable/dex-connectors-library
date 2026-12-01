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
import io.superdurable.dexconnectors.sqlserver.SqlServerSteps.QueryRowsResult;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.ConnectorOperations;
import io.superdurable.dexconnectors.sdk.ConnectorSteps;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;
import io.superdurable.dexconnectors.sdk.RetryException;
import io.superdurable.dexconnectors.sdk.StepDefaults;
import java.util.Collections;

/** Look up a refund by order ID on the SQL Server ledger. */
public final class LookupRefundFlow implements Flow<LookupRefundFlow.Lookup> {
    static final String CONNECTION_NAME = "microsoft-sql-server";
    private final Query<QueryRowsInput, RowSet> operation;

    /** Bind the lookup query to the example's static SQL Server connection. */
    public LookupRefundFlow(Query<QueryRowsInput, RowSet> operation) {
        this.operation = operation;
    }

    @Override public String getFlowType() {
        return "JavaSqlServerLookupRefund";
    }

    @Override public StepList<Lookup> getSteps() {
        return StepList.startStep(new ReadRefund(operation)).otherSteps(new ReturnRefund());
    }

    @Override public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input for the refund ledger lookup. */
    public static final class Lookup {
        /** The order ID to look up. */
        public String orderId;

        /** Construct an empty lookup for JSON decoding. */
        public Lookup() {}

        /** Construct a lookup for the given order. */
        public Lookup(String orderId) { this.orderId = orderId; }
    }

    // dex:group group-id:refund-ledger group-label:"Refund ledger"
    // dex:explanation text:"Read the ledger entry for the selected order."
    public static final class ReadRefund implements Step<Lookup> {
        private final Query<QueryRowsInput, RowSet> operation;

        ReadRefund(Query<QueryRowsInput, RowSet> operation) {
            this.operation = operation;
        }

        @Override public Class<Lookup> getInputType() { return Lookup.class; }

        @Override public StepOptions getStepOptions() {
            StepDefaults defaults = operation.definition().getStepDefaults();
            return StepOptions.newBuilder().executeMethodTimeout(defaults.getExecuteMethodTimeout())
                    .executeDurability(defaults.toDexStepDurability())
                    .executeRetry(defaults.getExecuteRetry().toDexRetryPolicy(0)).build();
        }

        @Override public StepDecision execute(Context context, Lookup input) {
            Call call = Call.forStep(context, new ConnectionRef("microsoft-sql-server", CONNECTION_NAME),
                    operation.definition().getOperation(), 1);
            QueryRowsInput query = new QueryRowsInput(
                    "select refund_id, amount_usd from dbo.refund_ledger where order_id = @p1",
                    Collections.singletonList(TextNode.valueOf(input.orderId)));
            QueryResult<RowSet> result;
            try {
                result = ConnectorOperations.runQuery(operation, call, query);
            } catch (RetryException error) {
                throw ConnectorSteps.throwDexRetry(error);
            } catch (InterruptedException error) {
                Thread.currentThread().interrupt();
                throw new IllegalStateException("SQL Server query was interrupted", error);
            }
            if (!"completed".equals(result.getBranch())) {
                return StepDecision.forceFail("SQL Server refund lookup selected " + result.getBranch());
            }
            return StepDecision.goTo(ReturnRefund.class, new QueryRowsResult(result.getBranch(),
                    result.getValue(), result.getReceipt(), result.getFailure()));
        }
    }

    // dex:group group-id:refund-ledger group-label:"Refund ledger"
    // dex:explanation text:"Return the refund ledger rows for the selected order."
    public static final class ReturnRefund implements Step<QueryRowsResult> {
        @Override public Class<QueryRowsResult> getInputType() { return QueryRowsResult.class; }

        @Override public StepDecision execute(Context context, QueryRowsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

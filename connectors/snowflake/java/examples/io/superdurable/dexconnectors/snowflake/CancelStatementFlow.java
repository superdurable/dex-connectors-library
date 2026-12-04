// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.snowflake.SnowflakeSteps.*;

/** Cancel the selected Snowflake statement. */
public final class CancelStatementFlow implements Flow<CancelStatementFlow.CancelStatementRequest> {
    /** Cancel the selected Snowflake statement. */
    public static final class CancelStatementRequest {
        /** Statement handle returned by Snowflake. */
        public String statementHandle;
    }

    private final MutationStep<
                    CancelStatementRequest,
                    CancelStatementInput,
                    StatementCancellation,
                    CancelStatementResult>
            cancellation;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the Snowflake cancellation when the Worker registers this Flow. */
    public CancelStatementFlow(Mutation<CancelStatementInput, StatementCancellation> operation) {
        cancellation =
                new MutationStep<
                        CancelStatementRequest,
                        CancelStatementInput,
                        StatementCancellation,
                        CancelStatementResult>(
                        SnowflakeSteps.newCancelStatementStep(
                                        "CancelStatement",
                                        CancelStatementRequest.class,
                                        new StepAnnotations(
                                                "snowflake",
                                                "Snowflake",
                                                "Cancel the selected Snowflake statement."),
                                        operation,
                                        new ConnectionRef("snowflake", "snowflake"),
                                        input -> new CancelStatementInput(input.statementHandle))
                                .branch("canceled", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSnowflakeCancelStatement";
    }

    @Override
    public StepList<CancelStatementRequest> getSteps() {
        return StepList.startStep(cancellation).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:snowflake group-label:"Snowflake"
    // dex:explanation text:"Return the selected Snowflake result."
    public static final class ReturnResult implements Step<CancelStatementResult> {
        @Override
        public Class<CancelStatementResult> getInputType() {
            return CancelStatementResult.class;
        }

        @Override
        public StepDecision execute(Context context, CancelStatementResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

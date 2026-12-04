// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.snowflake.SnowflakeSteps.*;

/** Read partition zero of the selected Snowflake statement. */
public final class GetStatementResultFlow
        implements Flow<GetStatementResultFlow.GetStatementResultRequest> {
    /** Read partition zero of the selected Snowflake statement. */
    public static final class GetStatementResultRequest {
        /** Statement handle returned by Snowflake. */
        public String statementHandle;
    }

    private final QueryStep<
                    GetStatementResultRequest,
                    GetStatementResultInput,
                    StatementResult,
                    GetStatementResultResult>
            query;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the Snowflake query when the Worker registers this Flow. */
    public GetStatementResultFlow(Query<GetStatementResultInput, StatementResult> operation) {
        query =
                new QueryStep<
                        GetStatementResultRequest,
                        GetStatementResultInput,
                        StatementResult,
                        GetStatementResultResult>(
                        SnowflakeSteps.newGetStatementResultStep(
                                        "GetStatementResult",
                                        GetStatementResultRequest.class,
                                        new StepAnnotations(
                                                "snowflake",
                                                "Snowflake",
                                                "Read partition zero of the selected Snowflake"
                                                        + " statement."),
                                        operation,
                                        new ConnectionRef("snowflake", "snowflake"),
                                        input ->
                                                new GetStatementResultInput(
                                                        input.statementHandle, 0, null))
                                .branch("completed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSnowflakeGetStatementResult";
    }

    @Override
    public StepList<GetStatementResultRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:snowflake group-label:"Snowflake"
    // dex:explanation text:"Return the selected Snowflake result."
    public static final class ReturnResult implements Step<GetStatementResultResult> {
        @Override
        public Class<GetStatementResultResult> getInputType() {
            return GetStatementResultResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetStatementResultResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

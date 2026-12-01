// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.snowflake.SnowflakeSteps.*;

/** Submit one parameterized Snowflake query. */
public final class SubmitStatementFlow implements Flow<SubmitStatementFlow.SubmitStatementRequest> {
    /** Submit one parameterized Snowflake query. */
    public static final class SubmitStatementRequest {
        /** Account identifier to bind to the example query. */
        public String accountId;
    }

    private final MutationStep<
                    SubmitStatementRequest,
                    SubmitStatementInput,
                    StatementSubmission,
                    SubmitStatementResult>
            submission;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the Snowflake submission when the Worker registers this Flow. */
    public SubmitStatementFlow(Mutation<SubmitStatementInput, StatementSubmission> operation) {
        submission =
                new MutationStep<
                        SubmitStatementRequest,
                        SubmitStatementInput,
                        StatementSubmission,
                        SubmitStatementResult>(
                        SnowflakeSteps.newSubmitStatementStep(
                                        "SubmitStatement",
                                        SubmitStatementRequest.class,
                                        new StepAnnotations(
                                                "snowflake",
                                                "Snowflake",
                                                "Submit one parameterized Snowflake query."),
                                        operation,
                                        new ConnectionRef("snowflake", "snowflake"),
                                        input ->
                                                new SubmitStatementInput(
                                                        "SELECT ? AS EVENT_COUNT",
                                                        java.util.Collections.singletonList(
                                                                input.accountId)))
                                .branch("submitted", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSnowflakeSubmitStatement";
    }

    @Override
    public StepList<SubmitStatementRequest> getSteps() {
        return StepList.startStep(submission).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:snowflake group-label:"Snowflake"
    // dex:explanation text:"Return the selected Snowflake result."
    public static final class ReturnResult implements Step<SubmitStatementResult> {
        @Override
        public Class<SubmitStatementResult> getInputType() {
            return SubmitStatementResult.class;
        }

        @Override
        public StepDecision execute(Context context, SubmitStatementResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.AccountReadsModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get log from Resend. */
public final class GetLogFlow implements Flow<GetLogInput> {
    private final QueryStep<GetLogInput, GetLogInput, RequestLog, GetLogResult> query;
    private final ReturnRequestLog complete = new ReturnRequestLog();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetLogFlow(Query<GetLogInput, RequestLog> operation) {
        query =
                new QueryStep<GetLogInput, GetLogInput, RequestLog, GetLogResult>(
                        ResendQueries.newGetLogStep(
                                        "GetLog",
                                        GetLogInput.class,
                                        new StepAnnotations(
                                                "get-log",
                                                "Resend domains, logs and broadcasts",
                                                "Get log from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnRequestLog.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetLog";
    }

    @Override
    public StepList<GetLogInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-log group-label:"Resend domains, logs and broadcasts"
    // dex:explanation text:"Return the RequestLog result."
    public static final class ReturnRequestLog implements Step<GetLogResult> {
        @Override
        public Class<GetLogResult> getInputType() {
            return GetLogResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetLogResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

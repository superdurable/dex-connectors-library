// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.AccountReadsModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List logs from Resend. */
public final class ListLogsFlow implements Flow<ListLogsInput> {
    private final QueryStep<ListLogsInput, ListLogsInput, RequestLogPage, ListLogsResult> query;
    private final ReturnRequestLogPage complete = new ReturnRequestLogPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListLogsFlow(Query<ListLogsInput, RequestLogPage> operation) {
        query =
                new QueryStep<ListLogsInput, ListLogsInput, RequestLogPage, ListLogsResult>(
                        ResendQueries.newListLogsStep(
                                        "ListLogs",
                                        ListLogsInput.class,
                                        new StepAnnotations(
                                                "list-logs",
                                                "Resend domains, logs and broadcasts",
                                                "List logs from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnRequestLogPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListLogs";
    }

    @Override
    public StepList<ListLogsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-logs group-label:"Resend domains, logs and broadcasts"
    // dex:explanation text:"Return the RequestLogPage result."
    public static final class ReturnRequestLogPage implements Step<ListLogsResult> {
        @Override
        public Class<ListLogsResult> getInputType() {
            return ListLogsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListLogsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

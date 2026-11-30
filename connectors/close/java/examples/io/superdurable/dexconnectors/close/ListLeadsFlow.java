// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read a page of leads from Close. */
public final class ListLeadsFlow implements Flow<ListLeadsFlow.ListLeadsRequest> {
    /** Read a page of leads from Close. */
    public static final class ListLeadsRequest {
        /** Skip is the zero-based offset into the lead list. */
        public long skip;

        /** Limit caps leads returned; zero uses 100. */
        public long limit;
    }

    private final QueryStep<ListLeadsRequest, ListLeadsInput, LeadPage, ListLeadsResult> query;
    private final ReturnLeadPage complete = new ReturnLeadPage();

    /** Bind the Close query when the Worker registers this Flow. */
    public ListLeadsFlow(Query<ListLeadsInput, LeadPage> operation) {
        query =
                new QueryStep<ListLeadsRequest, ListLeadsInput, LeadPage, ListLeadsResult>(
                        CloseSteps.newListLeadsStep(
                                        "ListLeads",
                                        ListLeadsRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Read a page of leads from Close."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new ListLeadsInput(input.skip, input.limit))
                                .branch("listed", ReturnLeadPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseListLeads";
    }

    @Override
    public StepList<ListLeadsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnLeadPage implements Step<ListLeadsResult> {
        @Override
        public Class<ListLeadsResult> getInputType() {
            return ListLeadsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListLeadsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

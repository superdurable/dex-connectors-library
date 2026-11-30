// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read a page of opportunities from Close. */
public final class ListOpportunitiesFlow
        implements Flow<ListOpportunitiesFlow.ListOpportunitiesRequest> {
    /** Read a page of opportunities from Close. */
    public static final class ListOpportunitiesRequest {
        /** LeadID identifies the parent lead. */
        public String leadId;

        /** Skip is the zero-based offset. */
        public long skip;

        /** Limit caps records; zero uses 100. */
        public long limit;
    }

    private final QueryStep<
                    ListOpportunitiesRequest,
                    ListOpportunitiesInput,
                    OpportunityPage,
                    ListOpportunitiesResult>
            query;
    private final ReturnOpportunityPage complete = new ReturnOpportunityPage();

    /** Bind the Close query when the Worker registers this Flow. */
    public ListOpportunitiesFlow(Query<ListOpportunitiesInput, OpportunityPage> operation) {
        query =
                new QueryStep<
                        ListOpportunitiesRequest,
                        ListOpportunitiesInput,
                        OpportunityPage,
                        ListOpportunitiesResult>(
                        CloseSteps.newListOpportunitiesStep(
                                        "ListOpportunities",
                                        ListOpportunitiesRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Read a page of opportunities from Close."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input ->
                                                new ListOpportunitiesInput(
                                                        input.leadId, input.skip, input.limit))
                                .branch("listed", ReturnOpportunityPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseListOpportunities";
    }

    @Override
    public StepList<ListOpportunitiesRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnOpportunityPage implements Step<ListOpportunitiesResult> {
        @Override
        public Class<ListOpportunitiesResult> getInputType() {
            return ListOpportunitiesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListOpportunitiesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

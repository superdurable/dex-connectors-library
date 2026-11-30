// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected opportunity from Close. */
public final class GetOpportunityFlow implements Flow<GetOpportunityFlow.GetOpportunityRequest> {
    /** Read the selected opportunity from Close. */
    public static final class GetOpportunityRequest {
        /** OpportunityID is the Close oppo_ identifier. */
        public String opportunityId;
    }

    private final QueryStep<
                    GetOpportunityRequest, GetOpportunityInput, Opportunity, GetOpportunityResult>
            query;
    private final ReturnOpportunity complete = new ReturnOpportunity();

    /** Bind the Close query when the Worker registers this Flow. */
    public GetOpportunityFlow(Query<GetOpportunityInput, Opportunity> operation) {
        query =
                new QueryStep<
                        GetOpportunityRequest,
                        GetOpportunityInput,
                        Opportunity,
                        GetOpportunityResult>(
                        CloseSteps.newGetOpportunityStep(
                                        "GetOpportunity",
                                        GetOpportunityRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Read the selected opportunity from Close."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new GetOpportunityInput(input.opportunityId))
                                .branch("found", ReturnOpportunity.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseGetOpportunity";
    }

    @Override
    public StepList<GetOpportunityRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnOpportunity implements Step<GetOpportunityResult> {
        @Override
        public Class<GetOpportunityResult> getInputType() {
            return GetOpportunityResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetOpportunityResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

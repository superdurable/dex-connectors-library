// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected lead from Close. */
public final class GetLeadFlow implements Flow<GetLeadFlow.GetLeadRequest> {
    /** Read the selected lead from Close. */
    public static final class GetLeadRequest {
        /** LeadID is the Close lead_ identifier. */
        public String leadId;
    }

    private final QueryStep<GetLeadRequest, GetLeadInput, Lead, GetLeadResult> query;
    private final ReturnLead complete = new ReturnLead();

    /** Bind the Close query when the Worker registers this Flow. */
    public GetLeadFlow(Query<GetLeadInput, Lead> operation) {
        query =
                new QueryStep<GetLeadRequest, GetLeadInput, Lead, GetLeadResult>(
                        CloseSteps.newGetLeadStep(
                                        "GetLead",
                                        GetLeadRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Read the selected lead from Close."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new GetLeadInput(input.leadId))
                                .branch("found", ReturnLead.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseGetLead";
    }

    @Override
    public StepList<GetLeadRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnLead implements Step<GetLeadResult> {
        @Override
        public Class<GetLeadResult> getInputType() {
            return GetLeadResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetLeadResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

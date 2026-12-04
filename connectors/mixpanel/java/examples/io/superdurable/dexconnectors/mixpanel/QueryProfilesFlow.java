// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.mixpanel.MixpanelSteps.QueryProfilesResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read the identity of one profile. */
public final class QueryProfilesFlow implements Flow<QueryProfilesFlow.Request> {
    /** Safe input for the QueryProfiles example. */
    public static final class Request {
        /** Profile identity to look up. */
        public String distinctID;
    }

    private final QueryStep<Request, QueryProfilesInput, QueriedProfiles, QueryProfilesResult>
            providerStep;
    private final Complete complete = new Complete();

    /** Bind the provider operation to the static mixpanel connection. */
    public QueryProfilesFlow(Query<QueryProfilesInput, QueriedProfiles> operation) {
        providerStep =
                new QueryStep<Request, QueryProfilesInput, QueriedProfiles, QueryProfilesResult>(
                        MixpanelSteps.newQueryProfilesStep(
                                        "QueryProfilesInMixpanel",
                                        Request.class,
                                        new StepAnnotations(
                                                "mixpanel",
                                                "Mixpanel",
                                                "Read the identity of one profile."),
                                        operation,
                                        new ConnectionRef("mixpanel", "mixpanel"),
                                        request -> new QueryProfilesInput(request.distinctID))
                                .branch("queried", Complete.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaMixpanelQueryProfiles";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(providerStep).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:mixpanel group-label:"Mixpanel"
    // dex:explanation text:"Complete with the Mixpanel operation result."
    public static final class Complete implements Step<QueryProfilesResult> {
        @Override
        public Class<QueryProfilesResult> getInputType() {
            return QueryProfilesResult.class;
        }

        @Override
        public StepDecision execute(Context context, QueryProfilesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

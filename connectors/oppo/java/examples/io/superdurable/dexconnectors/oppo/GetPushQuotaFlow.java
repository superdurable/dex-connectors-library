// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oppo;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.oppo.OppoSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the daily push quota. */
public final class GetPushQuotaFlow implements Flow<GetPushQuotaFlow.QuotaRequest> {
    /** Start this query for the app bound to the connection. */
    @com.fasterxml.jackson.annotation.JsonIgnoreProperties(ignoreUnknown = true)
    public static final class QuotaRequest {}

    private final QueryStep<QuotaRequest, GetPushQuotaInput, GetPushQuotaOutput, GetPushQuotaResult>
            query;
    private final ReturnPushQuota complete = new ReturnPushQuota();

    /** Bind the Oppo query when the Worker registers this Flow. */
    public GetPushQuotaFlow(Query<GetPushQuotaInput, GetPushQuotaOutput> operation) {
        query =
                new QueryStep<
                        QuotaRequest, GetPushQuotaInput, GetPushQuotaOutput, GetPushQuotaResult>(
                        OppoSteps.newGetPushQuotaStep(
                                        "GetPushQuota",
                                        QuotaRequest.class,
                                        new StepAnnotations(
                                                "oppo", "Oppo", "Read the daily push quota."),
                                        operation,
                                        new ConnectionRef("oppo", "oppo"),
                                        input -> new GetPushQuotaInput())
                                .branch("found", ReturnPushQuota.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaOppoGetPushQuota";
    }

    @Override
    public StepList<QuotaRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:oppo group-label:"Oppo"
    // dex:explanation text:"Return the daily push quota."
    public static final class ReturnPushQuota implements Step<GetPushQuotaResult> {
        @Override
        public Class<GetPushQuotaResult> getInputType() {
            return GetPushQuotaResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetPushQuotaResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

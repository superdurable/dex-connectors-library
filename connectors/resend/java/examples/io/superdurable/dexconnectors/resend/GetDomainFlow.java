// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one domain from Resend. */
public final class GetDomainFlow implements Flow<GetDomainInput> {
    private final QueryStep<GetDomainInput, GetDomainInput, Domain, GetDomainResult> query;
    private final ReturnDomain complete = new ReturnDomain();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetDomainFlow(Query<GetDomainInput, Domain> operation) {
        query =
                new QueryStep<GetDomainInput, GetDomainInput, Domain, GetDomainResult>(
                        ResendQueries.newGetDomainStep(
                                        "GetDomain",
                                        GetDomainInput.class,
                                        new StepAnnotations(
                                                "get-domain",
                                                "Resend domains",
                                                "Read one domain from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnDomain.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetDomain";
    }

    @Override
    public StepList<GetDomainInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-domain group-label:"Resend domains"
    // dex:explanation text:"Return the Domain result."
    public static final class ReturnDomain implements Step<GetDomainResult> {
        @Override
        public Class<GetDomainResult> getInputType() {
            return GetDomainResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetDomainResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

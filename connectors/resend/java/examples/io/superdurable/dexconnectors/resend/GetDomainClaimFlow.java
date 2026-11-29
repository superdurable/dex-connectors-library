// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.AccountReadsModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get domain claim from Resend. */
public final class GetDomainClaimFlow implements Flow<GetDomainClaimInput> {
    private final QueryStep<
                    GetDomainClaimInput, GetDomainClaimInput, DomainClaim, GetDomainClaimResult>
            query;
    private final ReturnDomainClaim complete = new ReturnDomainClaim();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetDomainClaimFlow(Query<GetDomainClaimInput, DomainClaim> operation) {
        query =
                new QueryStep<
                        GetDomainClaimInput,
                        GetDomainClaimInput,
                        DomainClaim,
                        GetDomainClaimResult>(
                        ResendQueries.newGetDomainClaimStep(
                                        "GetDomainClaim",
                                        GetDomainClaimInput.class,
                                        new StepAnnotations(
                                                "get-domain-claim",
                                                "Resend domains, logs and broadcasts",
                                                "Get domain claim from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnDomainClaim.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetDomainClaim";
    }

    @Override
    public StepList<GetDomainClaimInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-domain-claim group-label:"Resend domains, logs and broadcasts"
    // dex:explanation text:"Return the DomainClaim result."
    public static final class ReturnDomainClaim implements Step<GetDomainClaimResult> {
        @Override
        public Class<GetDomainClaimResult> getInputType() {
            return GetDomainClaimResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetDomainClaimResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

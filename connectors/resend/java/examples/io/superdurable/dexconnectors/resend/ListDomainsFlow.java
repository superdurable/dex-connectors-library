// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List domains from Resend. */
public final class ListDomainsFlow implements Flow<ListDomainsInput> {
    private final QueryStep<ListDomainsInput, ListDomainsInput, DomainPage, ListDomainsResult>
            query;
    private final ReturnDomainPage complete = new ReturnDomainPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListDomainsFlow(Query<ListDomainsInput, DomainPage> operation) {
        query =
                new QueryStep<ListDomainsInput, ListDomainsInput, DomainPage, ListDomainsResult>(
                        ResendQueries.newListDomainsStep(
                                        "ListDomains",
                                        ListDomainsInput.class,
                                        new StepAnnotations(
                                                "list-domains",
                                                "Resend domains",
                                                "List domains from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnDomainPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListDomains";
    }

    @Override
    public StepList<ListDomainsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-domains group-label:"Resend domains"
    // dex:explanation text:"Return the DomainPage result."
    public static final class ReturnDomainPage implements Step<ListDomainsResult> {
        @Override
        public Class<ListDomainsResult> getInputType() {
            return ListDomainsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListDomainsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

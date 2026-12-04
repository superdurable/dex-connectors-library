// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.mailgun.ListDomainsFlow.DomainSelection;
import io.superdurable.dexconnectors.mailgun.MailgunSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List a page of sending domains. */
public final class ListDomainsFlow implements Flow<DomainSelection> {
    /** Fields entered when starting this Mailgun Flow. */
    public static final class DomainSelection {
        /** Zero-based page offset. */
        public long skip;

        /** Page size up to 1000. Zero uses Mailgun’s default. */
        public long limit;
    }

    private final QueryStep<DomainSelection, ListDomainsInput, DomainsOutput, ListDomainsResult>
            query;
    private final ReturnDomainsOutput complete = new ReturnDomainsOutput();

    /** Bind the Mailgun operation when the Worker registers this Flow. */
    public ListDomainsFlow(Query<ListDomainsInput, DomainsOutput> operation) {
        query =
                new QueryStep<DomainSelection, ListDomainsInput, DomainsOutput, ListDomainsResult>(
                        MailgunSteps.newListDomainsStep(
                                        "ListDomains",
                                        DomainSelection.class,
                                        new StepAnnotations(
                                                "mailgun",
                                                "Mailgun",
                                                "List a page of sending domains."),
                                        operation,
                                        new ConnectionRef("mailgun", "mailgun"),
                                        input -> new ListDomainsInput(input.skip, input.limit))
                                .branch("listed", ReturnDomainsOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaMailgunListDomains";
    }

    @Override
    public StepList<DomainSelection> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:mailgun group-label:"Mailgun"
    // dex:explanation text:"Return the selected Mailgun result."
    public static final class ReturnDomainsOutput implements Step<ListDomainsResult> {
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

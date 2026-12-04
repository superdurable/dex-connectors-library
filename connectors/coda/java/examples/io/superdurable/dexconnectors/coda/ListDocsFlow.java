// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.coda.CodaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of accessible documents. */
public final class ListDocsFlow implements Flow<ListDocsInput> {
    private final QueryStep<ListDocsInput, ListDocsInput, DocsPage, ListDocsResult> query;
    private final ReturnDocsPage complete = new ReturnDocsPage();

    /** Bind the Coda query when the Worker registers this Flow. */
    public ListDocsFlow(Query<ListDocsInput, DocsPage> operation) {
        query =
                new QueryStep<ListDocsInput, ListDocsInput, DocsPage, ListDocsResult>(
                        CodaSteps.newListDocsStep(
                                        "ListDocs",
                                        ListDocsInput.class,
                                        new StepAnnotations(
                                                "coda",
                                                "Coda",
                                                "List one page of accessible documents."),
                                        operation,
                                        new ConnectionRef("coda", "coda"),
                                        input -> input)
                                .branch("listed", ReturnDocsPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCodaListDocs";
    }

    @Override
    public StepList<ListDocsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:coda group-label:"Coda"
    // dex:explanation text:"Return the listDocs result."
    public static final class ReturnDocsPage implements Step<ListDocsResult> {
        @Override
        public Class<ListDocsResult> getInputType() {
            return ListDocsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListDocsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

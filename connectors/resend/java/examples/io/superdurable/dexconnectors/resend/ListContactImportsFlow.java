// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ContactsModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List contact imports from Resend. */
public final class ListContactImportsFlow implements Flow<ListContactImportsInput> {
    private final QueryStep<
                    ListContactImportsInput,
                    ListContactImportsInput,
                    ContactImportPage,
                    ListContactImportsResult>
            query;
    private final ReturnContactImportPage complete = new ReturnContactImportPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListContactImportsFlow(Query<ListContactImportsInput, ContactImportPage> operation) {
        query =
                new QueryStep<
                        ListContactImportsInput,
                        ListContactImportsInput,
                        ContactImportPage,
                        ListContactImportsResult>(
                        ResendQueries.newListContactImportsStep(
                                        "ListContactImports",
                                        ListContactImportsInput.class,
                                        new StepAnnotations(
                                                "list-contact-imports",
                                                "Resend contacts",
                                                "List contact imports from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnContactImportPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListContactImports";
    }

    @Override
    public StepList<ListContactImportsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-contact-imports group-label:"Resend contacts"
    // dex:explanation text:"Return the ContactImportPage result."
    public static final class ReturnContactImportPage implements Step<ListContactImportsResult> {
        @Override
        public Class<ListContactImportsResult> getInputType() {
            return ListContactImportsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListContactImportsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

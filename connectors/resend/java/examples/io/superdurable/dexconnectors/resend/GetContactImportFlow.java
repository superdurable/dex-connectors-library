// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ContactsModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get contact import from Resend. */
public final class GetContactImportFlow implements Flow<GetContactImportInput> {
    private final QueryStep<
                    GetContactImportInput,
                    GetContactImportInput,
                    ContactImport,
                    GetContactImportResult>
            query;
    private final ReturnContactImport complete = new ReturnContactImport();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetContactImportFlow(Query<GetContactImportInput, ContactImport> operation) {
        query =
                new QueryStep<
                        GetContactImportInput,
                        GetContactImportInput,
                        ContactImport,
                        GetContactImportResult>(
                        ResendQueries.newGetContactImportStep(
                                        "GetContactImport",
                                        GetContactImportInput.class,
                                        new StepAnnotations(
                                                "get-contact-import",
                                                "Resend contacts",
                                                "Get contact import from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnContactImport.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetContactImport";
    }

    @Override
    public StepList<GetContactImportInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-contact-import group-label:"Resend contacts"
    // dex:explanation text:"Return the ContactImport result."
    public static final class ReturnContactImport implements Step<GetContactImportResult> {
        @Override
        public Class<GetContactImportResult> getInputType() {
            return GetContactImportResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetContactImportResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.EmailReadsModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List email attachments from Resend. */
public final class ListEmailAttachmentsFlow implements Flow<ListEmailAttachmentsInput> {
    private final QueryStep<
                    ListEmailAttachmentsInput,
                    ListEmailAttachmentsInput,
                    EmailAttachmentPage,
                    ListEmailAttachmentsResult>
            query;
    private final ReturnEmailAttachmentPage complete = new ReturnEmailAttachmentPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListEmailAttachmentsFlow(
            Query<ListEmailAttachmentsInput, EmailAttachmentPage> operation) {
        query =
                new QueryStep<
                        ListEmailAttachmentsInput,
                        ListEmailAttachmentsInput,
                        EmailAttachmentPage,
                        ListEmailAttachmentsResult>(
                        ResendQueries.newListEmailAttachmentsStep(
                                        "ListEmailAttachments",
                                        ListEmailAttachmentsInput.class,
                                        new StepAnnotations(
                                                "list-email-attachments",
                                                "Resend email",
                                                "List email attachments from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnEmailAttachmentPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListEmailAttachments";
    }

    @Override
    public StepList<ListEmailAttachmentsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-email-attachments group-label:"Resend email"
    // dex:explanation text:"Return the EmailAttachmentPage result."
    public static final class ReturnEmailAttachmentPage
            implements Step<ListEmailAttachmentsResult> {
        @Override
        public Class<ListEmailAttachmentsResult> getInputType() {
            return ListEmailAttachmentsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListEmailAttachmentsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

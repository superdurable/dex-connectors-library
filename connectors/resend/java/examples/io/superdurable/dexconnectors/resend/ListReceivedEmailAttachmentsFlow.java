// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.EmailReadsModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List received email attachments from Resend. */
public final class ListReceivedEmailAttachmentsFlow
        implements Flow<ListReceivedEmailAttachmentsInput> {
    private final QueryStep<
                    ListReceivedEmailAttachmentsInput,
                    ListReceivedEmailAttachmentsInput,
                    EmailAttachmentPage,
                    ListReceivedEmailAttachmentsResult>
            query;
    private final ReturnEmailAttachmentPage complete = new ReturnEmailAttachmentPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListReceivedEmailAttachmentsFlow(
            Query<ListReceivedEmailAttachmentsInput, EmailAttachmentPage> operation) {
        query =
                new QueryStep<
                        ListReceivedEmailAttachmentsInput,
                        ListReceivedEmailAttachmentsInput,
                        EmailAttachmentPage,
                        ListReceivedEmailAttachmentsResult>(
                        ResendQueries.newListReceivedEmailAttachmentsStep(
                                        "ListReceivedEmailAttachments",
                                        ListReceivedEmailAttachmentsInput.class,
                                        new StepAnnotations(
                                                "list-received-email-attachments",
                                                "Resend email",
                                                "List received email attachments from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnEmailAttachmentPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListReceivedEmailAttachments";
    }

    @Override
    public StepList<ListReceivedEmailAttachmentsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-received-email-attachments group-label:"Resend email"
    // dex:explanation text:"Return the EmailAttachmentPage result."
    public static final class ReturnEmailAttachmentPage
            implements Step<ListReceivedEmailAttachmentsResult> {
        @Override
        public Class<ListReceivedEmailAttachmentsResult> getInputType() {
            return ListReceivedEmailAttachmentsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListReceivedEmailAttachmentsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

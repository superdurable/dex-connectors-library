// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.EmailReadsModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get received email attachment from Resend. */
public final class GetReceivedEmailAttachmentFlow implements Flow<GetReceivedEmailAttachmentInput> {
    private final QueryStep<
                    GetReceivedEmailAttachmentInput,
                    GetReceivedEmailAttachmentInput,
                    EmailAttachment,
                    GetReceivedEmailAttachmentResult>
            query;
    private final ReturnEmailAttachment complete = new ReturnEmailAttachment();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetReceivedEmailAttachmentFlow(
            Query<GetReceivedEmailAttachmentInput, EmailAttachment> operation) {
        query =
                new QueryStep<
                        GetReceivedEmailAttachmentInput,
                        GetReceivedEmailAttachmentInput,
                        EmailAttachment,
                        GetReceivedEmailAttachmentResult>(
                        ResendQueries.newGetReceivedEmailAttachmentStep(
                                        "GetReceivedEmailAttachment",
                                        GetReceivedEmailAttachmentInput.class,
                                        new StepAnnotations(
                                                "get-received-email-attachment",
                                                "Resend email",
                                                "Get received email attachment from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnEmailAttachment.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetReceivedEmailAttachment";
    }

    @Override
    public StepList<GetReceivedEmailAttachmentInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-received-email-attachment group-label:"Resend email"
    // dex:explanation text:"Return the EmailAttachment result."
    public static final class ReturnEmailAttachment
            implements Step<GetReceivedEmailAttachmentResult> {
        @Override
        public Class<GetReceivedEmailAttachmentResult> getInputType() {
            return GetReceivedEmailAttachmentResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetReceivedEmailAttachmentResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

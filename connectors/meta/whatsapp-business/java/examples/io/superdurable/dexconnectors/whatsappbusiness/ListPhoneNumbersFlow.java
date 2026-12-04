// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.whatsappbusiness.WhatsAppSteps.*;

/** List registered business phone numbers. */
public final class ListPhoneNumbersFlow implements Flow<ListPhoneNumbersInput> {
    private final QueryStep<
                    ListPhoneNumbersInput,
                    ListPhoneNumbersInput,
                    PhoneNumbersPage,
                    ListPhoneNumbersResult>
            query;
    private final ReturnPhoneNumbersPage complete = new ReturnPhoneNumbersPage();

    /** Bind the WhatsApp operation when the Worker registers this Flow. */
    public ListPhoneNumbersFlow(Query<ListPhoneNumbersInput, PhoneNumbersPage> operation) {
        query =
                new QueryStep<
                        ListPhoneNumbersInput,
                        ListPhoneNumbersInput,
                        PhoneNumbersPage,
                        ListPhoneNumbersResult>(
                        WhatsAppSteps.newListPhoneNumbersStep(
                                        "ListPhoneNumbers",
                                        ListPhoneNumbersInput.class,
                                        new StepAnnotations(
                                                "whatsapp-business",
                                                "WhatsApp",
                                                "List registered business phone numbers."),
                                        operation,
                                        new ConnectionRef("whatsapp-business", "whatsapp-business"),
                                        input -> input)
                                .branch("listed", ReturnPhoneNumbersPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaWhatsAppListPhoneNumbers";
    }

    @Override
    public StepList<ListPhoneNumbersInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:whatsapp-business group-label:"WhatsApp"
    // dex:explanation text:"Return the selected WhatsApp result."
    public static final class ReturnPhoneNumbersPage implements Step<ListPhoneNumbersResult> {
        @Override
        public Class<ListPhoneNumbersResult> getInputType() {
            return ListPhoneNumbersResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListPhoneNumbersResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.mailgun.GetEventsFlow.EventSelection;
import io.superdurable.dexconnectors.mailgun.MailgunSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one sending domain’s delivery events. */
public final class GetEventsFlow implements Flow<EventSelection> {
    /** Fields entered when starting this Mailgun Flow. */
    public static final class EventSelection {
        /** Sending domain name. */
        public String domain;

        /** Page size up to 300. Zero uses Mailgun’s default. */
        public long limit;
    }

    private final QueryStep<EventSelection, GetEventsInput, EventsOutput, GetEventsResult> query;
    private final ReturnEventsOutput complete = new ReturnEventsOutput();

    /** Bind the Mailgun operation when the Worker registers this Flow. */
    public GetEventsFlow(Query<GetEventsInput, EventsOutput> operation) {
        query =
                new QueryStep<EventSelection, GetEventsInput, EventsOutput, GetEventsResult>(
                        MailgunSteps.newGetEventsStep(
                                        "GetEvents",
                                        EventSelection.class,
                                        new StepAnnotations(
                                                "mailgun",
                                                "Mailgun",
                                                "Read one sending domain’s delivery events."),
                                        operation,
                                        new ConnectionRef("mailgun", "mailgun"),
                                        input -> new GetEventsInput(input.domain, input.limit))
                                .branch("listed", ReturnEventsOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaMailgunGetEvents";
    }

    @Override
    public StepList<EventSelection> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:mailgun group-label:"Mailgun"
    // dex:explanation text:"Return the selected Mailgun result."
    public static final class ReturnEventsOutput implements Step<GetEventsResult> {
        @Override
        public Class<GetEventsResult> getInputType() {
            return GetEventsResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetEventsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

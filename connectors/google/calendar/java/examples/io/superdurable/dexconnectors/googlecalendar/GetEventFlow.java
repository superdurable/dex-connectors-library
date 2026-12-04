// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import io.superdurable.dex.Context;
import io.superdurable.dex.Flow;
import io.superdurable.dex.PersistenceSchema;
import io.superdurable.dex.Step;
import io.superdurable.dex.StepDecision;
import io.superdurable.dex.StepList;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;
import java.util.Optional;

/** Read one Google Calendar event by ID. */
public final class GetEventFlow implements Flow<GetEventFlow.Request> {
    private final Query<GetEventInput, Event> operation;

    /** Bind the Google Calendar query when registering the Flow. */
    public GetEventFlow(Query<GetEventInput, Event> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleCalendarGetEvent";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new GetEventStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Calendar ID from Google Calendar or primary. */
        public String calendarId;
        /** Google Calendar event ID. */
        public String eventId;
        /** Optional IANA time zone. Blank uses the calendar zone. */
        private Optional<String> timeZone = Optional.empty();

        /** Return the timeZone if supplied. */
        public String getTimeZone() {
            return timeZone.orElse(null);
        }

        /** Restore the optional timeZone supplied at Flow start. */
        public void setTimeZone(String value) {
            timeZone = Optional.ofNullable(value);
        }
    }

    // dex:group group-id:google-calendar group-label:"Google Calendar"
    // dex:explanation text:"Read one Google Calendar event by ID."
    public static final class GetEventStep implements Step<Request> {
        private final Query<GetEventInput, Event> operation;

        GetEventStep(Query<GetEventInput, Event> operation) {
            this.operation = operation;
        }

        @Override
        public Class<Request> getInputType() {
            return Request.class;
        }

        @Override
        public StepOptions getStepOptions() {
            return CalendarExampleOperations.stepOptions(operation.definition().getStepDefaults());
        }

        @Override
        public StepDecision execute(Context context, Request input) {
            QueryResult<Event> result = CalendarExampleOperations.read(
                    context, operation, new GetEventInput(input.calendarId, input.eventId, input.getTimeZone()));
            if (!"found".equals(result.getBranch())) {
                return StepDecision.forceFail("Google Calendar getEvent selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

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
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationResult;
import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;

/** Patch the requested Google Calendar fields with an ETag precondition. */
public final class UpdateEventFlow implements Flow<UpdateEventFlow.Request> {
    private final Mutation<UpdateEventInput, UpdateEventOutput> operation;

    /** Bind the Google Calendar write when registering the Flow. */
    public UpdateEventFlow(Mutation<UpdateEventInput, UpdateEventOutput> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleCalendarUpdateEvent";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new UpdateEventStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Writable calendar ID or primary. */
        public String calendarId;

        /** Google Calendar event ID. */
        public String eventId;

        /** Replacement title when supplied. */
        private Optional<String> summary = Optional.empty();

        /** Return summary if supplied. */
        public String getSummary() {
            return summary.orElse(null);
        }

        /** Restore summary from Flow input. */
        public void setSummary(String value) {
            summary = Optional.ofNullable(value);
        }

        /** Optional replacement description. Empty clears it. */
        private Optional<String> description = Optional.empty();

        /** Return description if supplied. */
        public String getDescription() {
            return description.orElse(null);
        }

        /** Restore description from Flow input. */
        public void setDescription(String value) {
            description = Optional.ofNullable(value);
        }

        /** Inclusive start. Set with end. */
        private Optional<Boundary> start = Optional.empty();

        /** Return start if supplied. */
        public Boundary getStart() {
            return start.orElse(null);
        }

        /** Restore start from Flow input. */
        public void setStart(Boundary value) {
            start = Optional.ofNullable(value);
        }

        /** Exclusive end. Set with start. */
        private Optional<Boundary> end = Optional.empty();

        /** Return end if supplied. */
        public Boundary getEnd() {
            return end.orElse(null);
        }

        /** Restore end from Flow input. */
        public void setEnd(Boundary value) {
            end = Optional.ofNullable(value);
        }

        /** Guest list. Empty removes all guests in an update. */
        private Optional<List<Guest>> attendees = Optional.empty();

        /** Return attendees if supplied. */
        public List<Guest> getAttendees() {
            return attendees.orElse(null);
        }

        /** Restore attendees from Flow input. */
        public void setAttendees(List<Guest> value) {
            attendees = Optional.ofNullable(value);
        }

        /** Optional notification mode. Blank sends no updates. */
        private Optional<String> sendUpdates = Optional.empty();

        /** Return sendUpdates if supplied. */
        public String getSendUpdates() {
            return sendUpdates.orElse(null);
        }

        /** Restore sendUpdates from Flow input. */
        public void setSendUpdates(String value) {
            sendUpdates = Optional.ofNullable(value);
        }

        List<EventAttendeeInput> guests() {
            return attendees.map(values -> values.stream().map(Guest::toInput).collect(Collectors.toList())).orElse(null);
        }
    }

    /** One all-day date or timed event boundary. */
    public static final class Boundary {
        /** YYYY-MM-DD for an all-day boundary. */
        private Optional<String> date = Optional.empty();

        /** Return date if supplied. */
        public String getDate() {
            return date.orElse(null);
        }

        /** Restore date from Flow input. */
        public void setDate(String value) {
            date = Optional.ofNullable(value);
        }

        /** RFC 3339 timestamp with an explicit offset for a timed boundary. */
        private Optional<String> dateTime = Optional.empty();

        /** Return dateTime if supplied. */
        public String getDateTime() {
            return dateTime.orElse(null);
        }

        /** Restore dateTime from Flow input. */
        public void setDateTime(String value) {
            dateTime = Optional.ofNullable(value);
        }

        /** IANA time zone, required for a timed boundary. */
        private Optional<String> timeZone = Optional.empty();

        /** Return timeZone if supplied. */
        public String getTimeZone() {
            return timeZone.orElse(null);
        }

        /** Restore timeZone from Flow input. */
        public void setTimeZone(String value) {
            timeZone = Optional.ofNullable(value);
        }

        EventDateTime toInput() {
            return new EventDateTime(getDate(), getDateTime(), getTimeZone());
        }
    }

    /** Guest address and attendance preference. */
    public static final class Guest {
        /** Bare email address. */
        public String email;

        /** Whether attendance is optional. */
        private Optional<Boolean> isOptional = Optional.empty();

        /** Return isOptional if supplied. */
        public Boolean getIsOptional() {
            return isOptional.orElse(null);
        }

        /** Restore isOptional from Flow input. */
        public void setIsOptional(Boolean value) {
            isOptional = Optional.ofNullable(value);
        }

        EventAttendeeInput toInput() {
            return new EventAttendeeInput(email, isOptional.orElse(false));
        }
    }

    // dex:group group-id:google-calendar group-label:"Outlook Mail"
    // dex:explanation text:"Patch the requested Google Calendar fields with an ETag precondition."
    public static final class UpdateEventStep implements Step<Request> {
        private final Mutation<UpdateEventInput, UpdateEventOutput> operation;

        UpdateEventStep(Mutation<UpdateEventInput, UpdateEventOutput> operation) {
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
            MutationResult<UpdateEventOutput> result = CalendarExampleOperations.write(
                    context, operation, new UpdateEventInput(input.calendarId, input.eventId, input.getSummary(), input.getDescription(),
                            input.start.map(Boundary::toInput).orElse(null), input.end.map(Boundary::toInput).orElse(null),
                            input.guests(), input.getSendUpdates()));
            if (!"updated".equals(result.getBranch())) {
                return StepDecision.forceFail("Google Calendar writeMessage selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

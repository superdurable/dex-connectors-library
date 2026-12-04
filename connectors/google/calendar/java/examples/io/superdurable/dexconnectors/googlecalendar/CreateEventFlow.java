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

/** Create a Google Calendar event under a stable ID. */
public final class CreateEventFlow implements Flow<CreateEventFlow.Request> {
    private final Mutation<CreateEventInput, CreateEventOutput> operation;

    /** Bind the Google Calendar write when registering the Flow. */
    public CreateEventFlow(Mutation<CreateEventInput, CreateEventOutput> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleCalendarCreateEvent";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new CreateEventStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Writable calendar ID or primary. */
        public String calendarId;

        /** Blank derives the ID from the Call ID. */
        private Optional<String> eventId = Optional.empty();

        /** Return eventId if supplied. */
        public String getEventId() {
            return eventId.orElse(null);
        }

        /** Restore eventId from Flow input. */
        public void setEventId(String value) {
            eventId = Optional.ofNullable(value);
        }

        /** Event title. */
        public String summary;

        /** Event description. */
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
        public Boundary start;

        /** Exclusive end. Set with start. */
        public Boundary end;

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

        /** Whether to request a Google Meet conference. */
        private Optional<Boolean> requestConference = Optional.empty();

        /** Return requestConference if supplied. */
        public Boolean getRequestConference() {
            return requestConference.orElse(null);
        }

        /** Restore requestConference from Flow input. */
        public void setRequestConference(Boolean value) {
            requestConference = Optional.ofNullable(value);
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
    // dex:explanation text:"Create a Google Calendar event under a stable ID."
    public static final class CreateEventStep implements Step<Request> {
        private final Mutation<CreateEventInput, CreateEventOutput> operation;

        CreateEventStep(Mutation<CreateEventInput, CreateEventOutput> operation) {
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
            MutationResult<CreateEventOutput> result = CalendarExampleOperations.write(
                    context, operation, new CreateEventInput(input.calendarId, input.getEventId(), input.summary, input.getDescription(),
                            input.start == null ? null : input.start.toInput(), input.end == null ? null : input.end.toInput(),
                            input.guests(), input.requestConference.orElse(false), input.getSendUpdates()));
            if (!"created".equals(result.getBranch())) {
                return StepDecision.forceFail("Google Calendar writeMessage selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

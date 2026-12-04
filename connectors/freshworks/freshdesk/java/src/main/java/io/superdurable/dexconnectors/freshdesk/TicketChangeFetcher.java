// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import static io.superdurable.dexconnectors.freshdesk.TicketChangeCursor.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.pollingtrigger.TriggerCredentialCalls;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import io.superdurable.dexconnectors.sdk.trigger.TriggerContext;
import io.superdurable.dexconnectors.sdk.trigger.TriggerEvent;

import java.io.IOException;
import java.time.DateTimeException;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneOffset;
import java.time.ZonedDateTime;
import java.time.format.DateTimeFormatter;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

final class TicketChangeFetcher {
    private static final int PAGE_SIZE = 100;
    private static final int MAX_SEED_PAGES = 15;
    private final FreshdeskClient client;
    private final Call call;
    private final TicketChangedTriggerConfiguration configuration;

    TicketChangeFetcher(
            FreshdeskClient client,
            ConnectionRef connection,
            TicketChangedTriggerConfiguration configuration) {
        this.client = client;
        this.call =
                TriggerCredentialCalls.newTriggerCredentialCall(
                        connection,
                        GeneratedTriggerBindings.ticketChangedTriggerDefinition().getTrigger());
        this.configuration = configuration;
    }

    Page fetch(TriggerContext context, String token) throws IOException, InterruptedException {
        return token == null ? seed(context) : changes(context, TicketChangeCursor.decode(token));
    }

    private Page seed(TriggerContext context) throws IOException, InterruptedException {
        Instant baseline = Instant.now().truncatedTo(ChronoUnit.SECONDS);
        SeededWindow seeded = seedWindow(context, baseline);
        if (seeded.serverTime != null
                && Duration.between(baseline, seeded.serverTime)
                                .abs()
                                .compareTo(Duration.ofSeconds(2))
                        > 0) seeded = seedWindow(context, seeded.serverTime);
        return new Page(seeded.cursor.encode(), Collections.emptyList(), false);
    }

    private SeededWindow seedWindow(TriggerContext context, Instant baseline)
            throws IOException, InterruptedException {
        TicketChangeCursor cursor = new TicketChangeCursor();
        Instant highWater = baseline;
        Instant serverTime = null;
        Instant window = baseline.minusSeconds(OVERLAP_SECONDS);
        for (int page = 1; page <= MAX_SEED_PAGES; page++) {
            TicketList listed = list(context, window, page);
            if (page == 1) serverTime = listed.serverTime;
            for (TimedTicket row : listed.tickets) {
                highWater = later(highWater, row.updated);
                cursor.delivered.add(row.key());
            }
            if (!listed.more) break;
        }
        cursor.finish(highWater, steadyStart(highWater, null), null);
        return new SeededWindow(cursor, serverTime);
    }

    private Page changes(TriggerContext context, Position position)
            throws IOException, InterruptedException {
        TicketList listed = list(context, position.window, position.page);
        TicketChangeCursor next = new TicketChangeCursor();
        next.delivered.addAll(position.cursor.delivered);
        Set<String> delivered = new HashSet<>(next.delivered);
        Set<String> deliveredIds = new HashSet<>();
        for (String key : delivered) {
            int separator = key.indexOf('@');
            if (separator >= 0) deliveredIds.add(key.substring(0, separator));
        }
        Instant highWater = position.since;
        Instant creationFloor = highWater.minusSeconds(OVERLAP_SECONDS);
        if (position.window.isBefore(creationFloor)) creationFloor = position.window;
        List<TriggerEvent<TicketChangedEvent>> events = new ArrayList<>();
        for (TimedTicket row : listed.tickets) {
            String key = row.key();
            if (row.updated.isBefore(position.window) || !delivered.add(key)) continue;
            next.delivered.add(key);
            highWater = later(highWater, row.updated);
            TicketChangeKind kind =
                    !row.created.isBefore(creationFloor)
                                    && !deliveredIds.contains(Long.toString(row.ticket.id))
                            ? TicketChangeKind.CREATED
                            : TicketChangeKind.UPDATED;
            if (configuration.delivers(kind)) events.add(row.event(kind));
        }
        Instant floor = position.floor;
        Instant window = steadyStart(highWater, floor);
        boolean more = false;
        if (position.page >= LAST_PAGE && listed.tickets.size() == PAGE_SIZE) {
            more = true;
            floor = position.window.plusSeconds(1);
            window = steadyStart(highWater, floor);
        } else if (listed.more && !listed.tickets.isEmpty()) {
            more = true;
            Instant last = listed.tickets.get(listed.tickets.size() - 1).updated;
            if (last.isAfter(position.window)) {
                window = last;
                next.windowStart = seconds(last);
            } else {
                window = position.window;
                next.windowStart = seconds(window);
                next.page = position.page + 1;
            }
        } else if (listed.serverTime != null) {
            floor = later(floor, listed.serverTime.minusSeconds(OVERLAP_SECONDS + 12));
            window = steadyStart(highWater, floor);
        }
        next.finish(highWater, window, floor);
        return new Page(next.encode(), events, more);
    }

    private TicketList list(TriggerContext context, Instant since, int page)
            throws IOException, InterruptedException {
        client.pollQuota.await(context);
        FreshdeskClient.Session session;
        try {
            session = client.startSession(call);
        } catch (FreshdeskClient.SessionFailure unavailable) {
            throw new IOException("Freshdesk ticketChanged credentials are unavailable");
        }
        Map<String, List<String>> parameters = new LinkedHashMap<>();
        parameters.put("updated_since", Collections.singletonList(seconds(since)));
        parameters.put("order_by", Collections.singletonList("updated_at"));
        parameters.put("order_type", Collections.singletonList("asc"));
        parameters.put("per_page", Collections.singletonList(Integer.toString(PAGE_SIZE)));
        parameters.put("page", Collections.singletonList(Integer.toString(page)));
        String path = "/tickets?" + ProviderHttp.encodeQueryValues(parameters);
        FreshdeskClient.Exchange reply =
                client.exchange(session, "GET", path, null, session.deadline);
        if (!reply.successful()) {
            if (reply.kind() == FailureKind.RATE_LIMIT) throw new RateLimited(reply.retryDelay());
            if (reply.status == 400 && reply.kind() == FailureKind.VALIDATION)
                throw new InvalidCursor();
            throw new IOException("Freshdesk ticket list request failed");
        }
        List<TimedTicket> tickets = new ArrayList<>();
        try {
            JsonNode rows = reply.body;
            if (!rows.isNull() && (!rows.isArray() || rows.size() > PAGE_SIZE))
                throw new IllegalArgumentException();
            for (JsonNode row : rows)
                tickets.add(new TimedTicket(TicketRecords.ticket(row, 0, false)));
        } catch (IllegalArgumentException | DateTimeException malformed) {
            throw new IOException("Freshdesk returned an invalid ticket list");
        }
        Instant providerTime = serverDate(reply.headers.first("Date"));
        return new TicketList(tickets, reply.hasNextPage(), providerTime);
    }

    private static Instant serverDate(String date) {
        if (date != null) {
            try {
                return ZonedDateTime.parse(date, DateTimeFormatter.RFC_1123_DATE_TIME).toInstant();
            } catch (DateTimeException invalid) {
                // An invalid Date header leaves the local clock as the fallback.
            }
        }
        return null;
    }

    static final class Page {
        final String token;
        final List<TriggerEvent<TicketChangedEvent>> events;
        final boolean hasMore;

        Page(String token, List<TriggerEvent<TicketChangedEvent>> events, boolean hasMore) {
            this.token = token;
            this.events = events;
            this.hasMore = hasMore;
        }
    }

    static final class InvalidCursor extends IOException {
        private static final long serialVersionUID = 1L;
    }

    static final class RateLimited extends IOException {
        private static final long serialVersionUID = 1L;
        final Duration retryAfter;

        RateLimited(Duration retryAfter) {
            this.retryAfter = retryAfter;
        }
    }

    private static final class SeededWindow {
        final TicketChangeCursor cursor;
        final Instant serverTime;

        SeededWindow(TicketChangeCursor cursor, Instant serverTime) {
            this.cursor = cursor;
            this.serverTime = serverTime;
        }
    }

    private static final class TicketList {
        final List<TimedTicket> tickets;
        final boolean more;
        final Instant serverTime;

        TicketList(List<TimedTicket> tickets, boolean more, Instant serverTime) {
            this.tickets = tickets;
            this.more = more;
            this.serverTime = serverTime;
        }
    }

    private static final class TimedTicket {
        final Ticket ticket;
        final Instant created;
        final Instant updated;

        TimedTicket(Ticket ticket) {
            this.ticket = ticket;
            created = TicketRecords.parseTime(ticket.createdAt);
            updated = TicketRecords.parseTime(ticket.updatedAt);
        }

        String key() {
            return ticket.id + "@" + updated.getEpochSecond();
        }

        TriggerEvent<TicketChangedEvent> event(TicketChangeKind kind) {
            return new TriggerEvent<>(
                    "freshdesk-ticket-" + ticket.id + "-" + updated.getEpochSecond(),
                    updated.atOffset(ZoneOffset.UTC),
                    new TicketChangedEvent(kind, ticket));
        }
    }
}

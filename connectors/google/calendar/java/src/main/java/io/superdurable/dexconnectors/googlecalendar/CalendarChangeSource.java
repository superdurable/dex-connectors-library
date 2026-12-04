// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.trigger.*;

import java.io.IOException;
import java.time.Duration;
import java.util.Collections;
import java.util.concurrent.Callable;
import java.util.concurrent.ThreadLocalRandom;

final class CalendarChangeSource implements TriggerSource<EventChangedEvent> {
    private final CalendarSyncFetcher fetcher;
    private final PollCursorStore cursor;
    private final Duration interval;
    private final CalendarPollQuota quota;
    private final boolean durable;

    CalendarChangeSource(
            CalendarSyncFetcher fetcher,
            PollCursorStore cursor,
            Duration interval,
            CalendarPollQuota quota,
            boolean durable) {
        this.fetcher = fetcher;
        this.cursor = cursor;
        this.interval = interval;
        this.quota = quota;
        this.durable = durable;
    }

    @Override
    public void run(TriggerContext context, TriggerTarget<EventChangedEvent> target)
            throws Exception {
        Duration delay =
                Duration.ofNanos(
                        (long)
                                (interval.toNanos()
                                        * ThreadLocalRandom.current().nextDouble(0, 0.1)));
        int failures = 0;
        int pages = 0;
        while (true) {
            TriggerDelivery.waitForTriggerDelay(context.getCancellation(), delay);
            try {
                boolean more = pollPage(context, target);
                failures = 0;
                quota.recordSuccess();
                delay = more ? Duration.ZERO : CalendarPollQuota.jitter(interval);
                if (!more || ++pages >= 10) {
                    pages = 0;
                    Thread.yield();
                }
            } catch (CalendarSyncFetcher.RateLimited limited) {
                delay = quota.rateLimited(limited.retryAfter, interval);
                pages = 0;
                warn(context, "Google Calendar rate limited the connection");
            } catch (PollCursorDocumentInvalidException | PollCursorTooLargeException invalid) {
                throw invalid;
            } catch (IOException unavailable) {
                failures = Math.min(32, failures + 1);
                delay = CalendarPollQuota.jitter(CalendarPollQuota.backoff(interval, failures));
                pages = 0;
                warn(context, "Google Calendar event poll failed; retrying");
            }
        }
    }

    boolean pollPage(TriggerContext context, TriggerTarget<EventChangedEvent> target)
            throws Exception {
        PollCursorStore.PollCursorRecord record = cursor.readPollCursor();
        PollCursorState previous = record.getState();
        boolean seed = previous == null;
        CalendarSyncFetcher.Page page;
        try {
            page = fetcher.fetch(context, previous);
        } catch (CalendarSyncFetcher.InvalidCursor expired) {
            warn(context, "Google Calendar sync cursor invalid; reseeding");
            seed = true;
            page = fetcher.fetch(context, null);
        }
        context.getCancellation().throwIfCancelled();
        if (!seed && page.events.isEmpty() && previous.getToken().equals(page.token)
                && previous.getSnapshot() == null)
            return page.hasMore;
        long now = System.currentTimeMillis();
        boolean reset = seed && previous != null;
        long commit = previous == null ? 1 : Math.addExact(previous.getCommitCount(), 1);
        PollCursorState state =
                PollCursorState.newBuilder()
                        .token(page.token)
                        .seededAtUnixMs(seed ? now : previous.getSeededAtUnixMs())
                        .committedAtUnixMs(now)
                        .commitCount(commit)
                        .resetCount(
                                previous == null
                                        ? 0
                                        : Math.addExact(previous.getResetCount(), reset ? 1 : 0))
                        .lastResetAtUnixMs(
                                reset
                                        ? Long.valueOf(now)
                                        : previous == null ? null : previous.getLastResetAtUnixMs())
                        .build();
        for (TriggerEvent<EventChangedEvent> event : page.events) {
            if (durable) {
                retryStorage(
                        context,
                        () -> {
                            TriggerDelivery.prepareTriggerDelivery(context, target, event);
                            return null;
                        });
            } else {
                TriggerDelivery.deliverTrigger(context, target, event, null);
            }
        }
        boolean committed =
                retryStorage(
                        context,
                        () -> {
                            try {
                                cursor.replacePollCursor(record.getRevision(), state);
                                return true;
                            } catch (ObjectConflictException conflict) {
                                return false;
                            }
                        });
        if (durable) {
            for (TriggerEvent<EventChangedEvent> event : page.events)
                TriggerDelivery.deliverTrigger(context, target, event, null);
        }
        return committed && page.hasMore;
    }

    private <T> T retryStorage(TriggerContext context, Callable<T> operation) throws Exception {
        int failures = 0;
        while (true) {
            context.getCancellation().throwIfCancelled();
            try {
                return operation.call();
            } catch (PollCursorDocumentInvalidException | PollCursorTooLargeException invalid) {
                throw invalid;
            } catch (IOException transientError) {
                failures = Math.min(32, failures + 1);
                warn(context, "Google Calendar Trigger storage unavailable; retrying");
                TriggerDelivery.waitForTriggerDelay(
                        context.getCancellation(), CalendarPollQuota.backoff(interval, failures));
            }
        }
    }

    private static void warn(TriggerContext context, String message) {
        TriggerDelivery.logTriggerRecord(
                null, context, TriggerLogLevel.WARN, message, Collections.emptyMap());
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.trigger.*;

import java.io.IOException;
import java.time.Duration;
import java.util.Collections;
import java.util.concurrent.Callable;
import java.util.concurrent.ThreadLocalRandom;

final class TaskChangeSource implements TriggerSource<TaskChangedEvent> {
    private final TaskEventFetcher fetcher;
    private final PollCursorStore cursor;
    private final Duration interval;
    private final AsanaPollQuota quota;
    private final boolean durable;

    TaskChangeSource(
            TaskEventFetcher fetcher,
            PollCursorStore cursor,
            Duration interval,
            AsanaPollQuota quota,
            boolean durable) {
        this.fetcher = fetcher;
        this.cursor = cursor;
        this.interval = interval;
        this.quota = quota;
        this.durable = durable;
    }

    @Override
    public void run(TriggerContext context, TriggerTarget<TaskChangedEvent> target)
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
                quota.succeeded();
                failures = 0;
                delay = more ? Duration.ZERO : AsanaPollQuota.jitter(interval);
                if (!more || ++pages >= 10) {
                    pages = 0;
                    Thread.yield();
                }
            } catch (TaskEventFetcher.RateLimited limited) {
                delay = quota.rateLimited(limited.retryAfter, interval);
                pages = 0;
                warn(context, "Asana rate limited the connection");
            } catch (IOException unavailable) {
                failures = Math.min(32, failures + 1);
                delay = AsanaPollQuota.jitter(AsanaPollQuota.backoff(interval, failures));
                pages = 0;
                warn(context, "Asana task poll failed; retrying");
            }
        }
    }

    private boolean pollPage(TriggerContext context, TriggerTarget<TaskChangedEvent> target)
            throws Exception {
        PollCursorStore.PollCursorRecord record = cursor.readPollCursor();
        PollCursorState previous = record.getState();
        boolean seed = previous == null;
        TaskEventFetcher.Page page;
        quota.await(context);
        try {
            page = fetcher.fetch(seed ? null : previous.getToken());
        } catch (TaskEventFetcher.InvalidCursor expired) {
            warn(context, "Asana sync token invalid; reseeding");
            quota.await(context);
            seed = true;
            page = fetcher.fetch(null);
        }
        context.getCancellation().throwIfCancelled();
        if (!seed && page.events.isEmpty() && previous.getToken().equals(page.token))
            return page.hasMore;
        long now = System.currentTimeMillis();
        boolean reset = seed && previous != null;
        PollCursorState state =
                PollCursorState.newBuilder()
                        .token(page.token)
                        .seededAtUnixMs(seed ? now : previous.getSeededAtUnixMs())
                        .committedAtUnixMs(now)
                        .commitCount(
                                previous == null ? 1 : Math.addExact(previous.getCommitCount(), 1))
                        .resetCount(
                                previous == null
                                        ? 0
                                        : Math.addExact(previous.getResetCount(), reset ? 1 : 0))
                        .lastResetAtUnixMs(
                                reset
                                        ? Long.valueOf(now)
                                        : previous == null ? null : previous.getLastResetAtUnixMs())
                        .build();
        for (TriggerEvent<TaskChangedEvent> event : page.events) {
            retryStorage(
                    context,
                    () -> {
                        TriggerDelivery.prepareTriggerDelivery(context, target, event);
                        return null;
                    });
            if (!durable) TriggerDelivery.deliverTrigger(context, target, event, null);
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
            for (TriggerEvent<TaskChangedEvent> event : page.events)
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
            } catch (IOException transientError) {
                failures = Math.min(32, failures + 1);
                warn(context, "Asana Trigger storage unavailable; retrying");
                TriggerDelivery.waitForTriggerDelay(
                        context.getCancellation(), AsanaPollQuota.backoff(interval, failures));
            }
        }
    }

    private static void warn(TriggerContext context, String message) {
        TriggerDelivery.logTriggerRecord(
                null, context, TriggerLogLevel.WARN, message, Collections.emptyMap());
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.trigger.*;

import java.io.IOException;
import java.time.Duration;
import java.util.Collections;
import java.util.concurrent.Callable;
import java.util.concurrent.ThreadLocalRandom;

final class IssueChangeSource implements TriggerSource<IssueChangedEvent> {
    private final IssueChangeFetcher fetcher;
    private final PollCursorStore cursor;
    private final Duration interval;
    private final JiraPollQuota quota;
    private final boolean durable;

    IssueChangeSource(
            IssueChangeFetcher fetcher,
            PollCursorStore cursor,
            Duration interval,
            JiraPollQuota quota,
            boolean durable) {
        this.fetcher = fetcher;
        this.cursor = cursor;
        this.interval = interval;
        this.quota = quota;
        this.durable = durable;
    }

    @Override
    public void run(TriggerContext context, TriggerTarget<IssueChangedEvent> target)
            throws Exception {
        Duration delay =
                Duration.ofNanos(
                        (long)
                                (interval.toNanos()
                                        * ThreadLocalRandom.current().nextDouble(0, 0.1)));
        int failures = 0;
        int quotaFailures = 0;
        int pages = 0;
        while (true) {
            TriggerDelivery.waitForTriggerDelay(context.getCancellation(), delay);
            try {
                boolean more = pollPage(context, target);
                failures = 0;
                quotaFailures = 0;
                delay = more ? Duration.ZERO : JiraPollQuota.jitter(interval);
                if (!more || ++pages >= 10) {
                    pages = 0;
                    Thread.yield();
                }
            } catch (IssueChangeFetcher.RateLimited limited) {
                quotaFailures = Math.min(32, quotaFailures + 1);
                Duration pause = limited.retryAfter.isZero()
                        ? JiraPollQuota.jitter(JiraPollQuota.backoff(interval, quotaFailures))
                        : limited.retryAfter.compareTo(interval) < 0 ? interval : limited.retryAfter;
                delay = quota.rateLimited(pause);
                pages = 0;
                warn(context, "Jira rate limited the connection");
            } catch (IOException unavailable) {
                failures = Math.min(32, failures + 1);
                delay = JiraPollQuota.jitter(JiraPollQuota.backoff(interval, failures));
                pages = 0;
                warn(context, "Jira issue poll failed; retrying");
            }
        }
    }

    boolean pollPage(TriggerContext context, TriggerTarget<IssueChangedEvent> target)
            throws Exception {
        PollCursorStore.PollCursorRecord record = cursor.readPollCursor();
        PollCursorState previous = record.getState();
        boolean seed = previous == null;
        IssueChangeFetcher.Page page;
        try {
            page = fetcher.fetch(context, previous);
        } catch (IssueChangeFetcher.InvalidCursor expired) {
            warn(context, "Jira change cursor invalid; reseeding");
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
        for (TriggerEvent<IssueChangedEvent> event : page.events) {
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
            for (TriggerEvent<IssueChangedEvent> event : page.events)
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
                warn(context, "Jira Trigger storage unavailable; retrying");
                TriggerDelivery.waitForTriggerDelay(
                        context.getCancellation(), JiraPollQuota.backoff(interval, failures));
            }
        }
    }

    private static void warn(TriggerContext context, String message) {
        TriggerDelivery.logTriggerRecord(
                null, context, TriggerLogLevel.WARN, message, Collections.emptyMap());
    }
}

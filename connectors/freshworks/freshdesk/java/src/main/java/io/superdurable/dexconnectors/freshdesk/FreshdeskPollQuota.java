// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import io.superdurable.dexconnectors.sdk.trigger.*;

import java.time.Duration;
import java.util.concurrent.ThreadLocalRandom;

final class FreshdeskPollQuota {
    private long startedAt;
    private long pauseNanos;
    private int consecutiveLimits;

    void await(TriggerContext context) throws InterruptedException {
        while (true) {
            context.getCancellation().throwIfCancelled();
            long remaining;
            synchronized (this) {
                remaining = remainingNanos(System.nanoTime());
            }
            if (remaining == 0) return;
            TriggerDelivery.waitForTriggerDelay(
                    context.getCancellation(), Duration.ofNanos(remaining));
        }
    }

    synchronized void succeeded() {
        consecutiveLimits = 0;
    }

    synchronized Duration rateLimited(Duration retryAfter, Duration interval) {
        consecutiveLimits = Math.min(32, consecutiveLimits + 1);
        long pause =
                retryAfter.isZero()
                        ? jitter(backoff(interval, consecutiveLimits)).toNanos()
                        : Math.max(interval.toNanos(), retryAfter.toNanos());
        long now = System.nanoTime();
        pauseNanos = Math.max(pause, remainingNanos(now));
        startedAt = now;
        return Duration.ofNanos(pauseNanos);
    }

    private long remainingNanos(long now) {
        if (pauseNanos == 0) return 0;
        long elapsed = now - startedAt;
        return elapsed < 0 || elapsed >= pauseNanos ? 0 : pauseNanos - elapsed;
    }

    static Duration backoff(Duration interval, int failures) {
        long nanos = interval.toNanos();
        long maximum = Math.max(nanos, Duration.ofMinutes(5).toNanos());
        for (int i = 1; i < failures && nanos < maximum; i++) {
            nanos = nanos > maximum / 2 ? maximum : nanos * 2;
        }
        return Duration.ofNanos(nanos);
    }

    static Duration jitter(Duration delay) {
        return Duration.ofNanos(
                (long) (delay.toNanos() * ThreadLocalRandom.current().nextDouble(0.9, 1.1)));
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.trigger.*;
import java.io.IOException;
import java.time.Duration;
import java.util.Collections;
import java.util.concurrent.Callable;
import java.util.concurrent.ThreadLocalRandom;

final class ProfileChangeSource implements TriggerSource<ProfileChangedEvent> {
  private final ProfileFetcher fetcher;
  private final PollCursorStore cursor;
  private final Duration interval;
  private final ProfilePollQuota quota;
  private final boolean durable;

  ProfileChangeSource(
      ProfileFetcher fetcher,
      PollCursorStore cursor,
      Duration interval,
      ProfilePollQuota quota,
      boolean durable) {
    this.fetcher = fetcher;
    this.cursor = cursor;
    this.interval = interval;
    this.quota = quota;
    this.durable = durable;
  }

  @Override
  public void run(TriggerContext context, TriggerTarget<ProfileChangedEvent> target)
      throws Exception {
    Duration delay =
        Duration.ofNanos(
            (long) (interval.toNanos() * ThreadLocalRandom.current().nextDouble(0, 0.1)));
    int failures = 0;

    while (true) {
      TriggerDelivery.waitForTriggerDelay(context.getCancellation(), delay);
      try {
        pollOnce(context, target);
        quota.succeeded();
        failures = 0;
        delay = ProfilePollQuota.jitter(interval);
      } catch (ProfileFetcher.RateLimited limited) {
        delay = quota.rateLimited(limited.retryAfter, interval);

        warn(context, "LinkedIn rate limited the connection");
      } catch (IOException unavailable) {
        failures = Math.min(32, failures + 1);
        delay = ProfilePollQuota.jitter(ProfilePollQuota.backoff(interval, failures));

        warn(context, "LinkedIn profile poll failed; retrying");
      }
    }
  }

  private void pollOnce(TriggerContext context, TriggerTarget<ProfileChangedEvent> target)
      throws Exception {
    PollCursorStore.PollCursorRecord record = cursor.readPollCursor();
    PollCursorState previous = record.getState();
    boolean seed = previous == null;
    ProfileCursor.Observation page;
    quota.await(context);
    try {
      page = fetcher.fetch(seed ? null : previous.getToken());
    } catch (ProfileCursor.InvalidCursor expired) {
      warn(context, "LinkedIn profile cursor invalid; reseeding");
      quota.await(context);
      seed = true;
      page = fetcher.fetch(null);
    }
    context.getCancellation().throwIfCancelled();
    if (!seed && page.event == null && previous.getToken().equals(page.cursor.token())) return;
    long now = System.currentTimeMillis();
    boolean reset = seed && previous != null;
    PollCursorState state =
        PollCursorState.newBuilder()
            .token(page.cursor.token())
            .seededAtUnixMs(seed ? now : previous.getSeededAtUnixMs())
            .committedAtUnixMs(now)
            .commitCount(previous == null ? 1 : Math.addExact(previous.getCommitCount(), 1))
            .resetCount(
                previous == null ? 0 : Math.addExact(previous.getResetCount(), reset ? 1 : 0))
            .lastResetAtUnixMs(
                reset
                    ? Long.valueOf(now)
                    : previous == null ? null : previous.getLastResetAtUnixMs())
            .build();
    final TriggerEvent<ProfileChangedEvent> event = page.event;
    if (event != null) {
      retryStorage(
          context,
          () -> {
            TriggerDelivery.prepareTriggerDelivery(context, target, event);
            return null;
          });
      if (!durable) TriggerDelivery.deliverTrigger(context, target, event, null);
    }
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
    if (durable && event != null) {
      TriggerDelivery.deliverTrigger(context, target, event, null);
    }
  }

  private <T> T retryStorage(TriggerContext context, Callable<T> operation) throws Exception {
    int failures = 0;
    while (true) {
      context.getCancellation().throwIfCancelled();
      try {
        return operation.call();
      } catch (IOException transientError) {
        failures = Math.min(32, failures + 1);
        warn(context, "LinkedIn Trigger storage unavailable; retrying");
        TriggerDelivery.waitForTriggerDelay(
            context.getCancellation(), ProfilePollQuota.backoff(interval, failures));
      }
    }
  }

  private static void warn(TriggerContext context, String message) {
    TriggerDelivery.logTriggerRecord(
        null, context, TriggerLogLevel.WARN, message, Collections.emptyMap());
  }
}

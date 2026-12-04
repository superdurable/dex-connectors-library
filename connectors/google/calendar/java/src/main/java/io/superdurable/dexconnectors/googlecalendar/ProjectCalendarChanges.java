// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import io.superdurable.dexconnectors.calendar.GeneratedTriggerBindings;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.trigger.*;

import java.io.IOException;
import java.util.*;
import java.util.concurrent.*;

/** Runs Google Calendar eventChanged bindings against a named connection. */
public final class ProjectCalendarChanges {
    private final List<TriggerRunner> bindings;

    private ProjectCalendarChanges(List<TriggerRunner> bindings) {
        this.bindings = bindings;
    }

    /**
     * Create one runner with an in-memory cursor. Each fresh runner silently seeds the current
     * position. The client resolves its credential on every poll.
     *
     * @param client configured Google Calendar client
     * @param connectionName application connection used to resolve the credential
     * @param bindingName stable application binding name
     * @param configuration calendar picker values, with a blank ID selecting the primary calendar
     * @param target application destination for each change
     * @return runner using this client's poll interval, 30 seconds by default
     */
    public static TriggerRunner newEventChangedTrigger(
            CalendarClient client,
            String connectionName,
            String bindingName,
            EventChangedTriggerConfiguration configuration,
            TriggerTarget<EventChangedEvent> target) {
        PollCursorStore cursor =
                new PollCursorStore(
                        new InMemoryObjectStore(),
                        new Scope("memory", "live"),
                        new PollCursorKey(CalendarClient.CONNECTOR, connectionName, "eventChanged", bindingName));
        return bind(client, connectionName, bindingName, configuration, cursor, target);
    }

    /**
     * Open the project cursor, durable inbox and saved calendar selection for one binding. A restarted
     * runner replays pending deliveries before polling Google Calendar.
     *
     * @param project loaded project snapshot and its storage
     * @param connectionName application Google Calendar connection name
     * @param bindingName name saved by the project's eventChanged configuration
     * @param target application destination for each change
     * @return runner for the named binding
     * @throws IOException if the named binding cannot be loaded
     */
    public static TriggerRunner newProjectEventChangedTrigger(
            LoadedProject project,
            String connectionName,
            String bindingName,
            TriggerTarget<EventChangedEvent> target)
            throws IOException {
        return projectBinding(
                project,
                CalendarClient.fromProject(project, connectionName),
                connectionName,
                bindingName,
                target);
    }

    /**
     * Open several project bindings with separate cursors and one connection-wide provider rate
     * limit.
     *
     * @param project loaded project snapshot and its storage
     * @param connectionName application Google Calendar connection name
     * @param routes binding names and their delivery targets, with at least one entry
     * @return group that polls the bindings concurrently
     * @throws IOException if any named binding cannot be loaded
     */
    public static ProjectCalendarChanges newProjectEventChangedTriggerRunner(
            LoadedProject project,
            String connectionName,
            Map<String, TriggerTarget<EventChangedEvent>> routes)
            throws IOException {
        if (routes.isEmpty())
            throw new IllegalArgumentException("At least one Google Calendar binding is required");
        CalendarClient client = CalendarClient.fromProject(project, connectionName);
        List<TriggerRunner> bindings = new ArrayList<>();
        for (Map.Entry<String, TriggerTarget<EventChangedEvent>> entry : routes.entrySet())
            bindings.add(
                    projectBinding(
                            project, client, connectionName, entry.getKey(), entry.getValue()));
        return new ProjectCalendarChanges(bindings);
    }

    static TriggerRunner projectBinding(
            LoadedProject project,
            CalendarClient client,
            String connectionName,
            String bindingName,
            TriggerTarget<EventChangedEvent> target)
            throws IOException {
        TriggerInboxKey inboxKey =
                new TriggerInboxKey(CalendarClient.CONNECTOR, connectionName, "eventChanged", bindingName);
        EventChangedTriggerConfiguration configuration;
        try {
            configuration = TriggerEventCodec.decodeTriggerConfiguration(
                    project.getConfiguration(), inboxKey, EventChangedTriggerConfiguration.class);
        } catch (ObjectNotFoundException unsaved) {
            configuration = new EventChangedTriggerConfiguration("", "");
        }
        PollCursorStore cursor =
                project.pollCursorStore(
                        new PollCursorKey(CalendarClient.CONNECTOR, connectionName, "eventChanged", bindingName));
        DurableTriggerTarget<EventChangedEvent> durable =
                new DurableTriggerTarget<>(
                        project.triggerInbox(inboxKey),
                        target,
                        (text, bytes) -> CalendarClient.JSON.readValue(bytes, EventChangedEvent.class),
                        null,
                        null);
        return bind(client, connectionName, bindingName, configuration, cursor, durable);
    }

    private static TriggerRunner bind(
            CalendarClient client,
            String connectionName,
            String bindingName,
            EventChangedTriggerConfiguration configuration,
            PollCursorStore cursor,
            TriggerTarget<EventChangedEvent> target) {
        TriggerDefinition definition = GeneratedTriggerBindings.eventChangedTriggerDefinition();
        ConnectionRef connection = new ConnectionRef(CalendarClient.PROVIDER, connectionName);
        CalendarSyncFetcher fetcher =
                new CalendarSyncFetcher(client, connection, Objects.requireNonNull(configuration));
        CalendarChangeSource source =
                new CalendarChangeSource(
                        fetcher,
                        cursor,
                        client.pollInterval,
                        client.pollQuota,
                        TriggerDelivery.hasDurableTriggerInbox(target));
        return Triggers.newTrigger(
                new TriggerConfig<>(
                        definition,
                        new TriggerBindingRef(connection, definition.getTrigger(), bindingName),
                        source,
                        target,
                        null));
    }

    /**
     * Run all bindings until cancellation or a terminal error. Wait for every polling thread before
     * returning.
     *
     * @param context cancellation and logging context shared by the bindings
     * @throws Exception when a binding terminates with an error
     */
    public void run(TriggerContext context) throws Exception {
        TriggerCancellation cancellation = new TriggerCancellation(context.getCancellation());
        TriggerContext shared = context.withCancellation(cancellation);
        ExecutorService workers = Executors.newFixedThreadPool(bindings.size());
        CompletionService<Void> completions = new ExecutorCompletionService<>(workers);
        try {
            for (TriggerRunner runner : bindings)
                completions.submit(
                        () -> {
                            runner.run(shared);
                            return null;
                        });
            completions.take().get();
        } catch (ExecutionException failed) {
            Throwable cause = failed.getCause();
            if (cause instanceof Exception) throw (Exception) cause;
            throw (Error) cause;
        } finally {
            cancellation.cancel();
            workers.shutdownNow();
            boolean interrupted = false;
            while (!workers.isTerminated()) {
                try {
                    workers.awaitTermination(1, TimeUnit.DAYS);
                } catch (InterruptedException cancelled) {
                    interrupted = true;
                }
            }
            if (interrupted) Thread.currentThread().interrupt();
        }
    }
}

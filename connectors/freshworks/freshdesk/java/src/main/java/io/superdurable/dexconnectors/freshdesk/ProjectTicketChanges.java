// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.trigger.*;

import java.io.IOException;
import java.util.*;
import java.util.concurrent.*;

/** Runs Freshdesk ticketChanged bindings against a named connection. */
public final class ProjectTicketChanges {
    private final List<TriggerRunner> bindings;

    private ProjectTicketChanges(List<TriggerRunner> bindings) {
        this.bindings = bindings;
    }

    /**
     * Create one runner with an in-memory cursor. Each fresh runner silently seeds the current
     * position. The client resolves its credential on every poll.
     *
     * @param client configured Freshdesk client
     * @param connectionName application connection used to resolve the credential
     * @param bindingName stable application binding name
     * @param configuration optional ticket change kinds
     * @param target application destination for each change
     * @return runner using this client's poll interval, 60 seconds by default
     */
    public static TriggerRunner newTicketChangedTrigger(
            FreshdeskClient client,
            String connectionName,
            String bindingName,
            TicketChangedTriggerConfiguration configuration,
            TriggerTarget<TicketChangedEvent> target) {
        PollCursorStore cursor =
                new PollCursorStore(
                        new InMemoryObjectStore(),
                        new Scope("memory", "live"),
                        new PollCursorKey(
                                "freshdesk", connectionName, "ticketChanged", bindingName));
        return bind(client, connectionName, bindingName, configuration, cursor, target);
    }

    /**
     * Open the project cursor, durable inbox and saved change filters for one binding. A restarted
     * runner replays pending deliveries before polling Freshdesk.
     *
     * @param project loaded project snapshot and its storage
     * @param connectionName application Freshdesk connection name
     * @param bindingName name saved by the project's ticketChanged configuration
     * @param target application destination for each change
     * @return runner for the named binding
     * @throws IOException if the named binding cannot be loaded
     */
    public static TriggerRunner newProjectTicketChangedTrigger(
            LoadedProject project,
            String connectionName,
            String bindingName,
            TriggerTarget<TicketChangedEvent> target)
            throws IOException {
        return projectBinding(
                project,
                FreshdeskClient.fromProject(project, connectionName),
                connectionName,
                bindingName,
                target);
    }

    /**
     * Open several project bindings with separate cursors and one connection-wide provider rate
     * limit.
     *
     * @param project loaded project snapshot and its storage
     * @param connectionName application Freshdesk connection name
     * @param routes binding names and their delivery targets, with at least one entry
     * @return group that polls the bindings concurrently
     * @throws IOException if any named binding cannot be loaded
     */
    public static ProjectTicketChanges newProjectTicketChangedTriggerRunner(
            LoadedProject project,
            String connectionName,
            Map<String, TriggerTarget<TicketChangedEvent>> routes)
            throws IOException {
        if (routes.isEmpty())
            throw new IllegalArgumentException("At least one Freshdesk binding is required");
        FreshdeskClient client = FreshdeskClient.fromProject(project, connectionName);
        List<TriggerRunner> bindings = new ArrayList<>();
        for (Map.Entry<String, TriggerTarget<TicketChangedEvent>> entry : routes.entrySet())
            bindings.add(
                    projectBinding(
                            project, client, connectionName, entry.getKey(), entry.getValue()));
        return new ProjectTicketChanges(bindings);
    }

    static TriggerRunner projectBinding(
            LoadedProject project,
            FreshdeskClient client,
            String connectionName,
            String bindingName,
            TriggerTarget<TicketChangedEvent> target)
            throws IOException {
        TriggerInboxKey inboxKey =
                new TriggerInboxKey("freshdesk", connectionName, "ticketChanged", bindingName);
        TicketChangedTriggerConfiguration configuration =
                TriggerEventCodec.decodeTriggerConfiguration(
                        project.getConfiguration(),
                        inboxKey,
                        TicketChangedTriggerConfiguration.class);
        PollCursorStore cursor =
                project.pollCursorStore(
                        new PollCursorKey(
                                "freshdesk", connectionName, "ticketChanged", bindingName));
        DurableTriggerTarget<TicketChangedEvent> durable =
                new DurableTriggerTarget<>(
                        project.triggerInbox(inboxKey),
                        target,
                        (text, bytes) ->
                                FreshdeskClient.JSON.readValue(bytes, TicketChangedEvent.class),
                        null,
                        null);
        return bind(client, connectionName, bindingName, configuration, cursor, durable);
    }

    private static TriggerRunner bind(
            FreshdeskClient client,
            String connectionName,
            String bindingName,
            TicketChangedTriggerConfiguration configuration,
            PollCursorStore cursor,
            TriggerTarget<TicketChangedEvent> target) {
        TriggerDefinition definition = GeneratedTriggerBindings.ticketChangedTriggerDefinition();
        ConnectionRef connection = new ConnectionRef("freshdesk", connectionName);
        TicketChangeFetcher fetcher =
                new TicketChangeFetcher(client, connection, Objects.requireNonNull(configuration));
        TicketChangeSource source =
                new TicketChangeSource(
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

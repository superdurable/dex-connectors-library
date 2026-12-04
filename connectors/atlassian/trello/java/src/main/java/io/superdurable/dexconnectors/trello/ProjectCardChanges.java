// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.trigger.*;

import java.io.IOException;
import java.util.*;
import java.util.concurrent.*;

/** Runs Trello cardChanged bindings against a named connection. */
public final class ProjectCardChanges {
    private final List<TriggerRunner> bindings;

    private ProjectCardChanges(List<TriggerRunner> bindings) {
        this.bindings = bindings;
    }

    /**
     * Create one runner with an in-memory cursor. Each fresh runner silently seeds the current
     * position. The client resolves its credential on every poll.
     *
     * @param client configured Trello client
     * @param connectionName application connection used to resolve the credential
     * @param bindingName stable application binding name
     * @param configuration watched board ID or short link
     * @param target application destination for each change
     * @return runner using this client's poll interval, 30 seconds by default
     */
    public static TriggerRunner newCardChangedTrigger(
            TrelloClient client,
            String connectionName,
            String bindingName,
            CardChangedTriggerConfiguration configuration,
            TriggerTarget<CardChangedEvent> target) {
        PollCursorStore cursor =
                new PollCursorStore(
                        new InMemoryObjectStore(),
                        new Scope("memory", "live"),
                        new PollCursorKey("trello", connectionName, "cardChanged", bindingName));
        return bind(client, connectionName, bindingName, configuration, cursor, target);
    }

    /**
     * Open the project cursor, durable inbox and saved board selection for one binding. A restarted
     * runner replays pending deliveries before polling Trello.
     *
     * @param project loaded project snapshot and its storage
     * @param connectionName application Trello connection name
     * @param bindingName name saved by the project's cardChanged configuration
     * @param target application destination for each change
     * @return runner for the named binding
     * @throws IOException if the named binding cannot be loaded
     */
    public static TriggerRunner newProjectCardChangedTrigger(
            LoadedProject project,
            String connectionName,
            String bindingName,
            TriggerTarget<CardChangedEvent> target)
            throws IOException {
        return projectBinding(
                project,
                TrelloClient.fromProject(project, connectionName),
                connectionName,
                bindingName,
                target);
    }

    /**
     * Open several project bindings with separate cursors and one connection-wide provider rate
     * limit.
     *
     * @param project loaded project snapshot and its storage
     * @param connectionName application Trello connection name
     * @param routes binding names and their delivery targets, with at least one entry
     * @return group that polls the bindings concurrently
     * @throws IOException if any named binding cannot be loaded
     */
    public static ProjectCardChanges newProjectCardChangedTriggerRunner(
            LoadedProject project,
            String connectionName,
            Map<String, TriggerTarget<CardChangedEvent>> routes)
            throws IOException {
        if (routes.isEmpty())
            throw new IllegalArgumentException("At least one Trello binding is required");
        TrelloClient client = TrelloClient.fromProject(project, connectionName);
        List<TriggerRunner> bindings = new ArrayList<>();
        for (Map.Entry<String, TriggerTarget<CardChangedEvent>> entry : routes.entrySet())
            bindings.add(
                    projectBinding(
                            project, client, connectionName, entry.getKey(), entry.getValue()));
        return new ProjectCardChanges(bindings);
    }

    static TriggerRunner projectBinding(
            LoadedProject project,
            TrelloClient client,
            String connectionName,
            String bindingName,
            TriggerTarget<CardChangedEvent> target)
            throws IOException {
        TriggerInboxKey inboxKey =
                new TriggerInboxKey("trello", connectionName, "cardChanged", bindingName);
        CardChangedTriggerConfiguration configuration =
                TriggerEventCodec.decodeTriggerConfiguration(
                        project.getConfiguration(),
                        inboxKey,
                        CardChangedTriggerConfiguration.class);
        PollCursorStore cursor =
                project.pollCursorStore(
                        new PollCursorKey("trello", connectionName, "cardChanged", bindingName));
        DurableTriggerTarget<CardChangedEvent> durable =
                new DurableTriggerTarget<>(
                        project.triggerInbox(inboxKey),
                        target,
                        (text, bytes) -> TrelloClient.JSON.readValue(bytes, CardChangedEvent.class),
                        null,
                        null);
        return bind(client, connectionName, bindingName, configuration, cursor, durable);
    }

    private static TriggerRunner bind(
            TrelloClient client,
            String connectionName,
            String bindingName,
            CardChangedTriggerConfiguration configuration,
            PollCursorStore cursor,
            TriggerTarget<CardChangedEvent> target) {
        TriggerDefinition definition = GeneratedTriggerBindings.cardChangedTriggerDefinition();
        ConnectionRef connection = new ConnectionRef("trello", connectionName);
        CardActionFetcher fetcher =
                new CardActionFetcher(client, connection, Objects.requireNonNull(configuration));
        CardChangeSource source =
                new CardChangeSource(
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

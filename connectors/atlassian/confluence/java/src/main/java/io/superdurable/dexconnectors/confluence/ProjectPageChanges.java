// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.trigger.*;

import java.io.IOException;
import java.util.*;
import java.util.concurrent.*;

/** Runs Confluence pageChanged bindings against a named connection. */
public final class ProjectPageChanges {
    private final List<TriggerRunner> bindings;

    private ProjectPageChanges(List<TriggerRunner> bindings) {
        this.bindings = bindings;
    }

    /**
     * Create one runner with an in-memory cursor. Each fresh runner silently seeds the current
     * position. The client resolves its credential on every poll.
     *
     * @param client configured Confluence client
     * @param connectionName application connection used to resolve the credential
     * @param bindingName stable application binding name
     * @param configuration optional watched space key
     * @param target application destination for each change
     * @return runner using this client's poll interval, one minute by default
     */
    public static TriggerRunner newPageChangedTrigger(
            ConfluenceClient client,
            String connectionName,
            String bindingName,
            PageChangedTriggerConfiguration configuration,
            TriggerTarget<PageChangedEvent> target) {
        PollCursorStore cursor =
                new PollCursorStore(
                        new InMemoryObjectStore(),
                        new Scope("memory", "live"),
                        new PollCursorKey("confluence", connectionName, "pageChanged", bindingName));
        return bind(client, connectionName, bindingName, configuration, cursor, target);
    }

    /**
     * Open the project cursor, durable inbox and saved space selection for one binding. A restarted
     * runner replays pending deliveries before polling Confluence.
     *
     * @param project loaded project snapshot and its storage
     * @param connectionName application Confluence connection name
     * @param bindingName name saved by the project's pageChanged configuration
     * @param target application destination for each change
     * @return runner for the named binding
     * @throws IOException if the named binding cannot be loaded
     */
    public static TriggerRunner newProjectPageChangedTrigger(
            LoadedProject project,
            String connectionName,
            String bindingName,
            TriggerTarget<PageChangedEvent> target)
            throws IOException {
        return projectBinding(
                project,
                ConfluenceClient.fromProject(project, connectionName),
                connectionName,
                bindingName,
                target);
    }

    /**
     * Open several project bindings with separate cursors and one connection-wide provider rate
     * limit.
     *
     * @param project loaded project snapshot and its storage
     * @param connectionName application Confluence connection name
     * @param routes binding names and their delivery targets, with at least one entry
     * @return group that polls the bindings concurrently
     * @throws IOException if any named binding cannot be loaded
     */
    public static ProjectPageChanges newProjectPageChangedTriggerRunner(
            LoadedProject project,
            String connectionName,
            Map<String, TriggerTarget<PageChangedEvent>> routes)
            throws IOException {
        if (routes.isEmpty())
            throw new IllegalArgumentException("At least one Confluence binding is required");
        ConfluenceClient client = ConfluenceClient.fromProject(project, connectionName);
        List<TriggerRunner> bindings = new ArrayList<>();
        for (Map.Entry<String, TriggerTarget<PageChangedEvent>> entry : routes.entrySet())
            bindings.add(
                    projectBinding(
                            project, client, connectionName, entry.getKey(), entry.getValue()));
        return new ProjectPageChanges(bindings);
    }

    static TriggerRunner projectBinding(
            LoadedProject project,
            ConfluenceClient client,
            String connectionName,
            String bindingName,
            TriggerTarget<PageChangedEvent> target)
            throws IOException {
        TriggerInboxKey inboxKey =
                new TriggerInboxKey("confluence", connectionName, "pageChanged", bindingName);
        PageChangedTriggerConfiguration configuration;
        try {
            configuration = TriggerEventCodec.decodeTriggerConfiguration(
                    project.getConfiguration(), inboxKey, PageChangedTriggerConfiguration.class);
        } catch (ObjectNotFoundException unsaved) {
            configuration = new PageChangedTriggerConfiguration("", "", "");
        }
        PollCursorStore cursor =
                project.pollCursorStore(
                        new PollCursorKey("confluence", connectionName, "pageChanged", bindingName));
        DurableTriggerTarget<PageChangedEvent> durable =
                new DurableTriggerTarget<>(
                        project.triggerInbox(inboxKey),
                        target,
                        (text, bytes) -> ConfluenceClient.JSON.readValue(bytes, PageChangedEvent.class),
                        null,
                        null);
        return bind(client, connectionName, bindingName, configuration, cursor, durable);
    }

    private static TriggerRunner bind(
            ConfluenceClient client,
            String connectionName,
            String bindingName,
            PageChangedTriggerConfiguration configuration,
            PollCursorStore cursor,
            TriggerTarget<PageChangedEvent> target) {
        TriggerDefinition definition = GeneratedTriggerBindings.pageChangedTriggerDefinition();
        ConnectionRef connection = new ConnectionRef("atlassian", connectionName);
        PageChangeFetcher fetcher =
                new PageChangeFetcher(client, connection, Objects.requireNonNull(configuration));
        PageChangeSource source =
                new PageChangeSource(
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

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.trigger.*;

import java.io.IOException;
import java.util.*;
import java.util.concurrent.*;

/** Runs Jira issueChanged bindings against a named connection. */
public final class ProjectIssueChanges {
    private final List<TriggerRunner> bindings;

    private ProjectIssueChanges(List<TriggerRunner> bindings) {
        this.bindings = bindings;
    }

    /**
     * Create one runner with an in-memory cursor. Each fresh runner silently seeds the current
     * position. The client resolves its credential on every poll.
     *
     * @param client configured Jira client
     * @param connectionName application connection used to resolve the credential
     * @param bindingName stable application binding name
     * @param configuration optional watched project ID or key
     * @param target application destination for each change
     * @return runner using this client's poll interval, 30 seconds by default
     */
    public static TriggerRunner newIssueChangedTrigger(
            JiraClient client,
            String connectionName,
            String bindingName,
            IssueChangedTriggerConfiguration configuration,
            TriggerTarget<IssueChangedEvent> target) {
        PollCursorStore cursor =
                new PollCursorStore(
                        new InMemoryObjectStore(),
                        new Scope("memory", "live"),
                        new PollCursorKey("jira", connectionName, "issueChanged", bindingName));
        return bind(client, connectionName, bindingName, configuration, cursor, target);
    }

    /**
     * Open the project cursor, durable inbox and saved project selection for one binding. A restarted
     * runner replays pending deliveries before polling Jira.
     *
     * @param project loaded project snapshot and its storage
     * @param connectionName application Jira connection name
     * @param bindingName name saved by the project's issueChanged configuration
     * @param target application destination for each change
     * @return runner for the named binding
     * @throws IOException if the named binding cannot be loaded
     */
    public static TriggerRunner newProjectIssueChangedTrigger(
            LoadedProject project,
            String connectionName,
            String bindingName,
            TriggerTarget<IssueChangedEvent> target)
            throws IOException {
        return projectBinding(
                project,
                JiraClient.fromProject(project, connectionName),
                connectionName,
                bindingName,
                target);
    }

    /**
     * Open several project bindings with separate cursors and one connection-wide provider rate
     * limit.
     *
     * @param project loaded project snapshot and its storage
     * @param connectionName application Jira connection name
     * @param routes binding names and their delivery targets, with at least one entry
     * @return group that polls the bindings concurrently
     * @throws IOException if any named binding cannot be loaded
     */
    public static ProjectIssueChanges newProjectIssueChangedTriggerRunner(
            LoadedProject project,
            String connectionName,
            Map<String, TriggerTarget<IssueChangedEvent>> routes)
            throws IOException {
        if (routes.isEmpty())
            throw new IllegalArgumentException("At least one Jira binding is required");
        JiraClient client = JiraClient.fromProject(project, connectionName);
        List<TriggerRunner> bindings = new ArrayList<>();
        for (Map.Entry<String, TriggerTarget<IssueChangedEvent>> entry : routes.entrySet())
            bindings.add(
                    projectBinding(
                            project, client, connectionName, entry.getKey(), entry.getValue()));
        return new ProjectIssueChanges(bindings);
    }

    static TriggerRunner projectBinding(
            LoadedProject project,
            JiraClient client,
            String connectionName,
            String bindingName,
            TriggerTarget<IssueChangedEvent> target)
            throws IOException {
        TriggerInboxKey inboxKey =
                new TriggerInboxKey("jira", connectionName, "issueChanged", bindingName);
        IssueChangedTriggerConfiguration configuration;
        try {
            configuration = TriggerEventCodec.decodeTriggerConfiguration(
                    project.getConfiguration(), inboxKey, IssueChangedTriggerConfiguration.class);
        } catch (ObjectNotFoundException unsaved) {
            configuration = new IssueChangedTriggerConfiguration("", "", "");
        }
        PollCursorStore cursor =
                project.pollCursorStore(
                        new PollCursorKey("jira", connectionName, "issueChanged", bindingName));
        DurableTriggerTarget<IssueChangedEvent> durable =
                new DurableTriggerTarget<>(
                        project.triggerInbox(inboxKey),
                        target,
                        (text, bytes) -> JiraClient.JSON.readValue(bytes, IssueChangedEvent.class),
                        null,
                        null);
        return bind(client, connectionName, bindingName, configuration, cursor, durable);
    }

    private static TriggerRunner bind(
            JiraClient client,
            String connectionName,
            String bindingName,
            IssueChangedTriggerConfiguration configuration,
            PollCursorStore cursor,
            TriggerTarget<IssueChangedEvent> target) {
        TriggerDefinition definition = GeneratedTriggerBindings.issueChangedTriggerDefinition();
        ConnectionRef connection = new ConnectionRef("atlassian", connectionName);
        IssueChangeFetcher fetcher =
                new IssueChangeFetcher(client, connection, Objects.requireNonNull(configuration));
        IssueChangeSource source =
                new IssueChangeSource(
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

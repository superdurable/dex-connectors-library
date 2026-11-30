// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;


import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.trigger.*;
import java.io.IOException;
import java.util.*;
import java.util.concurrent.*;

/** Runs Airtable recordChanged bindings against a named connection. */
public final class ProjectRecordChanges {
  private final List<TriggerRunner> bindings;

  private ProjectRecordChanges(List<TriggerRunner> bindings) {
    this.bindings = bindings;
  }

  /**
   * Create one runner with an in-memory cursor. Each fresh runner silently seeds the current
   * position. The client resolves its credential on every poll.
   *
   * @param client configured Airtable client
   * @param connectionName application connection used to resolve the credential
   * @param bindingName stable application binding name
   * @param configuration watched table, modification field and optional picker metadata
   * @param target application destination for each change
   * @return runner using this client's poll interval, 30 seconds by default
   */
  public static TriggerRunner newRecordChangedTrigger(
      AirtableClient client,
      String connectionName,
      String bindingName,
      RecordChangedTriggerConfiguration configuration,
      TriggerTarget<RecordChangedEvent> target) {
    PollCursorStore cursor =
        new PollCursorStore(
            new InMemoryObjectStore(),
            new Scope("memory", "live"),
            new PollCursorKey("airtable", connectionName, "recordChanged", bindingName));
    return bind(client, connectionName, bindingName, configuration, cursor, target);
  }

  /**
   * Open the project cursor, durable inbox and saved picker settings for one binding. A restarted
   * runner replays pending deliveries before polling Airtable.
   *
   * @param project loaded project snapshot and its storage
   * @param connectionName application Airtable connection name
   * @param bindingName name saved by the project's recordChanged configuration
   * @param target application destination for each change
   * @return runner for the named binding
   * @throws IOException if the named binding cannot be loaded
   */
  public static TriggerRunner newProjectRecordChangedTrigger(
      LoadedProject project,
      String connectionName,
      String bindingName,
      TriggerTarget<RecordChangedEvent> target)
      throws IOException {
    return projectBinding(
        project,
        AirtableClient.fromProject(project, connectionName),
        connectionName,
        bindingName,
        target);
  }

  /**
   * Open several project bindings with separate cursors and one connection-wide provider rate
   * limit.
   *
   * @param project loaded project snapshot and its storage
   * @param connectionName application Airtable connection name
   * @param routes binding names and their delivery targets, with at least one entry
   * @return group that polls the bindings concurrently
   * @throws IOException if any named binding cannot be loaded
   */
  public static ProjectRecordChanges newProjectRecordChangedTriggerRunner(
      LoadedProject project,
      String connectionName,
      Map<String, TriggerTarget<RecordChangedEvent>> routes)
      throws IOException {
    if (routes.isEmpty())
      throw new IllegalArgumentException("At least one Airtable binding is required");
    AirtableClient client = AirtableClient.fromProject(project, connectionName);
    List<TriggerRunner> bindings = new ArrayList<>();
    for (Map.Entry<String, TriggerTarget<RecordChangedEvent>> entry : routes.entrySet())
      bindings.add(
          projectBinding(project, client, connectionName, entry.getKey(), entry.getValue()));
    return new ProjectRecordChanges(bindings);
  }

  private static TriggerRunner projectBinding(
      LoadedProject project,
      AirtableClient client,
      String connectionName,
      String bindingName,
      TriggerTarget<RecordChangedEvent> target)
      throws IOException {
    TriggerInboxKey inboxKey =
        new TriggerInboxKey("airtable", connectionName, "recordChanged", bindingName);
    RecordChangedTriggerConfiguration configuration =
        TriggerEventCodec.decodeTriggerConfiguration(
            project.getConfiguration(), inboxKey, RecordChangedTriggerConfiguration.class);
    PollCursorStore cursor =
        project.pollCursorStore(
            new PollCursorKey("airtable", connectionName, "recordChanged", bindingName));
    DurableTriggerTarget<RecordChangedEvent> durable =
        new DurableTriggerTarget<>(
            project.triggerInbox(inboxKey),
            target,
            (text, bytes) -> AirtableClient.JSON.readValue(bytes, RecordChangedEvent.class),
            null,
            null);
    return bind(client, connectionName, bindingName, configuration, cursor, durable);
  }

  private static TriggerRunner bind(
      AirtableClient client,
      String connectionName,
      String bindingName,
      RecordChangedTriggerConfiguration configuration,
      PollCursorStore cursor,
      TriggerTarget<RecordChangedEvent> target) {
    TriggerDefinition definition = GeneratedTriggerBindings.recordChangedTriggerDefinition();
    ConnectionRef connection = new ConnectionRef("airtable", connectionName);
    RecordChangeFetcher fetcher =
        new RecordChangeFetcher(client, connection, Objects.requireNonNull(configuration));
    RecordChangeSource source =
        new RecordChangeSource(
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

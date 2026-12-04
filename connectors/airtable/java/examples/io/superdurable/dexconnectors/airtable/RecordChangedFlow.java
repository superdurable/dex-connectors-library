// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.trigger.*;
import java.nio.file.Path;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;

/** Start a Flow for each change delivered by the watched Airtable table. */
public final class RecordChangedFlow implements Flow<RecordChangedEvent> {
  private final ReturnChangedRecord record = new ReturnChangedRecord();

  @Override
  public String getFlowType() {
    return "JavaAirtableRecordChange";
  }

  @Override
  public StepList<RecordChangedEvent> getSteps() {
    return StepList.startStep(record);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  /** Base, table and field pickers exposed by the named binding in Dex Web. */
  public static TriggerBindingDefinition recordChangedBinding() {
    return GeneratedTriggerBindings.defineRecordChangedTriggerBinding(
        "airtable",
        "intake-record-changed",
        new ConnectorConfigurationUI(
            Arrays.asList(
                new ConnectorUIUnit(
                    "base",
                    "basePicker",
                    "Watched base",
                    "Select the base that holds the table to watch; Load bases lists the bases the"
                        + " personal access token can reach, and the picker stores the base ID and"
                        + " name. To enter the ID instead, copy the app followed by 14 letters and"
                        + " digits from the base's https://airtable.com/ address. It cannot be"
                        + " blank.",
                    true,
                    Arrays.asList(
                        new ConnectorUIBinding("baseId", "/baseId"),
                        new ConnectorUIBinding("baseName", "/baseName"))),
                new ConnectorUIUnit(
                    "table",
                    "tablePicker",
                    "Watched table",
                    "Select the table whose created and changed records start this Flow, after"
                        + " saving the base; the picker stores the table ID, which keeps working"
                        + " after a rename, and the table name. Records already in the table when"
                        + " the Worker first polls never start Flows. It cannot be blank.",
                    true,
                    Arrays.asList(
                        new ConnectorUIBinding("baseId", "/baseId"),
                        new ConnectorUIBinding("tableId", "/tableId"),
                        new ConnectorUIBinding("tableName", "/tableName"))),
                new ConnectorUIUnit(
                    "modified",
                    "lastModifiedTimeFieldPicker",
                    "Last modified time",
                    "Select the table's Last modified time field, after saving the table; the"
                        + " picker stores the field ID and name. If the table has none, add a field"
                        + " of type Last modified time with Include time turned on in Airtable. Its"
                        + " setting decides what counts as a change: all fields, or only the fields"
                        + " it watches, so a Status-only field starts a Flow only when Status"
                        + " changes. It cannot be blank.",
                    true,
                    Arrays.asList(
                        new ConnectorUIBinding("baseId", "/baseId"),
                        new ConnectorUIBinding("tableId", "/tableId"),
                        new ConnectorUIBinding("fieldId", "/fieldId"),
                        new ConnectorUIBinding("fieldName", "/fieldName"))))));
  }

  // dex:group group-id:change group-label:"Record change"
  // dex:explanation text:"Return the record change from the watched Airtable table."
  public static final class ReturnChangedRecord implements Step<RecordChangedEvent> {
    @Override
    public Class<RecordChangedEvent> getInputType() {
      return RecordChangedEvent.class;
    }

    @Override
    public StepDecision execute(Context context, RecordChangedEvent event) {
      return StepDecision.gracefulComplete(event);
    }
  }

  static void serve(LoadedProject project, TriggerContext context, Path cachePath)
      throws Exception {
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    RecordChangedFlow flow = new RecordChangedFlow();
    Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
    try (BlobCache cache = BlobCache.open(new BlobCacheConfig(cachePath.toString(), 16L << 20));
        Client client = new Client(registry, cache, new ClientOptions(address));
        Worker worker =
            new Worker(
                registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
      TriggerBindingDefinition binding = recordChangedBinding();
      TriggerTarget<RecordChangedEvent> target =
          DexTriggerTargets.newDexFlowTriggerTarget(
              client,
              flow,
              event -> true,
              event -> "airtable-record-change-" + event.getId(),
              TriggerEvent::getPayload,
              null);
      TriggerRunner trigger =
          ProjectRecordChanges.newProjectRecordChangedTrigger(
              project, binding.getConnectionName(), binding.getBindingName(), target);
      FutureTask<Void> serving =
          new FutureTask<>(
              () -> {
                try {
                  worker.start();
                  return null;
                } finally {
                  context.getCancellation().cancel();
                }
              });
      new Thread(serving, "airtable-record-change-worker").start();
      try {
        worker.waitPullRegistered(Duration.ofSeconds(15));
        trigger.run(context);
      } catch (TriggerDeliveryAbortedException cancelled) {
        if (!context.getCancellation().isCancelled()) throw cancelled;
      } finally {
        worker.stop();
        serving.get();
      }
    }
  }
}

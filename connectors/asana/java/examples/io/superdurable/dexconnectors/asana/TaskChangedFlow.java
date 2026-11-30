// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.trigger.*;

import java.nio.file.Path;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;

/** Start a Flow for each change delivered by the watched Asana project. */
public final class TaskChangedFlow implements Flow<TaskChangedEvent> {
    private final RecordTaskChange record = new RecordTaskChange();

    @Override
    public String getFlowType() {
        return "JavaAsanaTaskChange";
    }

    @Override
    public StepList<TaskChangedEvent> getSteps() {
        return StepList.startStep(record);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Project picker exposed by the named binding in Dex Web. */
    public static TriggerBindingDefinition taskChangedBinding() {
        return GeneratedTriggerBindings.defineTaskChangedTriggerBinding(
                "asana-task-watcher",
                "project-task-changes",
                new ConnectorConfigurationUI(
                        Collections.singletonList(
                                new ConnectorUIUnit(
                                        "watchedProject",
                                        "projectPicker",
                                        "Watched project",
                                        "Choose the workspace and project from the connected Asana"
                                            + " account. The picker saves their IDs and the project"
                                            + " name. A project is required. For manual entry, open"
                                            + " the project at https://app.asana.com and copy the"
                                            + " non-secret numeric gid after /project/ in its URL."
                                            + " On first start or after changing projects, the"
                                            + " Trigger records a baseline. Later task changes"
                                            + " start this Flow.",
                                        true,
                                        Arrays.asList(
                                                new ConnectorUIBinding(
                                                        "workspaceId", "/workspaceId"),
                                                new ConnectorUIBinding("projectId", "/projectId"),
                                                new ConnectorUIBinding(
                                                        "projectName", "/projectName"))))));
    }

    // dex:group group-id:change group-label:"Task change"
    // dex:explanation text:"Return the task change from the watched Asana project."
    public static final class RecordTaskChange implements Step<TaskChangedEvent> {
        @Override
        public Class<TaskChangedEvent> getInputType() {
            return TaskChangedEvent.class;
        }

        @Override
        public StepDecision execute(Context context, TaskChangedEvent event) {
            return StepDecision.gracefulComplete(event);
        }
    }

    static void serve(LoadedProject project, TriggerContext context, Path cachePath)
            throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        TaskChangedFlow flow = new TaskChangedFlow();
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(new BlobCacheConfig(cachePath.toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            TriggerBindingDefinition binding = taskChangedBinding();
            TriggerTarget<TaskChangedEvent> target =
                    DexTriggerTargets.newDexFlowTriggerTarget(
                            client,
                            flow,
                            event -> true,
                            event -> "asana-task-change-" + event.getId(),
                            TriggerEvent::getPayload,
                            null);
            TriggerRunner trigger =
                    ProjectTaskChanges.newProjectTaskChangedTrigger(
                            project, binding.getConnectionName(), binding.getBindingName(), target);
            FutureTask<Void> serving =
                    new FutureTask<>(() -> {
                        try {
                            worker.start();
                            return null;
                        } finally {
                            context.getCancellation().cancel();
                        }
                    });
            new Thread(serving, "asana-task-change-worker").start();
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

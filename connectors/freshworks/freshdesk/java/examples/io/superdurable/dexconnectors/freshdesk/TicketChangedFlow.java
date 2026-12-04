// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.trigger.*;

import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;

/** Start a Flow for each change delivered by the Freshdesk helpdesk. */
public final class TicketChangedFlow implements Flow<TicketChangedEvent> {
    private final ReturnChangedTicket record = new ReturnChangedTicket();

    @Override
    public String getFlowType() {
        return "JavaFreshdeskTicketChange";
    }

    @Override
    public StepList<TicketChangedEvent> getSteps() {
        return StepList.startStep(record);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Declare the named project binding that starts this Flow. */
    public static TriggerBindingDefinition ticketChangedBinding() {
        return GeneratedTriggerBindings.defineTicketChangedTriggerBinding(
                "freshdesk", "support-ticket-changed", null);
    }

    /** Start the Worker and run the configured ticket change binding. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(
                    storage.load(),
                    new TriggerContext(),
                    Files.createTempDirectory("freshdesk-ticket-change"));
        }
    }

    // dex:group group-id:change group-label:"Ticket change"
    // dex:explanation text:"Return the ticket version delivered by the Freshdesk poller."
    public static final class ReturnChangedTicket implements Step<TicketChangedEvent> {
        @Override
        public Class<TicketChangedEvent> getInputType() {
            return TicketChangedEvent.class;
        }

        @Override
        public StepDecision execute(Context context, TicketChangedEvent event) {
            return StepDecision.gracefulComplete(event);
        }
    }

    static void serve(LoadedProject project, TriggerContext context, Path cachePath)
            throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        TicketChangedFlow flow = new TicketChangedFlow();
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(new BlobCacheConfig(cachePath.toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            TriggerBindingDefinition binding = ticketChangedBinding();
            TriggerTarget<TicketChangedEvent> target =
                    DexTriggerTargets.newDexFlowTriggerTarget(
                            client,
                            flow,
                            event -> true,
                            event -> "freshdesk-ticket-change-" + event.getId(),
                            TriggerEvent::getPayload,
                            null);
            TriggerRunner trigger =
                    ProjectTicketChanges.newProjectTicketChangedTrigger(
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
            new Thread(serving, "freshdesk-ticket-change-worker").start();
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

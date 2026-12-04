// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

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

/** Start a Flow for each card action delivered by the Trello poller. */
public final class CardChangedFlow implements Flow<CardChangedEvent> {
    private final ReturnChangedCard record = new ReturnChangedCard();

    @Override
    public String getFlowType() {
        return "JavaTrelloCardChange";
    }

    @Override
    public StepList<CardChangedEvent> getSteps() {
        return StepList.startStep(record);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Declare the named project binding that starts this Flow. */
    public static TriggerBindingDefinition cardChangedBinding() {
        return GeneratedTriggerBindings.defineCardChangedTriggerBinding(
                "trello",
                "board-card-changes",
                new ConnectorConfigurationUI(
                        Collections.singletonList(
                                new ConnectorUIUnit(
                                        "watchedBoard",
                                        "boardInput",
                                        "Watched board",
                                        "Open your board at https://trello.com as the member used"
                                            + " by this connection. Paste its address"
                                            + " (https://trello.com/b/<short link>/<board name>) to"
                                            + " save the 8-character short link, or paste a"
                                            + " 24-character board ID. The ID is saved in this"
                                            + " binding and is not secret. Card changes on the"
                                            + " board start this Flow. A blank board prevents the"
                                            + " Worker from starting. After changing the board,"
                                            + " restart the Worker to seed the new board without"
                                            + " delivering earlier actions.",
                                        true,
                                        Collections.singletonList(
                                                new ConnectorUIBinding("boardId", "/boardId"))))));
    }

    /** Start the Worker and run the configured card change binding. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(
                    storage.load(),
                    new TriggerContext(),
                    Files.createTempDirectory("trello-card-change"));
        }
    }

    // dex:group group-id:change group-label:"Card change"
    // dex:explanation text:"Return the Trello card action that started this Flow."
    public static final class ReturnChangedCard implements Step<CardChangedEvent> {
        @Override
        public Class<CardChangedEvent> getInputType() {
            return CardChangedEvent.class;
        }

        @Override
        public StepDecision execute(Context context, CardChangedEvent event) {
            return StepDecision.gracefulComplete(event);
        }
    }

    static void serve(LoadedProject project, TriggerContext context, Path cachePath)
            throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        CardChangedFlow flow = new CardChangedFlow();
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(new BlobCacheConfig(cachePath.toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            TriggerBindingDefinition binding = cardChangedBinding();
            TriggerTarget<CardChangedEvent> target =
                    DexTriggerTargets.newDexFlowTriggerTarget(
                            client,
                            flow,
                            event -> true,
                            event -> "trello-card-change-" + event.getId(),
                            TriggerEvent::getPayload,
                            null);
            TriggerRunner trigger =
                    ProjectCardChanges.newProjectCardChangedTrigger(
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
            new Thread(serving, "trello-card-change-worker").start();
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

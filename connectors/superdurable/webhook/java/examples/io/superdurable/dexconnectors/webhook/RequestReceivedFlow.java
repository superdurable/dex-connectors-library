// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webhook;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.trigger.*;

import java.nio.file.Path;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;

/** Start a Flow for each verified submission accepted by the binding. */
public final class RequestReceivedFlow implements Flow<WebhookRequestEvent> {
    private final ReturnSubmission record = new ReturnSubmission();

    @Override
    public String getFlowType() {
        return "JavaWebhookSubmission";
    }

    @Override
    public StepList<WebhookRequestEvent> getSteps() {
        return StepList.startStep(record);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Bind form submissions to the webhook-form connection. */
    public static TriggerBindingDefinition requestReceivedBinding() {
        return GeneratedTriggerBindings.defineRequestReceivedTriggerBinding(
                "webhook-form", "form-submission-received", null);
    }

    // dex:group group-id:submission group-label:"Webhook submission"
    // dex:explanation text:"Return the verified webhook submission."
    public static final class ReturnSubmission implements Step<WebhookRequestEvent> {
        @Override
        public Class<WebhookRequestEvent> getInputType() {
            return WebhookRequestEvent.class;
        }

        @Override
        public StepDecision execute(Context context, WebhookRequestEvent event) {
            return StepDecision.gracefulComplete(event);
        }
    }

    static void serve(
            LoadedProject project,
            TriggerContext context,
            Path cachePath,
            com.sun.net.httpserver.HttpServer server)
            throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        RequestReceivedFlow flow = new RequestReceivedFlow();
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(new BlobCacheConfig(cachePath.toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            TriggerBindingDefinition binding = requestReceivedBinding();
            TriggerTarget<WebhookRequestEvent> target =
                    DexTriggerTargets.newDexFlowTriggerTarget(
                            client,
                            flow,
                            event -> true,
                            event -> "java-webhook-submission-" + event.getId(),
                            TriggerEvent::getPayload,
                            null);
            io.superdurable.dexconnectors.sdk.webhooktrigger.WebhookEndpointRunner trigger =
                    ProjectWebhookRequests.newProjectRequestReceivedEndpointRunner(
                            project,
                            binding.getConnectionName(),
                            Collections.singletonMap(binding.getBindingName(), target));
            io.superdurable.dexconnectors.sdk.webhooktrigger.WebhookHttpHandler handler =
                    new io.superdurable.dexconnectors.sdk.webhooktrigger.WebhookHttpHandler(
                            trigger);
            String path = "/webhooks/form-submission";
            server.createContext(
                    path,
                    exchange -> {
                        if (!path.equals(exchange.getRequestURI().getPath())) {
                            exchange.sendResponseHeaders(404, -1);
                            exchange.close();
                            return;
                        }
                        handler.handle(exchange);
                    });
            java.util.concurrent.ExecutorService handlers =
                    java.util.concurrent.Executors.newFixedThreadPool(8);
            server.setExecutor(handlers);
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
            new Thread(serving, "java-webhook-submission-worker").start();
            try {
                worker.waitPullRegistered(Duration.ofSeconds(15));
                server.start();
                trigger.run(context);
            } catch (TriggerDeliveryAbortedException cancelled) {
                if (!context.getCancellation().isCancelled()) throw cancelled;
            } finally {
                server.stop(0);
                handlers.shutdownNow();
                worker.stop();
                serving.get();
            }
        }
    }
}

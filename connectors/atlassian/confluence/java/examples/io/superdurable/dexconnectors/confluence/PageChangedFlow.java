// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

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

/** Start a Flow for each page version delivered by the Confluence poller. */
public final class PageChangedFlow implements Flow<PageChangedFlow.PageChangeInput> {
    private final ReturnChangedPage record = new ReturnChangedPage();

    @Override
    public String getFlowType() {
        return "JavaConfluencePageChange";
    }

    @Override
    public StepList<PageChangeInput> getSteps() {
        return StepList.startStep(record);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Declare the named project binding that starts this Flow. */
    public static TriggerBindingDefinition pageChangedBinding() {
        return GeneratedTriggerBindings.definePageChangedTriggerBinding(
                "confluence", "watched-page-changes",
                new ConnectorConfigurationUI(Collections.singletonList(new ConnectorUIUnit(
                        "watchedSpace", "spacePicker", "Watched space",
                        "Choose the Confluence space whose created and updated pages start this Flow. "
                                + "The picker lists spaces this connection can view and saves the non-secret "
                                + "space ID, key, and name in the project configuration. Find the same spaces at "
                                + "https://<your-site>.atlassian.net/wiki/spaces. A key looks like OPS. "
                                + "Leave the picker blank to watch every visible space. After changing the space, "
                                + "restart the Worker so it records a baseline without starting Flows for existing pages.",
                        false, Arrays.asList(
                                new ConnectorUIBinding("spaceId", "/spaceId"),
                                new ConnectorUIBinding("spaceKey", "/spaceKey"),
                                new ConnectorUIBinding("spaceName", "/spaceName"))))));
    }

    /** Start the Worker and run the configured page change binding. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(
                    storage.load(),
                    new TriggerContext(),
                    Files.createTempDirectory("confluence-page-change"));
        }
    }

    /** The page version used to start this example Flow. */
    public static final class PageChangeInput {
        /** Atlassian Cloud site ID. */
        public String cloudId;
        /** Numeric page ID. */
        public String pageId;
        /** Confluence space key. */
        public String spaceKey;
        /** Delivered page version. */
        public long version;
        /** created or updated. */
        public String changeKind;

        /** Construct the default input for Dex deserialization. */
        public PageChangeInput() {
            this("", "", "", 0, "");
        }

        /** Create the page reference that starts the Flow. */
        public PageChangeInput(String cloudId, String pageId, String spaceKey, long version, String changeKind) {
            this.cloudId = cloudId;
            this.pageId = pageId;
            this.spaceKey = spaceKey;
            this.version = version;
            this.changeKind = changeKind;
        }
    }

    // dex:group group-id:change group-label:"Page change"
    // dex:explanation text:"Return the Confluence page version that started this Flow."
    public static final class ReturnChangedPage implements Step<PageChangeInput> {
        @Override
        public Class<PageChangeInput> getInputType() {
            return PageChangeInput.class;
        }

        @Override
        public StepDecision execute(Context context, PageChangeInput event) {
            return StepDecision.gracefulComplete(event);
        }
    }

    static void serve(LoadedProject project, TriggerContext context, Path cachePath)
            throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        PageChangedFlow flow = new PageChangedFlow();
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(new BlobCacheConfig(cachePath.toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            TriggerBindingDefinition binding = pageChangedBinding();
            TriggerTarget<PageChangedEvent> target =
                    DexTriggerTargets.newDexFlowTriggerTarget(
                            client,
                            flow,
                            event -> true,
                            event -> "java-" + event.getId(),
                            event -> new PageChangeInput(event.getPayload().cloudId, event.getPayload().page.id,
                                    event.getPayload().page.spaceKey, event.getPayload().page.versionNumber,
                                    event.getPayload().changeKind),
                            null);
            TriggerRunner trigger =
                    ProjectPageChanges.newProjectPageChangedTrigger(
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
            new Thread(serving, "confluence-page-change-worker").start();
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

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.trigger.*;

import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;

/** Start a Flow for each issue version delivered by the Jira poller. */
public final class IssueChangedFlow implements Flow<IssueChangedFlow.IssueChangeInput> {
    private final ReturnChangedIssue record = new ReturnChangedIssue();

    @Override
    public String getFlowType() {
        return "JavaJiraIssueChange";
    }

    @Override
    public StepList<IssueChangeInput> getSteps() {
        return StepList.startStep(record);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Declare the named project binding that starts this Flow. */
    public static TriggerBindingDefinition issueChangedBinding() {
        return GeneratedTriggerBindings.defineIssueChangedTriggerBinding(
                "jira", "watched-issue-changes",
                new ConnectorConfigurationUI(Collections.singletonList(new ConnectorUIUnit(
                        "watchedProject", "projectPicker", "Watched project",
                        "Choose the Jira project whose created and updated issues start this Flow. "
                                + "The picker lists projects this connection can browse and saves the non-secret project ID, key, and name. "
                                + "Find the project under Projects > View all projects on https://<your-site>.atlassian.net. "
                                + "An ID is numeric, such as 10000, and a key looks like OPS. Leave it blank to watch every browsable project. "
                                + "Restart the Worker after changing the project to record a baseline without delivering existing issues.",
                        false, Arrays.asList(
                                new ConnectorUIBinding("projectId", "/projectId"),
                                new ConnectorUIBinding("projectKey", "/projectKey"),
                                new ConnectorUIBinding("projectName", "/projectName"))))));
    }

    /** Start the Worker and run the configured issue change binding. */
    public static void main(String[] args) throws Exception {
        if (args.length == 4 && "--add-trigger-binding".equals(args[0])) {
            addTriggerBinding(Paths.get(args[1]), args[2], Paths.get(args[3]));
            return;
        }
        if (args.length != 0) throw new IllegalArgumentException(
                "Use --add-trigger-binding <graph> <Jira Connector release> <output> or run without arguments");
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(
                    storage.load(),
                    new TriggerContext(),
                    Files.createTempDirectory("jira-issue-change"));
        }
    }

    static void addTriggerBinding(Path source, String release, Path output) throws Exception {
        JsonNode graph = JiraClient.JSON.readTree(source.toFile());
        JsonNode definition = graph.path("v2");
        if (!"JavaJiraIssueChange".equals(graph.path("flow").path("name").asText()) || !definition.isObject())
            throw new IllegalArgumentException("Expected the JavaJiraIssueChange Flow Definition Graph 2.0");
        if (!definition.has("connectorTriggerBindings")) {
            TriggerBindingDefinition binding = issueChangedBinding();
            ObjectNode configured = ((ObjectNode) definition).putArray("connectorTriggerBindings").addObject();
            configured.put("connectorId", "jira").put("triggerName", "issueChanged")
                    .put("connectionName", binding.getConnectionName()).put("bindingName", binding.getBindingName())
                    .put("modulePath", "github.com/superdurable/dex-connectors-library/connectors/atlassian/jira/go")
                    .put("moduleVersion", release).put("configurationEnabled", true);
            configured.set("configurationUI", JiraClient.JSON.valueToTree(binding.getConfigurationUI()));
        }
        JiraClient.JSON.writeValue(output.toFile(), graph);
    }

    /** The issue version used to start this example Flow. */
    public static final class IssueChangeInput {
        /** Atlassian Cloud site ID. */
        public String cloudId;
        /** Numeric issue ID. */
        public String issueId;
        /** Current Jira issue key. */
        public String issueKey;
        /** Delivered version timestamp in UTC. */
        public String updatedAt;
        /** created or updated. */
        public String changeKind;

        /** Construct the default input for Dex deserialization. */
        public IssueChangeInput() {
            this("", "", "", "", "");
        }

        /** Create the issue reference that starts the Flow. */
        public IssueChangeInput(String cloudId, String issueId, String issueKey, String updatedAt, String changeKind) {
            this.cloudId = cloudId;
            this.issueId = issueId;
            this.issueKey = issueKey;
            this.updatedAt = updatedAt;
            this.changeKind = changeKind;
        }
    }

    // dex:group group-id:change group-label:"Issue change"
    // dex:explanation text:"Return the Jira issue version that started this Flow."
    public static final class ReturnChangedIssue implements Step<IssueChangeInput> {
        @Override
        public Class<IssueChangeInput> getInputType() {
            return IssueChangeInput.class;
        }

        @Override
        public StepDecision execute(Context context, IssueChangeInput event) {
            return StepDecision.gracefulComplete(event);
        }
    }

    static void serve(LoadedProject project, TriggerContext context, Path cachePath)
            throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        IssueChangedFlow flow = new IssueChangedFlow();
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(new BlobCacheConfig(cachePath.toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            TriggerBindingDefinition binding = issueChangedBinding();
            TriggerTarget<IssueChangedEvent> target =
                    DexTriggerTargets.newDexFlowTriggerTarget(
                            client,
                            flow,
                            event -> true,
                            event -> "java-" + event.getId(),
                            event -> new IssueChangeInput(event.getPayload().cloudId, event.getPayload().issue.id,
                                    event.getPayload().issue.key, event.getPayload().issue.updatedAt.toWire(),
                                    event.getPayload().changeKind),
                            null);
            TriggerRunner trigger =
                    ProjectIssueChanges.newProjectIssueChangedTrigger(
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
            new Thread(serving, "jira-issue-change-worker").start();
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

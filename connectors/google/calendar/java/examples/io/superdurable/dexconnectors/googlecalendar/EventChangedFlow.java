// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.calendar.GeneratedTriggerBindings;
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

/** Start a Flow for each event version delivered by the Google Calendar poller. */
public final class EventChangedFlow implements Flow<EventChangedFlow.CalendarChangeInput> {
    static final String CONNECTION_NAME = "google-calendar-watcher";
    static final String BINDING_NAME = "calendar-event-changes";
    private final RecordEventChange record = new RecordEventChange();

    @Override
    public String getFlowType() {
        return "JavaGoogleCalendarEventChange";
    }

    @Override
    public StepList<CalendarChangeInput> getSteps() {
        return StepList.startStep(record);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Declare the named project binding that starts this Flow. */
    public static TriggerBindingDefinition eventChangedBinding() {
        return GeneratedTriggerBindings.defineEventChangedTriggerBinding(
                CONNECTION_NAME, BINDING_NAME,
                new ConnectorConfigurationUI(Collections.singletonList(new ConnectorUIUnit(
                        "watchedCalendar", "calendarPicker", "Watched calendar",
                        "Choose the calendar whose created, updated, and cancelled events start this Flow. "
                                + "The picker lists readable calendars on https://calendar.google.com and saves the non-secret calendar ID and name. "
                                + "If a calendar is missing, open Settings > Integrate calendar and use its calendar ID. "
                                + "Leave it blank to watch the authorized account's primary calendar. "
                                + "Restart the Worker after saving a different calendar to record its baseline.",
                        false, Arrays.asList(
                                new ConnectorUIBinding("calendarId", "/calendarId"),
                                new ConnectorUIBinding("calendarName", "/calendarName"))))));
    }

    /** Start the Worker and run the configured calendar change binding. */
    public static void main(String[] args) throws Exception {
        if (args.length == 4 && "--add-trigger-binding".equals(args[0])) {
            addTriggerBinding(Paths.get(args[1]), args[2], Paths.get(args[3]));
            return;
        }
        if (args.length != 0) throw new IllegalArgumentException(
                "Use --add-trigger-binding <graph> <Google Calendar Connector release> <output> or run without arguments");
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(
                    storage.load(),
                    new TriggerContext(),
                    Files.createTempDirectory("google-calendar-event-change"));
        }
    }

    static void addTriggerBinding(Path source, String release, Path output) throws Exception {
        JsonNode graph = CalendarClient.JSON.readTree(source.toFile());
        JsonNode definition = graph.path("v2");
        if (!"JavaGoogleCalendarEventChange".equals(graph.path("flow").path("name").asText()) || !definition.isObject())
            throw new IllegalArgumentException("Expected the JavaGoogleCalendarEventChange Flow Definition Graph 2.0");
        if (!definition.has("connectorTriggerBindings")) {
            TriggerBindingDefinition binding = eventChangedBinding();
            ObjectNode configured = ((ObjectNode) definition).putArray("connectorTriggerBindings").addObject();
            configured.put("connectorId", "google-calendar").put("triggerName", "eventChanged")
                    .put("connectionName", binding.getConnectionName()).put("bindingName", binding.getBindingName())
                    .put("modulePath", "github.com/superdurable/dex-connectors-library/connectors/google/calendar/go")
                    .put("moduleVersion", release).put("configurationEnabled", true);
            configured.set("configurationUI", CalendarClient.JSON.valueToTree(binding.getConfigurationUI()));
        }
        CalendarClient.JSON.writeValue(output.toFile(), graph);
    }

    /** The Calendar change used to start this example Flow. */
    public static final class CalendarChangeInput {
        /** Stable provider event-version identity from the Trigger. */
        public String triggerEventId;
        /** Calendar watched by the binding. */
        public String calendarId;
        /** Google event ID. */
        public String eventId;
        /** Created, updated, or cancelled. */
        public String changeKind;
    }

    // dex:group group-id:change group-label:"Calendar change"
    // dex:explanation text:"Record the Google Calendar change that started this Flow."
    public static final class RecordEventChange implements Step<CalendarChangeInput> {
        @Override
        public Class<CalendarChangeInput> getInputType() {
            return CalendarChangeInput.class;
        }

        @Override
        public StepDecision execute(Context context, CalendarChangeInput event) {
            return StepDecision.gracefulComplete(event);
        }
    }

    static void serve(LoadedProject project, TriggerContext context, Path cachePath)
            throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        EventChangedFlow flow = new EventChangedFlow();
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(new BlobCacheConfig(cachePath.toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            TriggerBindingDefinition binding = eventChangedBinding();
            TriggerTarget<EventChangedEvent> target =
                    DexTriggerTargets.newDexFlowTriggerTarget(
                            client,
                            flow,
                            event -> true,
                            event -> "google-calendar-event-change-" + event.getId(),
                            EventChangedFlow::input,
                            null);
            TriggerRunner trigger =
                    ProjectCalendarChanges.newProjectEventChangedTrigger(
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
            new Thread(serving, "google-calendar-event-change-worker").start();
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
    private static CalendarChangeInput input(TriggerEvent<EventChangedEvent> delivery) {
        EventChangedEvent change = delivery.getPayload();
        CalendarChangeInput input = new CalendarChangeInput();
        input.triggerEventId = delivery.getId();
        input.calendarId = change.calendarId;
        input.eventId = change.event.id;
        input.changeKind = change.changeKind.name().toLowerCase(Locale.ROOT);
        return input;
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.core.JsonParser;
import com.fasterxml.jackson.core.JsonToken;
import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.annotation.JsonDeserialize;
import com.fasterxml.jackson.databind.cfg.*;
import com.fasterxml.jackson.databind.json.JsonMapper;
import com.fasterxml.jackson.databind.type.LogicalType;

import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.projectconfig.GoCompatibleJson;
import io.superdurable.dexconnectors.sdk.trigger.TriggerEvent;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

/** Provider fields consumed by the Asana Events API. */
final class TaskEventListing {
    private static final ObjectMapper JSON = eventMapper();
    private static final String SOURCE = "eventJson";

    public String sync = "";

    @JsonProperty("has_more")
    public boolean hasMore;

    public List<Event> data = Collections.emptyList();

    private static ObjectMapper eventMapper() {
        ObjectMapper mapper =
                JsonMapper.builder()
                        .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
                        .enable(MapperFeature.ACCEPT_CASE_INSENSITIVE_PROPERTIES)
                        .disable(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES)
                        .build();
        mapper.setDefaultSetterInfo(JsonSetter.Value.forValueNulls(Nulls.SKIP));
        for (CoercionInputShape shape :
                Arrays.asList(
                        CoercionInputShape.Integer,
                        CoercionInputShape.Float,
                        CoercionInputShape.Boolean)) {
            mapper.coercionConfigFor(LogicalType.Textual).setCoercion(shape, CoercionAction.Fail);
        }
        for (CoercionInputShape shape :
                Arrays.asList(
                        CoercionInputShape.Integer,
                        CoercionInputShape.String,
                        CoercionInputShape.EmptyString)) {
            mapper.coercionConfigFor(LogicalType.Boolean).setCoercion(shape, CoercionAction.Fail);
        }
        return mapper;
    }

    static TaskEventListing decode(String source) throws IOException {
        try {
            TaskEventListing page =
                    JSON.readerFor(TaskEventListing.class)
                            .withAttribute(SOURCE, source)
                            .readValue(source);
            if (page != null && !page.sync.isEmpty()) return page;
        } catch (IOException | RuntimeException invalid) {
            // Jackson's exceptions can quote provider fields and credentials.
        }
        throw new IOException("Invalid Asana event page");
    }

    List<TriggerEvent<TaskChangedEvent>> events(String projectId, String requestedSync, Instant now)
            throws IOException {
        if (data.size() > 100) throw new IOException("Asana event page exceeds 100 events");
        Map<String, Integer> occurrences = new HashMap<>();
        List<TriggerEvent<TaskChangedEvent>> results = new ArrayList<>();
        for (Event event : data) {
            if (event == null || !"task".equals(event.resource.resourceType)) continue;
            String identity = event.identity(projectId, requestedSync);
            int ordinal = occurrences.merge(identity, 1, Integer::sum);
            if (ordinal > 1) identity += "\0" + ordinal;
            String id =
                    "asana-"
                            + GoCompatibleJson.sha256Hex(identity.getBytes(StandardCharsets.UTF_8))
                                    .substring(0, 32);
            results.add(new TriggerEvent<>(id, event.time(now), event.payload(projectId)));
        }
        return results;
    }

    static class NamedResource {
        public String gid = "";
        public String name = "";
    }

    static final class Subject extends NamedResource {

        @JsonProperty("resource_type")
        public String resourceType = "";

        @JsonProperty("resource_subtype")
        public String resourceSubtype = "";
    }

    static final class Event {
        public String action = "";

        @JsonProperty("created_at")
        public String createdAt = "";

        public Subject resource = new Subject();
        public Subject parent = new Subject();
        public NamedResource user = new NamedResource();
        public Change change;

        String identity(String projectId, String sync) {
            StringJoiner parts = new StringJoiner("\0");
            parts.add(sync)
                    .add(projectId)
                    .add(resource.gid)
                    .add(action)
                    .add(createdAt)
                    .add(user.gid)
                    .add(parent.gid);
            if (change != null)
                parts.add(change.field)
                        .add(change.action)
                        .add(change.newValue)
                        .add(change.addedValue)
                        .add(change.removedValue);
            return parts.toString();
        }

        OffsetDateTime time(Instant fallback) {
            try {
                return Rfc3339NanoTimestamp.fromWire(AsanaQueries.trim(createdAt))
                        .toOffsetDateTime()
                        .withOffsetSameInstant(ZoneOffset.UTC);
            } catch (IllegalArgumentException invalid) {
                return fallback.atOffset(ZoneOffset.UTC);
            }
        }

        TaskChangedEvent payload(String projectId) throws IOException {
            if (!AsanaQueries.gid(resource.gid)) throw new IOException("Invalid Asana task gid");
            TaskChangeAction kind;
            switch (action) {
                case "added":
                    kind = TaskChangeAction.ADDED;
                    break;
                case "changed":
                    kind = TaskChangeAction.CHANGED;
                    break;
                case "removed":
                    kind = TaskChangeAction.REMOVED;
                    break;
                case "deleted":
                    kind = TaskChangeAction.DELETED;
                    break;
                case "undeleted":
                    kind = TaskChangeAction.UNDELETED;
                    break;
                default:
                    throw new IOException("Unknown Asana task change action");
            }
            boolean changed = kind == TaskChangeAction.CHANGED && change != null;
            return new TaskChangedEvent(
                    projectId,
                    kind,
                    new TaskReference(resource.gid, resource.name),
                    resource.resourceSubtype,
                    changed ? change.field : "",
                    changed ? change.action : "",
                    AsanaQueries.gid(parent.gid)
                            ? new EventParentReference(parent.gid, parent.resourceType, parent.name)
                            : null,
                    AsanaQueries.gid(user.gid) ? new UserReference(user.gid, user.name) : null,
                    createdAt);
        }
    }

    static final class Change {
        public String field = "";
        public String action = "";

        @JsonSetter(value = "new_value", nulls = Nulls.SET)
        @JsonDeserialize(using = ChangeValueIdentity.class)
        public String newValue = "";

        @JsonSetter(value = "added_value", nulls = Nulls.SET)
        @JsonDeserialize(using = ChangeValueIdentity.class)
        public String addedValue = "";

        @JsonSetter(value = "removed_value", nulls = Nulls.SET)
        @JsonDeserialize(using = ChangeValueIdentity.class)
        public String removedValue = "";
    }

    static final class ChangeValueIdentity extends JsonDeserializer<String> {
        @Override
        public String getNullValue(DeserializationContext context) {
            return "null";
        }

        @Override
        public String deserialize(JsonParser parser, DeserializationContext context)
                throws IOException {
            int start = Math.toIntExact(parser.currentTokenLocation().getCharOffset());
            if (parser.currentToken() == JsonToken.START_OBJECT) {
                String gid = "";
                boolean validReference = true;
                while (parser.nextToken() != JsonToken.END_OBJECT) {
                    String field = parser.currentName();
                    JsonToken token = parser.nextToken();
                    if ("gid".equalsIgnoreCase(field)) {
                        if (token == JsonToken.VALUE_STRING) gid = parser.getText();
                        else if (token != JsonToken.VALUE_NULL) validReference = false;
                    }
                    parser.skipChildren();
                }
                if (validReference && !gid.isEmpty()) return "gid:" + gid;
            } else {
                parser.skipChildren();
                parser.finishToken();
            }
            int end = Math.toIntExact(parser.currentLocation().getCharOffset());
            String source = (String) context.getAttribute(SOURCE);
            // Go json.Compact preserves member order, repeated keys, number spellings and escape
            // sequences.
            StringBuilder compact = new StringBuilder(end - start);
            boolean quoted = false;
            boolean escaped = false;
            for (int i = start; i < end; i++) {
                char c = source.charAt(i);
                if (quoted || (c != ' ' && c != '\r' && c != '\n' && c != '\t')) compact.append(c);
                if (escaped) escaped = false;
                else if (quoted && c == '\\') escaped = true;
                else if (c == '"') quoted = !quoted;
            }
            return compact.toString();
        }
    }
}

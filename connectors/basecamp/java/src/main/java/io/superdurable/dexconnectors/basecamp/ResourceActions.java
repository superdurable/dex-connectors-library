// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import static io.superdurable.dexconnectors.basecamp.ResourceQueries.id;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;

import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.*;
import java.util.function.*;

/**
 * Basecamp 3 resource Mutations bound to one project connection. Each Execute resolves the current
 * OAuth token.
 */
public final class ResourceActions {
    private final BasecampHttpClient client;

    private ResourceActions(BasecampHttpClient client) {
        this.client = client;
    }

    /** Bind the resource API origin, timeout, byte limit and credential storage from Dex Web. */
    public static ResourceActions fromProject(LoadedProject project, String connectionName) {
        return new ResourceActions(BasecampHttpClient.fromProject(project, connectionName, true));
    }

    /**
     * Supply a validated Basecamp resource origin, credential provider, transport and positive
     * response byte limit.
     */
    public ResourceActions(
            CredentialProvider<BasecampCredentials> credentials,
            String apiBaseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this(new BasecampHttpClient(credentials, apiBaseUrl, transport, maxResponseBytes));
    }

    /** Bind the archiveProject Mutation to the configured Basecamp resource API. */
    public Mutation<GetProjectInput, ProjectActionResult> archiveProject() {
        return new ResourceAction<>(
                "archiveProject",
                "PUT",
                "archived",
                () -> new ProjectActionResult("", ""),
                input -> {
                    String resourceId = id(input.projectId);
                    String path =
                            "/"
                                    + id(input.accountId)
                                    + "/projects/"
                                    + resourceId
                                    + "/status/archived.json";
                    return new Change<>(
                            path, null, new ProjectActionResult(resourceId, "archived"));
                });
    }

    /** Bind the unarchiveProject Mutation to the configured Basecamp resource API. */
    public Mutation<GetProjectInput, ProjectActionResult> unarchiveProject() {
        return new ResourceAction<>(
                "unarchiveProject",
                "PUT",
                "active",
                () -> new ProjectActionResult("", ""),
                input -> {
                    String resourceId = id(input.projectId);
                    String path =
                            "/"
                                    + id(input.accountId)
                                    + "/projects/"
                                    + resourceId
                                    + "/status/active.json";
                    return new Change<>(path, null, new ProjectActionResult(resourceId, "active"));
                });
    }

    /** Bind the trashProject Mutation to the configured Basecamp resource API. */
    public Mutation<GetProjectInput, ProjectActionResult> trashProject() {
        return new ResourceAction<>(
                "trashProject",
                "DELETE",
                "trashed",
                () -> new ProjectActionResult("", ""),
                input -> {
                    String resourceId = id(input.projectId);
                    String path = "/" + id(input.accountId) + "/projects/" + resourceId + ".json";
                    return new Change<>(path, null, new ProjectActionResult(resourceId, "trashed"));
                });
    }

    /** Bind the pinMessage Mutation to the configured Basecamp resource API. */
    public Mutation<GetMessageInput, MessageActionResult> pinMessage() {
        return new ResourceAction<>(
                "pinMessage",
                "POST",
                "pinned",
                () -> new MessageActionResult("", ""),
                input -> {
                    String resourceId = id(input.messageId);
                    String path =
                            "/" + id(input.accountId) + "/recordings/" + resourceId + "/pin.json";
                    return new Change<>(path, null, new MessageActionResult(resourceId, "pinned"));
                });
    }

    /** Bind the unpinMessage Mutation to the configured Basecamp resource API. */
    public Mutation<GetMessageInput, MessageActionResult> unpinMessage() {
        return new ResourceAction<>(
                "unpinMessage",
                "DELETE",
                "unpinned",
                () -> new MessageActionResult("", ""),
                input -> {
                    String resourceId = id(input.messageId);
                    String path =
                            "/" + id(input.accountId) + "/recordings/" + resourceId + "/pin.json";
                    return new Change<>(
                            path, null, new MessageActionResult(resourceId, "unpinned"));
                });
    }

    /** Bind the trashMessage Mutation to the configured Basecamp resource API. */
    public Mutation<GetMessageInput, MessageActionResult> trashMessage() {
        return new ResourceAction<>(
                "trashMessage",
                "PUT",
                "trashed",
                () -> new MessageActionResult("", ""),
                input -> {
                    String resourceId = id(input.messageId);
                    String path =
                            "/"
                                    + id(input.accountId)
                                    + "/recordings/"
                                    + resourceId
                                    + "/status/trashed.json";
                    return new Change<>(path, null, new MessageActionResult(resourceId, "trashed"));
                });
    }

    /** Bind the completeTodo Mutation to the configured Basecamp resource API. */
    public Mutation<GetTodoInput, TodoActionResult> completeTodo() {
        return new ResourceAction<>(
                "completeTodo",
                "POST",
                "completed",
                () -> new TodoActionResult("", ""),
                input -> {
                    String resourceId = id(input.todoId);
                    String path =
                            "/" + id(input.accountId) + "/todos/" + resourceId + "/completion.json";
                    return new Change<>(path, null, new TodoActionResult(resourceId, "completed"));
                });
    }

    /** Bind the uncompleteTodo Mutation to the configured Basecamp resource API. */
    public Mutation<GetTodoInput, TodoActionResult> uncompleteTodo() {
        return new ResourceAction<>(
                "uncompleteTodo",
                "DELETE",
                "active",
                () -> new TodoActionResult("", ""),
                input -> {
                    String resourceId = id(input.todoId);
                    String path =
                            "/" + id(input.accountId) + "/todos/" + resourceId + "/completion.json";
                    return new Change<>(path, null, new TodoActionResult(resourceId, "active"));
                });
    }

    /** Bind the trashTodo Mutation to the configured Basecamp resource API. */
    public Mutation<GetTodoInput, TodoActionResult> trashTodo() {
        return new ResourceAction<>(
                "trashTodo",
                "PUT",
                "trashed",
                () -> new TodoActionResult("", ""),
                input -> {
                    String resourceId = id(input.todoId);
                    String path =
                            "/"
                                    + id(input.accountId)
                                    + "/recordings/"
                                    + resourceId
                                    + "/status/trashed.json";
                    return new Change<>(path, null, new TodoActionResult(resourceId, "trashed"));
                });
    }

    /** Bind the trashTodoList Mutation to the configured Basecamp resource API. */
    public Mutation<GetTodoListInput, TodoListActionResult> trashTodoList() {
        return new ResourceAction<>(
                "trashTodoList",
                "PUT",
                "trashed",
                () -> new TodoListActionResult("", ""),
                input -> {
                    String resourceId = id(input.todoListId);
                    String path =
                            "/"
                                    + id(input.accountId)
                                    + "/recordings/"
                                    + resourceId
                                    + "/status/trashed.json";
                    return new Change<>(
                            path, null, new TodoListActionResult(resourceId, "trashed"));
                });
    }

    /** Bind the trashScheduleEntry Mutation to the configured Basecamp resource API. */
    public Mutation<GetScheduleEntryInput, ScheduleEntryActionResult> trashScheduleEntry() {
        return new ResourceAction<>(
                "trashScheduleEntry",
                "PUT",
                "trashed",
                () -> new ScheduleEntryActionResult("", ""),
                input -> {
                    String resourceId = id(input.entryId);
                    String path =
                            "/"
                                    + id(input.accountId)
                                    + "/recordings/"
                                    + resourceId
                                    + "/status/trashed.json";
                    return new Change<>(
                            path, null, new ScheduleEntryActionResult(resourceId, "trashed"));
                });
    }

    /** Bind the repositionTodo Mutation to the configured Basecamp resource API. */
    public Mutation<RepositionTodoInput, TodoActionResult> repositionTodo() {
        return new ResourceAction<>(
                "repositionTodo",
                "PUT",
                "repositioned",
                () -> new TodoActionResult("", ""),
                input -> {
                    String resourceId = id(input.todoId);
                    String path =
                            "/" + id(input.accountId) + "/todos/" + resourceId + "/position.json";
                    if (input.position < 1) throw new IllegalArgumentException("Invalid position");
                    ObjectNode body =
                            JsonNodeFactory.instance.objectNode().put("position", input.position);
                    if (!input.parentId.isEmpty())
                        body.put("parent_id", Long.parseLong(id(input.parentId)));
                    return new Change<>(
                            path, body, new TodoActionResult(resourceId, "repositioned"));
                });
    }

    /** Bind the repositionTodoList Mutation to the configured Basecamp resource API. */
    public Mutation<RepositionTodoListInput, TodoListActionResult> repositionTodoList() {
        return new ResourceAction<>(
                "repositionTodoList",
                "PUT",
                "repositioned",
                () -> new TodoListActionResult("", ""),
                input -> {
                    String resourceId = id(input.todoListId);
                    String path =
                            "/"
                                    + id(input.accountId)
                                    + "/todosets/todolists/"
                                    + resourceId
                                    + "/position.json";
                    if (input.position < 1) throw new IllegalArgumentException("Invalid position");
                    ObjectNode body =
                            JsonNodeFactory.instance.objectNode().put("position", input.position);
                    return new Change<>(
                            path, body, new TodoListActionResult(resourceId, "repositioned"));
                });
    }

    /** Bind the updateProject Mutation to the configured Basecamp resource API. */
    public Mutation<UpdateProjectInput, Project> updateProject() {
        return new ResourceAction<>(
                "updateProject",
                "PUT",
                "updated",
                () -> new Project("", "", "", "", ""),
                input -> {
                    String resourceId = id(input.projectId);
                    String path = "/" + id(input.accountId) + "/projects/" + resourceId + ".json";
                    ObjectNode payload = JsonNodeFactory.instance.objectNode();
                    validateText(input.name, input.description, 10000);
                    payload.put("name", input.name);
                    payload.put("description", input.description);
                    return confirmed(
                            path,
                            payload,
                            body -> {
                                Project value = ResourceJson.project(body, resourceId);
                                if (!value.name.equals(input.name))
                                    throw new IOException(
                                            "Basecamp did not confirm the replacement");
                                return value;
                            });
                });
    }

    /** Bind the updateTodoList Mutation to the configured Basecamp resource API. */
    public Mutation<UpdateTodoListInput, TodoList> updateTodoList() {
        return new ResourceAction<>(
                "updateTodoList",
                "PUT",
                "updated",
                () -> new TodoList("", "", ""),
                input -> {
                    String resourceId = id(input.todoListId);
                    String path = "/" + id(input.accountId) + "/todolists/" + resourceId + ".json";
                    ObjectNode payload = JsonNodeFactory.instance.objectNode();
                    validateText(input.name, input.description, 10000);
                    payload.put("name", input.name);
                    if (!input.description.isEmpty()) payload.put("description", input.description);
                    return confirmed(
                            path,
                            payload,
                            body -> {
                                TodoList value = ResourceJson.todoList(body, resourceId);
                                if (!value.name.equals(input.name))
                                    throw new IOException(
                                            "Basecamp did not confirm the replacement");
                                return value;
                            });
                });
    }

    /** Bind the updateMessage Mutation to the configured Basecamp resource API. */
    public Mutation<UpdateMessageInput, Message> updateMessage() {
        return new ResourceAction<>(
                "updateMessage",
                "PUT",
                "updated",
                () -> new Message("", "", "", ""),
                input -> {
                    String resourceId = id(input.messageId);
                    String path = "/" + id(input.accountId) + "/messages/" + resourceId + ".json";
                    ObjectNode payload = JsonNodeFactory.instance.objectNode();
                    validateText(input.subject, input.content, 100000);
                    payload.put("subject", input.subject);
                    payload.put("content", input.content);
                    return confirmed(
                            path,
                            payload,
                            body -> {
                                Message value = ResourceJson.message(body, resourceId);
                                if (!value.subject.equals(input.subject))
                                    throw new IOException(
                                            "Basecamp did not confirm the replacement");
                                return value;
                            });
                });
    }

    /** Bind the publishMessage Mutation to the configured Basecamp resource API. */
    public Mutation<GetMessageInput, Message> publishMessage() {
        return new ResourceAction<>(
                "publishMessage",
                "PUT",
                "published",
                () -> new Message("", "", "", ""),
                input -> {
                    String resourceId = id(input.messageId);
                    String path = "/" + id(input.accountId) + "/messages/" + resourceId + ".json";
                    ObjectNode payload = JsonNodeFactory.instance.objectNode();
                    payload.put("status", "active");
                    return confirmed(
                            path,
                            payload,
                            body -> {
                                Message value = ResourceJson.message(body, resourceId);
                                if (!value.status.equals("active"))
                                    throw new IOException(
                                            "Basecamp did not confirm the replacement");
                                return value;
                            });
                });
    }

    /** Bind the grantProjectAccess Mutation to the configured Basecamp resource API. */
    public Mutation<ProjectPersonAccessInput, ProjectPersonAccessResult> grantProjectAccess() {
        return new ResourceAction<>(
                "grantProjectAccess",
                "PUT",
                "granted",
                () -> new ProjectPersonAccessResult("", "", ""),
                input -> {
                    String resourceId = id(input.projectId);
                    String path =
                            "/"
                                    + id(input.accountId)
                                    + "/projects/"
                                    + resourceId
                                    + "/people/users.json";
                    ObjectNode payload = JsonNodeFactory.instance.objectNode();
                    payload.putArray("grant").add(Long.parseLong(id(input.personId)));
                    return confirmed(
                            path,
                            payload,
                            body ->
                                    new ProjectPersonAccessResult(
                                            resourceId, input.personId, "granted"));
                });
    }

    /** Bind the revokeProjectAccess Mutation to the configured Basecamp resource API. */
    public Mutation<ProjectPersonAccessInput, ProjectPersonAccessResult> revokeProjectAccess() {
        return new ResourceAction<>(
                "revokeProjectAccess",
                "PUT",
                "revoked",
                () -> new ProjectPersonAccessResult("", "", ""),
                input -> {
                    String resourceId = id(input.projectId);
                    String path =
                            "/"
                                    + id(input.accountId)
                                    + "/projects/"
                                    + resourceId
                                    + "/people/users.json";
                    ObjectNode payload = JsonNodeFactory.instance.objectNode();
                    payload.putArray("revoke").add(Long.parseLong(id(input.personId)));
                    return confirmed(
                            path,
                            payload,
                            body ->
                                    new ProjectPersonAccessResult(
                                            resourceId, input.personId, "revoked"));
                });
    }

    /** Bind the updateTodo Mutation to the configured Basecamp resource API. */
    public Mutation<UpdateTodoInput, Todo> updateTodo() {
        return new ResourceAction<>(
                "updateTodo",
                "PUT",
                "updated",
                () ->
                        new Todo(
                                "",
                                "",
                                false,
                                "",
                                "",
                                "",
                                Collections.emptyList(),
                                Collections.emptyList()),
                input -> {
                    String resourceId = id(input.todoId);
                    String path = "/" + id(input.accountId) + "/todos/" + resourceId + ".json";
                    ObjectNode payload = JsonNodeFactory.instance.objectNode();
                    validateText(input.content, input.description, 10000);
                    payload.put("content", input.content);
                    if (!input.description.isEmpty()) payload.put("description", input.description);
                    putDate(payload, "due_on", input.dueOn);
                    putDate(payload, "starts_on", input.startsOn);
                    putPeople(payload, "assignee_ids", input.assigneeIds);
                    putPeople(payload, "completion_subscriber_ids", input.completionSubscriberIds);
                    return confirmed(
                            path,
                            payload,
                            body -> {
                                Todo value = ResourceJson.todo(body, resourceId);
                                if (!value.content.equals(input.content))
                                    throw new IOException(
                                            "Basecamp did not confirm the replacement");
                                return value;
                            });
                });
    }

    /** Bind the updateScheduleEntry Mutation to the configured Basecamp resource API. */
    public Mutation<UpdateScheduleEntryInput, ScheduleEntry> updateScheduleEntry() {
        return new ResourceAction<>(
                "updateScheduleEntry",
                "PUT",
                "updated",
                () -> new ScheduleEntry("", "", "", "", "", false, ""),
                input -> {
                    String resourceId = id(input.entryId);
                    String path =
                            "/" + id(input.accountId) + "/schedule_entries/" + resourceId + ".json";
                    ObjectNode payload = JsonNodeFactory.instance.objectNode();
                    validateText(input.summary, input.description, 100000);
                    payload.put("summary", input.summary);
                    if (!input.description.isEmpty()) payload.put("description", input.description);
                    if (!input.status.equals("active") && !input.status.equals("drafted"))
                        throw new IllegalArgumentException("Invalid calendar status");
                    if (instant(input.endsAt, input.allDay)
                            .isBefore(instant(input.startsAt, input.allDay)))
                        throw new IllegalArgumentException("Invalid calendar interval");
                    payload.put("starts_at", input.startsAt)
                            .put("ends_at", input.endsAt)
                            .put("all_day", input.allDay)
                            .put("status", input.status);
                    if (input.participantIds != null)
                        putPeople(payload, "participant_ids", input.participantIds);
                    return confirmed(
                            path,
                            payload,
                            body -> {
                                ScheduleEntry value = ResourceJson.scheduleEntry(body, resourceId);
                                if (!value.summary.equals(input.summary))
                                    throw new IOException(
                                            "Basecamp did not confirm the replacement");
                                return value;
                            });
                });
    }

    /** Bind createProject with a persisted limit on possibly repeated sends. */
    public Mutation<CreateProjectInput, Project> createProject() {
        return new LimitedCreation<>(
                client,
                "createProject",
                "created",
                () -> new Project("", "", "", "", ""),
                input -> {
                    String path = "/" + id(input.accountId) + "/projects.json";
                    ObjectNode payload = JsonNodeFactory.instance.objectNode();
                    validateText(input.name, input.description, 10000);
                    payload.put("name", input.name);
                    if (!input.description.isEmpty()) payload.put("description", input.description);
                    return confirmed(
                            path,
                            payload,
                            reply -> {
                                Project value = ResourceJson.project(reply, "");
                                if (!value.name.equals(input.name))
                                    throw new IOException("Basecamp did not confirm creation");
                                return value;
                            });
                });
    }

    /** Bind createTodoList with a persisted limit on possibly repeated sends. */
    public Mutation<CreateTodoListInput, TodoList> createTodoList() {
        return new LimitedCreation<>(
                client,
                "createTodoList",
                "created",
                () -> new TodoList("", "", ""),
                input -> {
                    String path =
                            "/"
                                    + id(input.accountId)
                                    + "/todosets/"
                                    + id(input.todoSetId)
                                    + "/todolists.json";
                    ObjectNode payload = JsonNodeFactory.instance.objectNode();
                    validateText(input.name, input.description, 10000);
                    payload.put("name", input.name);
                    if (!input.description.isEmpty()) payload.put("description", input.description);
                    return confirmed(
                            path,
                            payload,
                            reply -> {
                                TodoList value = ResourceJson.todoList(reply, "");
                                if (!value.name.equals(input.name))
                                    throw new IOException("Basecamp did not confirm creation");
                                return value;
                            });
                });
    }

    /** Bind createTodo with a persisted limit on possibly repeated sends. */
    public Mutation<CreateTodoInput, Todo> createTodo() {
        return new LimitedCreation<>(
                client,
                "createTodo",
                "created",
                () ->
                        new Todo(
                                "",
                                "",
                                false,
                                "",
                                "",
                                "",
                                Collections.emptyList(),
                                Collections.emptyList()),
                input -> {
                    String path =
                            "/"
                                    + id(input.accountId)
                                    + "/todolists/"
                                    + id(input.todoListId)
                                    + "/todos.json";
                    ObjectNode payload = JsonNodeFactory.instance.objectNode();
                    validateText(input.content, input.description, 10000);
                    payload.put("content", input.content);
                    if (!input.description.isEmpty()) payload.put("description", input.description);
                    putDate(payload, "due_on", input.dueOn);
                    putDate(payload, "starts_on", input.startsOn);
                    putPeople(
                            payload,
                            "assignee_ids",
                            input.assigneeIds == null
                                    ? Collections.emptyList()
                                    : input.assigneeIds);
                    putPeople(
                            payload,
                            "completion_subscriber_ids",
                            input.completionSubscriberIds == null
                                    ? Collections.emptyList()
                                    : input.completionSubscriberIds);

                    return confirmed(
                            path,
                            payload,
                            reply -> {
                                Todo value = ResourceJson.todo(reply, "");
                                if (!value.content.equals(input.content))
                                    throw new IOException("Basecamp did not confirm creation");
                                return value;
                            });
                });
    }

    /** Bind createMessage with a persisted limit on possibly repeated sends. */
    public Mutation<CreateMessageInput, Message> createMessage() {
        return new LimitedCreation<>(
                client,
                "createMessage",
                "created",
                () -> new Message("", "", "", ""),
                input -> {
                    String path =
                            "/"
                                    + id(input.accountId)
                                    + "/message_boards/"
                                    + id(input.messageBoardId)
                                    + "/messages.json";
                    ObjectNode payload = JsonNodeFactory.instance.objectNode();
                    validateText(input.subject, input.content, 100000);
                    payload.put("subject", input.subject);
                    if (!input.content.isEmpty()) payload.put("content", input.content);
                    payload.put("status", input.publish ? "active" : "drafted");
                    if (input.subscriberIds != null)
                        putPeople(payload, "subscriptions", input.subscriberIds);
                    return confirmed(
                            path,
                            payload,
                            reply -> {
                                Message value = ResourceJson.message(reply, "");
                                if (!value.subject.equals(input.subject)
                                        || !value.status.equals(
                                                input.publish ? "active" : "drafted"))
                                    throw new IOException("Basecamp did not confirm creation");
                                return value;
                            });
                });
    }

    /** Bind createScheduleEntry with a persisted limit on possibly repeated sends. */
    public Mutation<CreateScheduleEntryInput, ScheduleEntry> createScheduleEntry() {
        return new LimitedCreation<>(
                client,
                "createScheduleEntry",
                "created",
                () -> new ScheduleEntry("", "", "", "", "", false, ""),
                input -> {
                    String path =
                            "/"
                                    + id(input.accountId)
                                    + "/schedules/"
                                    + id(input.scheduleId)
                                    + "/entries.json";
                    ObjectNode payload = JsonNodeFactory.instance.objectNode();
                    validateText(input.summary, input.description, 100000);
                    payload.put("summary", input.summary);
                    if (!input.description.isEmpty()) payload.put("description", input.description);
                    if (instant(input.endsAt, input.allDay)
                            .isBefore(instant(input.startsAt, input.allDay)))
                        throw new IllegalArgumentException("Invalid calendar interval");
                    payload.put("starts_at", input.startsAt)
                            .put("ends_at", input.endsAt)
                            .put("all_day", input.allDay)
                            .put("status", input.draft ? "drafted" : "active");
                    if (input.participantIds != null)
                        putPeople(payload, "participant_ids", input.participantIds);
                    return confirmed(
                            path,
                            payload,
                            reply -> {
                                ScheduleEntry value = ResourceJson.scheduleEntry(reply, "");
                                if (!value.summary.equals(input.summary))
                                    throw new IOException("Basecamp did not confirm creation");
                                return value;
                            });
                });
    }

    /** Bind enrollPerson with a persisted limit on possibly repeated sends. */
    public Mutation<EnrollPersonInput, EnrollmentResult> enrollPerson() {
        return new LimitedCreation<>(
                client,
                "enrollPerson",
                "enrolled",
                () -> new EnrollmentResult(new Person("", "", ""), ""),
                input -> {
                    String path = "/" + id(input.accountId) + "/account/enrollments/people.json";
                    ObjectNode payload = JsonNodeFactory.instance.objectNode();
                    validateText(input.name, "", 0);
                    if (!EnrollmentAddress.isValid(input.emailAddress))
                        throw new IllegalArgumentException("Invalid enrollment address");
                    payload.putArray("people")
                            .addObject()
                            .put("name", input.name)
                            .put("email_address", input.emailAddress);
                    if (input.projectIds != null && !input.projectIds.isEmpty())
                        putPeople(payload, "project_ids", input.projectIds);
                    if (input.notify != null) payload.put("notify", input.notify.booleanValue());
                    return confirmed(
                            path,
                            payload,
                            reply -> {
                                return ResourceJson.enrollment(reply, input.name);
                            });
                });
    }

    private static void validateText(String title, String description, int maximumDetailBytes) {
        if (title.matches("(?U)\\s*")
                || title.getBytes(StandardCharsets.UTF_8).length > 512
                || description.getBytes(StandardCharsets.UTF_8).length > maximumDetailBytes)
            throw new IllegalArgumentException("Invalid Basecamp replacement text");
    }

    private static Instant instant(String value, boolean allDay) {
        try {
            return ResourceJson.instant(value, allDay);
        } catch (IOException invalid) {
            throw new IllegalArgumentException("Invalid calendar date");
        }
    }

    private static void putDate(ObjectNode body, String name, String value) {
        if (!value.isEmpty()) {
            instant(value, true);
            body.put(name, value);
        }
    }

    private static void putPeople(ObjectNode body, String name, List<String> people) {
        if (people == null) throw new IllegalArgumentException("Missing Basecamp person list");
        ArrayNode ids = body.putArray(name);
        for (String person : people) ids.add(Long.parseLong(id(person)));
    }

    static final class Change<O> {
        final String path;
        final ObjectNode payload;
        final O value;
        final BasecampHttpClient.Decoder<O> acknowledgement;

        Change(String path, ObjectNode payload, O value) {
            this.path = path;
            this.payload = payload;
            this.value = value;
            this.acknowledgement = null;
        }

        Change(String path, ObjectNode payload, BasecampHttpClient.Decoder<O> acknowledgement) {
            this.path = path;
            this.payload = payload;
            this.value = null;
            this.acknowledgement = acknowledgement;
        }
    }

    private static <O> Change<O> confirmed(
            String path, ObjectNode payload, BasecampHttpClient.Decoder<O> acknowledgement) {
        return new Change<>(path, payload, acknowledgement);
    }

    private final class ResourceAction<I, O> implements Mutation<I, O> {
        final String operation, method, success;
        final MutationDefinition definition;
        final Supplier<O> empty;
        final Function<I, Change<O>> request;

        ResourceAction(
                String operation,
                String method,
                String success,
                Supplier<O> empty,
                Function<I, Change<O>> request) {
            this.operation = operation;
            this.method = method;
            this.success = success;
            this.empty = empty;
            this.request = request;
            this.definition = BasecampHttpClient.loadMutationDefinition(operation);
        }

        public MutationDefinition definition() {
            return definition;
        }

        public String idempotencyKey(CallId callId, I input) {
            return callId.toString();
        }

        public MutationAttempt<O> invoke(Call call, I input) throws InterruptedException {
            Change<O> change;
            try {
                change = request.apply(input);
            } catch (IllegalArgumentException invalid) {
                return failed(
                        "defect", FailureKind.VALIDATION, "Invalid Basecamp resource selection");
            }
            boolean repeated = call.getContext() != null && call.getContext().getAttempt() > 1;
            BasecampHttpClient.Response response;
            try {
                response =
                        client.exchange(
                                call,
                                method,
                                change.path,
                                change.payload == null
                                        ? null
                                        : change.payload
                                                .toString()
                                                .getBytes(java.nio.charset.StandardCharsets.UTF_8));
            } catch (BasecampHttpClient.ExchangeFailure failure) {
                if (failure.kind == FailureKind.AUTHENTICATION) {
                    if (repeated)
                        return retry(
                                FailureKind.TRANSPORT,
                                "An earlier Basecamp write remains unconfirmed",
                                Duration.ZERO);
                    return failed("defect", failure.kind, failure.getMessage());
                }
                return retry(failure.kind, failure.getMessage(), failure.delay);
            }
            if (response.status != (change.acknowledgement == null ? 204 : 200)) {
                if (repeated
                        || !WriteAcknowledgement.definiteRefusal(response.status, response.body))
                    return retry(
                            FailureKind.TRANSPORT,
                            "Basecamp write outcome is unknown",
                            Duration.ZERO);
                if (response.status == 404)
                    return failed(
                            "notFound", FailureKind.NOT_FOUND, "Basecamp resource does not exist");
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "Basecamp rejected the write");
            }
            if (change.acknowledgement != null) {
                if (WriteAcknowledgement.contradictory(response.body))
                    return retry(
                            FailureKind.PROTOCOL,
                            "Basecamp write response is contradictory",
                            Duration.ZERO);
                try {
                    return MutationAttempt.branch(
                            success, change.acknowledgement.decode(response.body), Receipt.empty());
                } catch (IOException malformed) {
                    return retry(
                            FailureKind.PROTOCOL,
                            "Basecamp did not confirm the replacement",
                            Duration.ZERO);
                }
            }
            if (response.body.length != 0)
                return retry(
                        FailureKind.PROTOCOL,
                        "Basecamp returned an unexpected acknowledgement body",
                        Duration.ZERO);
            return MutationAttempt.branch(success, change.value, Receipt.empty());
        }

        private MutationAttempt<O> failed(String branch, FailureKind kind, String message) {
            return MutationAttempt.branch(
                    branch,
                    empty.get(),
                    Receipt.empty(),
                    new Failure(kind, "basecamp", operation, message));
        }

        private MutationAttempt<O> retry(FailureKind kind, String message, Duration delay) {
            return MutationAttempt.retry(new Failure(kind, "basecamp", operation, message), delay);
        }
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.io.IOException;
import java.util.Collections;
import java.util.function.*;

/**
 * Basecamp 3 resource Queries bound to one project connection. Each Execute resolves the current
 * OAuth token.
 */
public final class ResourceQueries {
    private final BasecampQueryClient client;

    private ResourceQueries(BasecampQueryClient client) {
        this.client = client;
    }

    /** Bind the resource API origin, timeout, byte limit and credential storage from Dex Web. */
    public static ResourceQueries fromProject(LoadedProject project, String connectionName) {
        return new ResourceQueries(BasecampQueryClient.fromProject(project, connectionName, true));
    }

    /**
     * Supply a validated Basecamp resource origin, credential provider, transport and positive
     * response byte limit.
     */
    public ResourceQueries(
            CredentialProvider<BasecampCredentials> credentials,
            String apiBaseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this(new BasecampQueryClient(credentials, apiBaseUrl, transport, maxResponseBytes));
    }

    /** Bind the listProjects Query to this connection. */
    public Query<ListProjectsInput, ProjectsPage> listProjects() {
        return new ResourceQuery<>(
                "listProjects",
                false,
                input -> "/" + id(input.accountId) + "/projects.json",
                () -> new ProjectsPage(Collections.emptyList()),
                (body, input) -> new ProjectsPage(ResourceJson.listProjects(body)));
    }

    /** Bind the getProject Query to this connection. */
    public Query<GetProjectInput, Project> getProject() {
        return new ResourceQuery<>(
                "getProject",
                true,
                input -> "/" + id(input.accountId) + "/projects/" + id(input.projectId) + ".json",
                () -> new Project("", "", "", "", ""),
                (body, input) -> ResourceJson.project(body, input.projectId));
    }

    /** Bind the listTodos Query to this connection. */
    public Query<ListTodosInput, TodosPage> listTodos() {
        return new ResourceQuery<>(
                "listTodos",
                false,
                input ->
                        "/"
                                + id(input.accountId)
                                + "/todolists/"
                                + id(input.todoListId)
                                + "/todos.json",
                () -> new TodosPage(Collections.emptyList()),
                (body, input) -> new TodosPage(ResourceJson.listTodos(body)));
    }

    /** Bind the getTodo Query to this connection. */
    public Query<GetTodoInput, Todo> getTodo() {
        return new ResourceQuery<>(
                "getTodo",
                true,
                input -> "/" + id(input.accountId) + "/todos/" + id(input.todoId) + ".json",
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
                (body, input) -> ResourceJson.todo(body, input.todoId));
    }

    /** Bind the listPeople Query to this connection. */
    public Query<ListPeopleInput, PeoplePage> listPeople() {
        return new ResourceQuery<>(
                "listPeople",
                false,
                input -> "/" + id(input.accountId) + "/people.json",
                () -> new PeoplePage(Collections.emptyList()),
                (body, input) -> new PeoplePage(ResourceJson.listPeople(body)));
    }

    /** Bind the listProjectPeople Query to this connection. */
    public Query<ListProjectPeopleInput, PeoplePage> listProjectPeople() {
        return new ResourceQuery<>(
                "listProjectPeople",
                false,
                input ->
                        "/"
                                + id(input.accountId)
                                + "/projects/"
                                + id(input.projectId)
                                + "/people.json",
                () -> new PeoplePage(Collections.emptyList()),
                (body, input) -> new PeoplePage(ResourceJson.listPeople(body)));
    }

    /** Bind the getPerson Query to this connection. */
    public Query<GetPersonInput, Person> getPerson() {
        return new ResourceQuery<>(
                "getPerson",
                true,
                input -> "/" + id(input.accountId) + "/people/" + id(input.personId) + ".json",
                () -> new Person("", "", ""),
                (body, input) -> ResourceJson.person(body, input.personId));
    }

    /** Bind the listTodoLists Query to this connection. */
    public Query<ListTodoListsInput, TodoListsPage> listTodoLists() {
        return new ResourceQuery<>(
                "listTodoLists",
                false,
                input ->
                        "/"
                                + id(input.accountId)
                                + "/todosets/"
                                + id(input.todoSetId)
                                + "/todolists.json",
                () -> new TodoListsPage(Collections.emptyList()),
                (body, input) -> new TodoListsPage(ResourceJson.listTodoLists(body)));
    }

    /** Bind the getTodoList Query to this connection. */
    public Query<GetTodoListInput, TodoList> getTodoList() {
        return new ResourceQuery<>(
                "getTodoList",
                true,
                input -> "/" + id(input.accountId) + "/todolists/" + id(input.todoListId) + ".json",
                () -> new TodoList("", "", ""),
                (body, input) -> ResourceJson.todoList(body, input.todoListId));
    }

    /** Bind the listMessages Query to this connection. */
    public Query<ListMessagesInput, MessagesPage> listMessages() {
        return new ResourceQuery<>(
                "listMessages",
                false,
                input ->
                        "/"
                                + id(input.accountId)
                                + "/message_boards/"
                                + id(input.messageBoardId)
                                + "/messages.json",
                () -> new MessagesPage(Collections.emptyList()),
                (body, input) -> new MessagesPage(ResourceJson.listMessages(body)));
    }

    /** Bind the getMessage Query to this connection. */
    public Query<GetMessageInput, Message> getMessage() {
        return new ResourceQuery<>(
                "getMessage",
                true,
                input -> "/" + id(input.accountId) + "/messages/" + id(input.messageId) + ".json",
                () -> new Message("", "", "", ""),
                (body, input) -> ResourceJson.message(body, input.messageId));
    }

    /** Bind the listScheduleEntries Query to this connection. */
    public Query<ListScheduleEntriesInput, ScheduleEntriesPage> listScheduleEntries() {
        return new ResourceQuery<>(
                "listScheduleEntries",
                false,
                input ->
                        "/"
                                + id(input.accountId)
                                + "/schedules/"
                                + id(input.scheduleId)
                                + "/entries.json",
                () -> new ScheduleEntriesPage(Collections.emptyList()),
                (body, input) -> new ScheduleEntriesPage(ResourceJson.listScheduleEntries(body)));
    }

    /** Bind the getScheduleEntry Query to this connection. */
    public Query<GetScheduleEntryInput, ScheduleEntry> getScheduleEntry() {
        return new ResourceQuery<>(
                "getScheduleEntry",
                true,
                input ->
                        "/"
                                + id(input.accountId)
                                + "/schedule_entries/"
                                + id(input.entryId)
                                + ".json",
                () -> new ScheduleEntry("", "", "", "", "", false, ""),
                (body, input) -> ResourceJson.scheduleEntry(body, input.entryId));
    }

    private static String id(String value) {
        if (value == null || !value.matches("[1-9][0-9]{0,15}"))
            throw new IllegalArgumentException("Invalid Basecamp resource ID");
        return value;
    }

    private interface ResourceDecoder<I, O> {
        O decode(byte[] body, I input) throws IOException;
    }

    private final class ResourceQuery<I, O> implements Query<I, O> {
        private final QueryDefinition definition;
        private final BasecampQueryClient.Outcome<O> outcome;
        private final Function<I, String> path;
        private final ResourceDecoder<I, O> decoder;
        private final boolean singular;

        ResourceQuery(
                String name,
                boolean singular,
                Function<I, String> path,
                Supplier<O> empty,
                ResourceDecoder<I, O> decoder) {
            definition = BasecampQueryClient.loadDefinition(name);
            this.singular = singular;
            this.path = path;
            this.decoder = decoder;
            outcome = new BasecampQueryClient.Outcome<>(name, empty);
        }

        public QueryDefinition definition() {
            return definition;
        }

        public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
            String endpoint;
            try {
                endpoint = path.apply(input);
            } catch (IllegalArgumentException invalid) {
                return outcome.failed(
                        "defect", FailureKind.VALIDATION, "Invalid Basecamp resource ID");
            }
            return client.read(
                    call, endpoint, singular, outcome, body -> decoder.decode(body, input));
        }
    }
}

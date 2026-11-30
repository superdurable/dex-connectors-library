// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Basecamp resource Queries. */
public final class ResourceSteps {
    private ResourceSteps() {}

    /** Typed Step result carrying the ProjectsPage branch value, receipt and failure. */
    public static final class ProjectsPageResult extends QueryResult<ProjectsPage> {
        /** Restore a persisted Query result. */
        @JsonCreator
        public ProjectsPageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ProjectsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Step result carrying the Project branch value, receipt and failure. */
    public static final class ProjectResult extends QueryResult<Project> {
        /** Restore a persisted Query result. */
        @JsonCreator
        public ProjectResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Project value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Step result carrying the TodosPage branch value, receipt and failure. */
    public static final class TodosPageResult extends QueryResult<TodosPage> {
        /** Restore a persisted Query result. */
        @JsonCreator
        public TodosPageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TodosPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Step result carrying the Todo branch value, receipt and failure. */
    public static final class TodoResult extends QueryResult<Todo> {
        /** Restore a persisted Query result. */
        @JsonCreator
        public TodoResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Todo value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Step result carrying the PeoplePage branch value, receipt and failure. */
    public static final class PeoplePageResult extends QueryResult<PeoplePage> {
        /** Restore a persisted Query result. */
        @JsonCreator
        public PeoplePageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") PeoplePage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Step result carrying the Person branch value, receipt and failure. */
    public static final class PersonResult extends QueryResult<Person> {
        /** Restore a persisted Query result. */
        @JsonCreator
        public PersonResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Person value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Step result carrying the TodoListsPage branch value, receipt and failure. */
    public static final class TodoListsPageResult extends QueryResult<TodoListsPage> {
        /** Restore a persisted Query result. */
        @JsonCreator
        public TodoListsPageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TodoListsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Step result carrying the TodoList branch value, receipt and failure. */
    public static final class TodoListResult extends QueryResult<TodoList> {
        /** Restore a persisted Query result. */
        @JsonCreator
        public TodoListResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TodoList value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Step result carrying the MessagesPage branch value, receipt and failure. */
    public static final class MessagesPageResult extends QueryResult<MessagesPage> {
        /** Restore a persisted Query result. */
        @JsonCreator
        public MessagesPageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") MessagesPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Step result carrying the Message branch value, receipt and failure. */
    public static final class MessageResult extends QueryResult<Message> {
        /** Restore a persisted Query result. */
        @JsonCreator
        public MessageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Message value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Step result carrying the ScheduleEntriesPage branch value, receipt and failure. */
    public static final class ScheduleEntriesPageResult extends QueryResult<ScheduleEntriesPage> {
        /** Restore a persisted Query result. */
        @JsonCreator
        public ScheduleEntriesPageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ScheduleEntriesPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Step result carrying the ScheduleEntry branch value, receipt and failure. */
    public static final class ScheduleEntryResult extends QueryResult<ScheduleEntry> {
        /** Restore a persisted Query result. */
        @JsonCreator
        public ScheduleEntryResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ScheduleEntry value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Configure the listProjects Step with its connection, input mapping and branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListProjectsInput, ProjectsPage, ProjectsPageResult>
                    newListProjectsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListProjectsInput, ProjectsPage> operation,
                            ConnectionRef connection,
                            Function<I, ListProjectsInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ProjectsPageResult::new);
    }

    /** Configure the getProject Step with its connection, input mapping and branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetProjectInput, Project, ProjectResult> newGetProjectStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetProjectInput, Project> operation,
                    ConnectionRef connection,
                    Function<I, GetProjectInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ProjectResult::new);
    }

    /** Configure the listTodos Step with its connection, input mapping and branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListTodosInput, TodosPage, TodosPageResult> newListTodosStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<ListTodosInput, TodosPage> operation,
                    ConnectionRef connection,
                    Function<I, ListTodosInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                TodosPageResult::new);
    }

    /** Configure the getTodo Step with its connection, input mapping and branch targets. */
    public static <I> QueryStep.ConfigBuilder<I, GetTodoInput, Todo, TodoResult> newGetTodoStep(
            String stepType,
            Class<I> inputType,
            StepAnnotations annotations,
            Query<GetTodoInput, Todo> operation,
            ConnectionRef connection,
            Function<I, GetTodoInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return QueryStep.newConfig(
                stepType, inputType, annotations, operation, connection, mapInput, TodoResult::new);
    }

    /** Configure the listPeople Step with its connection, input mapping and branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListPeopleInput, PeoplePage, PeoplePageResult>
                    newListPeopleStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListPeopleInput, PeoplePage> operation,
                            ConnectionRef connection,
                            Function<I, ListPeopleInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                PeoplePageResult::new);
    }

    /**
     * Configure the listProjectPeople Step with its connection, input mapping and branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, ListProjectPeopleInput, PeoplePage, PeoplePageResult>
                    newListProjectPeopleStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListProjectPeopleInput, PeoplePage> operation,
                            ConnectionRef connection,
                            Function<I, ListProjectPeopleInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                PeoplePageResult::new);
    }

    /** Configure the getPerson Step with its connection, input mapping and branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetPersonInput, Person, PersonResult> newGetPersonStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetPersonInput, Person> operation,
                    ConnectionRef connection,
                    Function<I, GetPersonInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                PersonResult::new);
    }

    /** Configure the listTodoLists Step with its connection, input mapping and branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListTodoListsInput, TodoListsPage, TodoListsPageResult>
                    newListTodoListsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListTodoListsInput, TodoListsPage> operation,
                            ConnectionRef connection,
                            Function<I, ListTodoListsInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                TodoListsPageResult::new);
    }

    /** Configure the getTodoList Step with its connection, input mapping and branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetTodoListInput, TodoList, TodoListResult>
                    newGetTodoListStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetTodoListInput, TodoList> operation,
                            ConnectionRef connection,
                            Function<I, GetTodoListInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                TodoListResult::new);
    }

    /** Configure the listMessages Step with its connection, input mapping and branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListMessagesInput, MessagesPage, MessagesPageResult>
                    newListMessagesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListMessagesInput, MessagesPage> operation,
                            ConnectionRef connection,
                            Function<I, ListMessagesInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                MessagesPageResult::new);
    }

    /** Configure the getMessage Step with its connection, input mapping and branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetMessageInput, Message, MessageResult> newGetMessageStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetMessageInput, Message> operation,
                    ConnectionRef connection,
                    Function<I, GetMessageInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                MessageResult::new);
    }

    /**
     * Configure the listScheduleEntries Step with its connection, input mapping and branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListScheduleEntriesInput,
                            ScheduleEntriesPage,
                            ScheduleEntriesPageResult>
                    newListScheduleEntriesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListScheduleEntriesInput, ScheduleEntriesPage> operation,
                            ConnectionRef connection,
                            Function<I, ListScheduleEntriesInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ScheduleEntriesPageResult::new);
    }

    /**
     * Configure the getScheduleEntry Step with its connection, input mapping and branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, GetScheduleEntryInput, ScheduleEntry, ScheduleEntryResult>
                    newGetScheduleEntryStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetScheduleEntryInput, ScheduleEntry> operation,
                            ConnectionRef connection,
                            Function<I, GetScheduleEntryInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ScheduleEntryResult::new);
    }
}

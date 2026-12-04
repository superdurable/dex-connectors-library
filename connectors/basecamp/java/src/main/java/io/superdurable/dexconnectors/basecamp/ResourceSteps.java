// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Basecamp resource Queries and Mutations. */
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

    /** Typed Dex result for a ProjectActionResult acknowledgement. */
    public static final class ProjectActionResultBranch
            extends MutationResult<ProjectActionResult> {
        /** Restore the acknowledged branch and receipt. */
        @JsonCreator
        public ProjectActionResultBranch(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ProjectActionResult value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Dex result for a MessageActionResult acknowledgement. */
    public static final class MessageActionResultBranch
            extends MutationResult<MessageActionResult> {
        /** Restore the acknowledged branch and receipt. */
        @JsonCreator
        public MessageActionResultBranch(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") MessageActionResult value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Dex result for a TodoActionResult acknowledgement. */
    public static final class TodoActionResultBranch extends MutationResult<TodoActionResult> {
        /** Restore the acknowledged branch and receipt. */
        @JsonCreator
        public TodoActionResultBranch(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TodoActionResult value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Dex result for a TodoListActionResult acknowledgement. */
    public static final class TodoListActionResultBranch
            extends MutationResult<TodoListActionResult> {
        /** Restore the acknowledged branch and receipt. */
        @JsonCreator
        public TodoListActionResultBranch(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TodoListActionResult value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Dex result for a ScheduleEntryActionResult acknowledgement. */
    public static final class ScheduleEntryActionResultBranch
            extends MutationResult<ScheduleEntryActionResult> {
        /** Restore the acknowledged branch and receipt. */
        @JsonCreator
        public ScheduleEntryActionResultBranch(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ScheduleEntryActionResult value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Configure the archiveProject Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, GetProjectInput, ProjectActionResult, ProjectActionResultBranch>
                    newArchiveProjectStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<GetProjectInput, ProjectActionResult> operation,
                            ConnectionRef connection,
                            Function<I, GetProjectInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ProjectActionResultBranch::new);
    }

    /**
     * Configure the unarchiveProject Step with the application's connection, input mapping and
     * branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, GetProjectInput, ProjectActionResult, ProjectActionResultBranch>
                    newUnarchiveProjectStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<GetProjectInput, ProjectActionResult> operation,
                            ConnectionRef connection,
                            Function<I, GetProjectInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ProjectActionResultBranch::new);
    }

    /**
     * Configure the trashProject Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, GetProjectInput, ProjectActionResult, ProjectActionResultBranch>
                    newTrashProjectStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<GetProjectInput, ProjectActionResult> operation,
                            ConnectionRef connection,
                            Function<I, GetProjectInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ProjectActionResultBranch::new);
    }

    /**
     * Configure the pinMessage Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, GetMessageInput, MessageActionResult, MessageActionResultBranch>
                    newPinMessageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<GetMessageInput, MessageActionResult> operation,
                            ConnectionRef connection,
                            Function<I, GetMessageInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                MessageActionResultBranch::new);
    }

    /**
     * Configure the unpinMessage Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, GetMessageInput, MessageActionResult, MessageActionResultBranch>
                    newUnpinMessageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<GetMessageInput, MessageActionResult> operation,
                            ConnectionRef connection,
                            Function<I, GetMessageInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                MessageActionResultBranch::new);
    }

    /**
     * Configure the trashMessage Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, GetMessageInput, MessageActionResult, MessageActionResultBranch>
                    newTrashMessageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<GetMessageInput, MessageActionResult> operation,
                            ConnectionRef connection,
                            Function<I, GetMessageInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                MessageActionResultBranch::new);
    }

    /**
     * Configure the completeTodo Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<I, GetTodoInput, TodoActionResult, TodoActionResultBranch>
                    newCompleteTodoStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<GetTodoInput, TodoActionResult> operation,
                            ConnectionRef connection,
                            Function<I, GetTodoInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                TodoActionResultBranch::new);
    }

    /**
     * Configure the uncompleteTodo Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<I, GetTodoInput, TodoActionResult, TodoActionResultBranch>
                    newUncompleteTodoStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<GetTodoInput, TodoActionResult> operation,
                            ConnectionRef connection,
                            Function<I, GetTodoInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                TodoActionResultBranch::new);
    }

    /**
     * Configure the trashTodo Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<I, GetTodoInput, TodoActionResult, TodoActionResultBranch>
                    newTrashTodoStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<GetTodoInput, TodoActionResult> operation,
                            ConnectionRef connection,
                            Function<I, GetTodoInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                TodoActionResultBranch::new);
    }

    /**
     * Configure the trashTodoList Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, GetTodoListInput, TodoListActionResult, TodoListActionResultBranch>
                    newTrashTodoListStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<GetTodoListInput, TodoListActionResult> operation,
                            ConnectionRef connection,
                            Function<I, GetTodoListInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                TodoListActionResultBranch::new);
    }

    /**
     * Configure the trashScheduleEntry Step with the application's connection, input mapping and
     * branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            GetScheduleEntryInput,
                            ScheduleEntryActionResult,
                            ScheduleEntryActionResultBranch>
                    newTrashScheduleEntryStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<GetScheduleEntryInput, ScheduleEntryActionResult> operation,
                            ConnectionRef connection,
                            Function<I, GetScheduleEntryInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ScheduleEntryActionResultBranch::new);
    }

    /**
     * Configure the repositionTodo Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, RepositionTodoInput, TodoActionResult, TodoActionResultBranch>
                    newRepositionTodoStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<RepositionTodoInput, TodoActionResult> operation,
                            ConnectionRef connection,
                            Function<I, RepositionTodoInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                TodoActionResultBranch::new);
    }

    /**
     * Configure the repositionTodoList Step with the application's connection, input mapping and
     * branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            RepositionTodoListInput,
                            TodoListActionResult,
                            TodoListActionResultBranch>
                    newRepositionTodoListStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<RepositionTodoListInput, TodoListActionResult> operation,
                            ConnectionRef connection,
                            Function<I, RepositionTodoListInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                TodoListActionResultBranch::new);
    }

    /** Typed Dex result for a Project acknowledgement. */
    public static final class ProjectBranch extends MutationResult<Project> {
        /** Restore the acknowledged branch and receipt. */
        @JsonCreator
        public ProjectBranch(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Project value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Dex result for a TodoList acknowledgement. */
    public static final class TodoListBranch extends MutationResult<TodoList> {
        /** Restore the acknowledged branch and receipt. */
        @JsonCreator
        public TodoListBranch(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TodoList value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Dex result for a Message acknowledgement. */
    public static final class MessageBranch extends MutationResult<Message> {
        /** Restore the acknowledged branch and receipt. */
        @JsonCreator
        public MessageBranch(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Message value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Dex result for a ProjectPersonAccessResult acknowledgement. */
    public static final class ProjectPersonAccessResultBranch
            extends MutationResult<ProjectPersonAccessResult> {
        /** Restore the acknowledged branch and receipt. */
        @JsonCreator
        public ProjectPersonAccessResultBranch(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ProjectPersonAccessResult value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Dex result for a Todo acknowledgement. */
    public static final class TodoBranch extends MutationResult<Todo> {
        /** Restore the acknowledged branch and receipt. */
        @JsonCreator
        public TodoBranch(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Todo value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Typed Dex result for a ScheduleEntry acknowledgement. */
    public static final class ScheduleEntryBranch extends MutationResult<ScheduleEntry> {
        /** Restore the acknowledged branch and receipt. */
        @JsonCreator
        public ScheduleEntryBranch(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ScheduleEntry value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Configure the updateProject Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateProjectInput, Project, ProjectBranch>
                    newUpdateProjectStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateProjectInput, Project> operation,
                            ConnectionRef connection,
                            Function<I, UpdateProjectInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ProjectBranch::new);
    }

    /**
     * Configure the updateTodoList Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateTodoListInput, TodoList, TodoListBranch>
                    newUpdateTodoListStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateTodoListInput, TodoList> operation,
                            ConnectionRef connection,
                            Function<I, UpdateTodoListInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                TodoListBranch::new);
    }

    /**
     * Configure the updateMessage Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateMessageInput, Message, MessageBranch>
                    newUpdateMessageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateMessageInput, Message> operation,
                            ConnectionRef connection,
                            Function<I, UpdateMessageInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                MessageBranch::new);
    }

    /**
     * Configure the publishMessage Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<I, GetMessageInput, Message, MessageBranch>
                    newPublishMessageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<GetMessageInput, Message> operation,
                            ConnectionRef connection,
                            Function<I, GetMessageInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                MessageBranch::new);
    }

    /**
     * Configure the grantProjectAccess Step with the application's connection, input mapping and
     * branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            ProjectPersonAccessInput,
                            ProjectPersonAccessResult,
                            ProjectPersonAccessResultBranch>
                    newGrantProjectAccessStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<ProjectPersonAccessInput, ProjectPersonAccessResult> operation,
                            ConnectionRef connection,
                            Function<I, ProjectPersonAccessInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ProjectPersonAccessResultBranch::new);
    }

    /**
     * Configure the revokeProjectAccess Step with the application's connection, input mapping and
     * branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            ProjectPersonAccessInput,
                            ProjectPersonAccessResult,
                            ProjectPersonAccessResultBranch>
                    newRevokeProjectAccessStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<ProjectPersonAccessInput, ProjectPersonAccessResult> operation,
                            ConnectionRef connection,
                            Function<I, ProjectPersonAccessInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ProjectPersonAccessResultBranch::new);
    }

    /**
     * Configure the updateTodo Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateTodoInput, Todo, TodoBranch> newUpdateTodoStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Mutation<UpdateTodoInput, Todo> operation,
                    ConnectionRef connection,
                    Function<I, UpdateTodoInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType, inputType, annotations, operation, connection, mapInput, TodoBranch::new);
    }

    /**
     * Configure the updateScheduleEntry Step with the application's connection, input mapping and
     * branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, UpdateScheduleEntryInput, ScheduleEntry, ScheduleEntryBranch>
                    newUpdateScheduleEntryStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateScheduleEntryInput, ScheduleEntry> operation,
                            ConnectionRef connection,
                            Function<I, UpdateScheduleEntryInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ScheduleEntryBranch::new);
    }

    /** Typed Dex result for a EnrollmentResult acknowledgement. */
    public static final class EnrollmentResultBranch extends MutationResult<EnrollmentResult> {
        /** Restore the acknowledged branch and receipt. */
        @JsonCreator
        public EnrollmentResultBranch(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EnrollmentResult value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Configure the createProject Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateProjectInput, Project, ProjectBranch>
                    newCreateProjectStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateProjectInput, Project> operation,
                            ConnectionRef connection,
                            Function<I, CreateProjectInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ProjectBranch::new);
    }

    /**
     * Configure the createTodoList Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateTodoListInput, TodoList, TodoListBranch>
                    newCreateTodoListStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateTodoListInput, TodoList> operation,
                            ConnectionRef connection,
                            Function<I, CreateTodoListInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                TodoListBranch::new);
    }

    /**
     * Configure the createTodo Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateTodoInput, Todo, TodoBranch> newCreateTodoStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Mutation<CreateTodoInput, Todo> operation,
                    ConnectionRef connection,
                    Function<I, CreateTodoInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType, inputType, annotations, operation, connection, mapInput, TodoBranch::new);
    }

    /**
     * Configure the createMessage Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateMessageInput, Message, MessageBranch>
                    newCreateMessageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateMessageInput, Message> operation,
                            ConnectionRef connection,
                            Function<I, CreateMessageInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                MessageBranch::new);
    }

    /**
     * Configure the createScheduleEntry Step with the application's connection, input mapping and
     * branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, CreateScheduleEntryInput, ScheduleEntry, ScheduleEntryBranch>
                    newCreateScheduleEntryStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateScheduleEntryInput, ScheduleEntry> operation,
                            ConnectionRef connection,
                            Function<I, CreateScheduleEntryInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ScheduleEntryBranch::new);
    }

    /**
     * Configure the enrollPerson Step with the application's connection, input mapping and branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, EnrollPersonInput, EnrollmentResult, EnrollmentResultBranch>
                    newEnrollPersonStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<EnrollPersonInput, EnrollmentResult> operation,
                            ConnectionRef connection,
                            Function<I, EnrollPersonInput> mapInput) {
        if (!"basecamp".equals(connection.getProvider()))
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                EnrollmentResultBranch::new);
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import com.fasterxml.jackson.annotation.*;

import java.util.Collections;
import java.util.List;

/** Inputs and results for Basecamp resource Queries and Mutations. */
public final class ResourceModels {
    private ResourceModels() {}

    /** ListProjectsInput identifies the Basecamp account. */
    public static final class ListProjectsInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** Construct the ListProjectsInput wire value. */
        @JsonCreator
        public ListProjectsInput(@JsonProperty("accountId") String accountId) {
            this.accountId = accountId == null ? "" : accountId;
        }
    }

    /** GetProjectInput identifies one project in an account. */
    public static final class GetProjectInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** ProjectID comes from listProjects. */
        public final String projectId;

        /** Construct the GetProjectInput wire value. */
        @JsonCreator
        public GetProjectInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("projectId") String projectId) {
            this.accountId = accountId == null ? "" : accountId;
            this.projectId = projectId == null ? "" : projectId;
        }
    }

    /** ListTodosInput identifies a to-do list in an account. */
    public static final class ListTodosInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** TodoListID comes from the project's to-do set. */
        public final String todoListId;

        /** Construct the ListTodosInput wire value. */
        @JsonCreator
        public ListTodosInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("todoListId") String todoListId) {
            this.accountId = accountId == null ? "" : accountId;
            this.todoListId = todoListId == null ? "" : todoListId;
        }
    }

    /** GetTodoInput identifies one to-do in an account. */
    public static final class GetTodoInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** TodoID comes from a to-do list or another Basecamp result. */
        public final String todoId;

        /** Construct the GetTodoInput wire value. */
        @JsonCreator
        public GetTodoInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("todoId") String todoId) {
            this.accountId = accountId == null ? "" : accountId;
            this.todoId = todoId == null ? "" : todoId;
        }
    }

    /** ListPeopleInput selects one account's people. */
    public static final class ListPeopleInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** Construct the ListPeopleInput wire value. */
        @JsonCreator
        public ListPeopleInput(@JsonProperty("accountId") String accountId) {
            this.accountId = accountId == null ? "" : accountId;
        }
    }

    /** ListProjectPeopleInput selects one project's active people. */
    public static final class ListProjectPeopleInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** ProjectID comes from listProjects. */
        public final String projectId;

        /** Construct the ListProjectPeopleInput wire value. */
        @JsonCreator
        public ListProjectPeopleInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("projectId") String projectId) {
            this.accountId = accountId == null ? "" : accountId;
            this.projectId = projectId == null ? "" : projectId;
        }
    }

    /** GetPersonInput identifies one person. */
    public static final class GetPersonInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** PersonID comes from listPeople or project membership. */
        public final String personId;

        /** Construct the GetPersonInput wire value. */
        @JsonCreator
        public GetPersonInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("personId") String personId) {
            this.accountId = accountId == null ? "" : accountId;
            this.personId = personId == null ? "" : personId;
        }
    }

    /** ListTodoListsInput identifies a to-do set. */
    public static final class ListTodoListsInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** TodoSetID comes from getProject or the project dock. */
        public final String todoSetId;

        /** Construct the ListTodoListsInput wire value. */
        @JsonCreator
        public ListTodoListsInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("todoSetId") String todoSetId) {
            this.accountId = accountId == null ? "" : accountId;
            this.todoSetId = todoSetId == null ? "" : todoSetId;
        }
    }

    /** GetTodoListInput identifies one to-do list. */
    public static final class GetTodoListInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** TodoListID comes from listTodoLists or a Basecamp URL. */
        public final String todoListId;

        /** Construct the GetTodoListInput wire value. */
        @JsonCreator
        public GetTodoListInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("todoListId") String todoListId) {
            this.accountId = accountId == null ? "" : accountId;
            this.todoListId = todoListId == null ? "" : todoListId;
        }
    }

    /** ListMessagesInput identifies one message board. */
    public static final class ListMessagesInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** MessageBoardID comes from getProject's dock. */
        public final String messageBoardId;

        /** Construct the ListMessagesInput wire value. */
        @JsonCreator
        public ListMessagesInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("messageBoardId") String messageBoardId) {
            this.accountId = accountId == null ? "" : accountId;
            this.messageBoardId = messageBoardId == null ? "" : messageBoardId;
        }
    }

    /** GetMessageInput identifies one message. */
    public static final class GetMessageInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** MessageID comes from listMessages or a Basecamp URL. */
        public final String messageId;

        /** Construct the GetMessageInput wire value. */
        @JsonCreator
        public GetMessageInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("messageId") String messageId) {
            this.accountId = accountId == null ? "" : accountId;
            this.messageId = messageId == null ? "" : messageId;
        }
    }

    /** ListScheduleEntriesInput identifies one project calendar. */
    public static final class ListScheduleEntriesInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** ScheduleID comes from getProject's dock. */
        public final String scheduleId;

        /** Construct the ListScheduleEntriesInput wire value. */
        @JsonCreator
        public ListScheduleEntriesInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("scheduleId") String scheduleId) {
            this.accountId = accountId == null ? "" : accountId;
            this.scheduleId = scheduleId == null ? "" : scheduleId;
        }
    }

    /** GetScheduleEntryInput identifies one calendar entry. */
    public static final class GetScheduleEntryInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** EntryID comes from listScheduleEntries or a Basecamp URL. */
        public final String entryId;

        /** Construct the GetScheduleEntryInput wire value. */
        @JsonCreator
        public GetScheduleEntryInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("entryId") String entryId) {
            this.accountId = accountId == null ? "" : accountId;
            this.entryId = entryId == null ? "" : entryId;
        }
    }

    /** Project contains a Basecamp project identity and name. */
    public static final class Project {
        /** ID is the numeric project ID. */
        public final String id;

        /** Name is the current project name. */
        public final String name;

        /** TodoSetID identifies the project's to-do set from its dock, when present. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String todoSetId;

        /** MessageBoardID identifies the project's message board from its dock, when present. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String messageBoardId;

        /** ScheduleID identifies the project's calendar from its dock, when present. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String scheduleId;

        /** Construct the Project wire value. */
        @JsonCreator
        public Project(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("todoSetId") String todoSetId,
                @JsonProperty("messageBoardId") String messageBoardId,
                @JsonProperty("scheduleId") String scheduleId) {
            this.id = id == null ? "" : id;
            this.name = name == null ? "" : name;
            this.todoSetId = todoSetId == null ? "" : todoSetId;
            this.messageBoardId = messageBoardId == null ? "" : messageBoardId;
            this.scheduleId = scheduleId == null ? "" : scheduleId;
        }
    }

    /** ProjectsPage contains one provider page of active projects. */
    public static final class ProjectsPage {
        /** Projects are the visible projects on this page. */
        public final List<Project> projects;

        /** Construct the ProjectsPage wire value. */
        @JsonCreator
        public ProjectsPage(@JsonProperty("projects") List<Project> projects) {
            this.projects = projects == null ? Collections.emptyList() : projects;
        }
    }

    /** Todo contains a Basecamp to-do identity and completion state. */
    public static final class Todo {
        /** ID is the numeric to-do ID. */
        public final String id;

        /** Content is the to-do title. */
        public final String content;

        /** Completed reports whether the to-do is complete. */
        public final boolean completed;

        /** Description is provider rich text for the to-do. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String description;

        /** DueOn is the optional ISO date due date. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String dueOn;

        /** StartsOn is the optional ISO start date. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String startsOn;

        /** AssigneeIDs are the people assigned to this to-do. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final List<String> assigneeIds;

        /** CompletionSubscriberIDs are people notified at completion. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final List<String> completionSubscriberIds;

        /** Construct the Todo wire value. */
        @JsonCreator
        public Todo(
                @JsonProperty("id") String id,
                @JsonProperty("content") String content,
                @JsonProperty("completed") boolean completed,
                @JsonProperty("description") String description,
                @JsonProperty("dueOn") String dueOn,
                @JsonProperty("startsOn") String startsOn,
                @JsonProperty("assigneeIds") List<String> assigneeIds,
                @JsonProperty("completionSubscriberIds") List<String> completionSubscriberIds) {
            this.id = id == null ? "" : id;
            this.content = content == null ? "" : content;
            this.completed = completed;
            this.description = description == null ? "" : description;
            this.dueOn = dueOn == null ? "" : dueOn;
            this.startsOn = startsOn == null ? "" : startsOn;
            this.assigneeIds = assigneeIds == null ? Collections.emptyList() : assigneeIds;
            this.completionSubscriberIds =
                    completionSubscriberIds == null
                            ? Collections.emptyList()
                            : completionSubscriberIds;
        }
    }

    /** TodosPage contains one provider page of pending to-dos. */
    public static final class TodosPage {
        /** Todos are the visible to-dos on this page. */
        public final List<Todo> todos;

        /** Construct the TodosPage wire value. */
        @JsonCreator
        public TodosPage(@JsonProperty("todos") List<Todo> todos) {
            this.todos = todos == null ? Collections.emptyList() : todos;
        }
    }

    /** Person contains a Basecamp person identity and visible profile fields. */
    public static final class Person {
        /** ID is the numeric person ID. */
        public final String id;

        /** Name is the person's display name. */
        public final String name;

        /** EmailAddress may be redacted by Basecamp for non-admin callers. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String emailAddress;

        /** Construct the Person wire value. */
        @JsonCreator
        public Person(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("emailAddress") String emailAddress) {
            this.id = id == null ? "" : id;
            this.name = name == null ? "" : name;
            this.emailAddress = emailAddress == null ? "" : emailAddress;
        }
    }

    /** PeoplePage contains one provider page of people. */
    public static final class PeoplePage {
        /** People are visible to the authorized identity. */
        public final List<Person> people;

        /** Construct the PeoplePage wire value. */
        @JsonCreator
        public PeoplePage(@JsonProperty("people") List<Person> people) {
            this.people = people == null ? Collections.emptyList() : people;
        }
    }

    /** TodoList contains one Basecamp to-do list identity and display fields. */
    public static final class TodoList {
        /** ID is the numeric to-do list ID. */
        public final String id;

        /** Name is the to-do list title. */
        public final String name;

        /** Description is optional rich text. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String description;

        /** Construct the TodoList wire value. */
        @JsonCreator
        public TodoList(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("description") String description) {
            this.id = id == null ? "" : id;
            this.name = name == null ? "" : name;
            this.description = description == null ? "" : description;
        }
    }

    /** TodoListsPage contains one provider page of to-do lists. */
    public static final class TodoListsPage {
        /** TodoLists are the visible lists on this page. */
        public final List<TodoList> todoLists;

        /** Construct the TodoListsPage wire value. */
        @JsonCreator
        public TodoListsPage(@JsonProperty("todoLists") List<TodoList> todoLists) {
            this.todoLists = todoLists == null ? Collections.emptyList() : todoLists;
        }
    }

    /** Message contains one Basecamp message identity and display content. */
    public static final class Message {
        /** ID is the numeric message ID. */
        public final String id;

        /** Subject is the message title. */
        public final String subject;

        /** Content is provider rich text. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String content;

        /** Status is drafted or active. */
        public final String status;

        /** Construct the Message wire value. */
        @JsonCreator
        public Message(
                @JsonProperty("id") String id,
                @JsonProperty("subject") String subject,
                @JsonProperty("content") String content,
                @JsonProperty("status") String status) {
            this.id = id == null ? "" : id;
            this.subject = subject == null ? "" : subject;
            this.content = content == null ? "" : content;
            this.status = status == null ? "" : status;
        }
    }

    /** MessagesPage contains one provider page of messages. */
    public static final class MessagesPage {
        /** Messages are active posts on this page. */
        public final List<Message> messages;

        /** Construct the MessagesPage wire value. */
        @JsonCreator
        public MessagesPage(@JsonProperty("messages") List<Message> messages) {
            this.messages = messages == null ? Collections.emptyList() : messages;
        }
    }

    /** ScheduleEntry contains one Basecamp calendar entry. */
    public static final class ScheduleEntry {
        /** ID is the numeric entry ID. */
        public final String id;

        /** Summary is the entry title. */
        public final String summary;

        /** Description is optional rich text. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String description;

        /** StartsAt is an ISO 8601 date-time or all-day date. */
        public final String startsAt;

        /** EndsAt is an ISO 8601 date-time or all-day date. */
        public final String endsAt;

        /** AllDay reports whether only dates carry meaning. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final boolean allDay;

        /** Status is active or drafted. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String status;

        /** Construct the ScheduleEntry wire value. */
        @JsonCreator
        public ScheduleEntry(
                @JsonProperty("id") String id,
                @JsonProperty("summary") String summary,
                @JsonProperty("description") String description,
                @JsonProperty("startsAt") String startsAt,
                @JsonProperty("endsAt") String endsAt,
                @JsonProperty("allDay") boolean allDay,
                @JsonProperty("status") String status) {
            this.id = id == null ? "" : id;
            this.summary = summary == null ? "" : summary;
            this.description = description == null ? "" : description;
            this.startsAt = startsAt == null ? "" : startsAt;
            this.endsAt = endsAt == null ? "" : endsAt;
            this.allDay = allDay;
            this.status = status == null ? "" : status;
        }
    }

    /** ScheduleEntriesPage contains one provider page of calendar entries. */
    public static final class ScheduleEntriesPage {
        /** Entries are visible calendar entries on this page. */
        public final List<ScheduleEntry> entries;

        /** Construct the ScheduleEntriesPage wire value. */
        @JsonCreator
        public ScheduleEntriesPage(@JsonProperty("entries") List<ScheduleEntry> entries) {
            this.entries = entries == null ? Collections.emptyList() : entries;
        }
    }

    /** RepositionTodoInput sets one to-do's absolute position and optional new parent. */
    public static final class RepositionTodoInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** TodoID comes from getTodo or listTodos. */
        public final String todoId;

        /** Position is one or greater. */
        public final long position;

        /**
         * ParentID is a to-do list or to-do set ID in the same project; blank retains the parent.
         */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String parentId;

        /** Construct the RepositionTodoInput wire value. */
        @JsonCreator
        public RepositionTodoInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("todoId") String todoId,
                @JsonProperty("position") long position,
                @JsonProperty("parentId") String parentId) {
            this.accountId = accountId == null ? "" : accountId;
            this.todoId = todoId == null ? "" : todoId;
            this.position = position;
            this.parentId = parentId == null ? "" : parentId;
        }
    }

    /** RepositionTodoListInput sets a list's one-based position. */
    public static final class RepositionTodoListInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** TodoListID comes from listTodoLists. */
        public final String todoListId;

        /** Position counts incomplete lists and starts at one. */
        public final long position;

        /** Construct the RepositionTodoListInput wire value. */
        @JsonCreator
        public RepositionTodoListInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("todoListId") String todoListId,
                @JsonProperty("position") long position) {
            this.accountId = accountId == null ? "" : accountId;
            this.todoListId = todoListId == null ? "" : todoListId;
            this.position = position;
        }
    }

    /** ProjectActionResult identifies the project and its requested status. */
    public static final class ProjectActionResult {
        /** ProjectID is the selected project. */
        public final String projectId;

        /** Status is archived, active, or trashed. */
        public final String status;

        /** Construct the ProjectActionResult wire value. */
        @JsonCreator
        public ProjectActionResult(
                @JsonProperty("projectId") String projectId,
                @JsonProperty("status") String status) {
            this.projectId = projectId == null ? "" : projectId;
            this.status = status == null ? "" : status;
        }
    }

    /** MessageActionResult identifies a message and applied state change. */
    public static final class MessageActionResult {
        /** MessageID is the selected message. */
        public final String messageId;

        /** Status names the applied action. */
        public final String status;

        /** Construct the MessageActionResult wire value. */
        @JsonCreator
        public MessageActionResult(
                @JsonProperty("messageId") String messageId,
                @JsonProperty("status") String status) {
            this.messageId = messageId == null ? "" : messageId;
            this.status = status == null ? "" : status;
        }
    }

    /** TodoActionResult identifies the to-do and requested state change. */
    public static final class TodoActionResult {
        /** TodoID is the selected to-do. */
        public final String todoId;

        /** Status names the applied action. */
        public final String status;

        /** Construct the TodoActionResult wire value. */
        @JsonCreator
        public TodoActionResult(
                @JsonProperty("todoId") String todoId, @JsonProperty("status") String status) {
            this.todoId = todoId == null ? "" : todoId;
            this.status = status == null ? "" : status;
        }
    }

    /** TodoListActionResult identifies the list and applied action. */
    public static final class TodoListActionResult {
        /** TodoListID is the selected to-do list. */
        public final String todoListId;

        /** Status names the applied action. */
        public final String status;

        /** Construct the TodoListActionResult wire value. */
        @JsonCreator
        public TodoListActionResult(
                @JsonProperty("todoListId") String todoListId,
                @JsonProperty("status") String status) {
            this.todoListId = todoListId == null ? "" : todoListId;
            this.status = status == null ? "" : status;
        }
    }

    /** ScheduleEntryActionResult identifies the entry and applied action. */
    public static final class ScheduleEntryActionResult {
        /** EntryID is the selected entry. */
        public final String entryId;

        /** Status names the applied action. */
        public final String status;

        /** Construct the ScheduleEntryActionResult wire value. */
        @JsonCreator
        public ScheduleEntryActionResult(
                @JsonProperty("entryId") String entryId, @JsonProperty("status") String status) {
            this.entryId = entryId == null ? "" : entryId;
            this.status = status == null ? "" : status;
        }
    }

    /** UpdateProjectInput replaces the selected project's name and description. */
    public static final class UpdateProjectInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** ProjectID comes from listProjects. */
        public final String projectId;

        /** Name is the non-blank replacement name. */
        public final String name;

        /** Description replaces the existing description; blank clears it. */
        public final String description;

        /** Construct the UpdateProjectInput wire value. */
        @JsonCreator
        public UpdateProjectInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("projectId") String projectId,
                @JsonProperty("name") String name,
                @JsonProperty("description") String description) {
            this.accountId = accountId == null ? "" : accountId;
            this.projectId = projectId == null ? "" : projectId;
            this.name = name == null ? "" : name;
            this.description = description == null ? "" : description;
        }
    }

    /** UpdateTodoListInput replaces the title and description. */
    public static final class UpdateTodoListInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** TodoListID comes from listTodoLists. */
        public final String todoListId;

        /** Name is the non-blank replacement title. */
        public final String name;

        /** Description is replacement rich text; blank clears it. */
        public final String description;

        /** Construct the UpdateTodoListInput wire value. */
        @JsonCreator
        public UpdateTodoListInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("todoListId") String todoListId,
                @JsonProperty("name") String name,
                @JsonProperty("description") String description) {
            this.accountId = accountId == null ? "" : accountId;
            this.todoListId = todoListId == null ? "" : todoListId;
            this.name = name == null ? "" : name;
            this.description = description == null ? "" : description;
        }
    }

    /** UpdateMessageInput replaces a message's subject and content. */
    public static final class UpdateMessageInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** MessageID comes from listMessages. */
        public final String messageId;

        /** Subject is the non-blank replacement title. */
        public final String subject;

        /** Content is replacement rich text; blank clears it. */
        public final String content;

        /** Construct the UpdateMessageInput wire value. */
        @JsonCreator
        public UpdateMessageInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("messageId") String messageId,
                @JsonProperty("subject") String subject,
                @JsonProperty("content") String content) {
            this.accountId = accountId == null ? "" : accountId;
            this.messageId = messageId == null ? "" : messageId;
            this.subject = subject == null ? "" : subject;
            this.content = content == null ? "" : content;
        }
    }

    /** ProjectPersonAccessInput identifies an existing person and project. */
    public static final class ProjectPersonAccessInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** ProjectID comes from listProjects. */
        public final String projectId;

        /** PersonID comes from listPeople. */
        public final String personId;

        /** Construct the ProjectPersonAccessInput wire value. */
        @JsonCreator
        public ProjectPersonAccessInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("projectId") String projectId,
                @JsonProperty("personId") String personId) {
            this.accountId = accountId == null ? "" : accountId;
            this.projectId = projectId == null ? "" : projectId;
            this.personId = personId == null ? "" : personId;
        }
    }

    /** Passing empty lists clears assignments and subscribers. */
    public static final class UpdateTodoInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** TodoID comes from getTodo or listTodos. */
        public final String todoId;

        /** Content is the replacement title. */
        public final String content;

        /** Description is replacement rich text; blank clears it. */
        public final String description;

        /** DueOn is an optional YYYY-MM-DD date; blank clears it. */
        public final String dueOn;

        /** StartsOn is an optional YYYY-MM-DD date; blank clears it. */
        public final String startsOn;

        /** AssigneeIDs is the complete person ID list; an empty list clears it. */
        public final List<String> assigneeIds;

        /** CompletionSubscriberIDs is the complete notification list; empty clears it. */
        public final List<String> completionSubscriberIds;

        /** Construct the UpdateTodoInput wire value. */
        @JsonCreator
        public UpdateTodoInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("todoId") String todoId,
                @JsonProperty("content") String content,
                @JsonProperty("description") String description,
                @JsonProperty("dueOn") String dueOn,
                @JsonProperty("startsOn") String startsOn,
                @JsonProperty("assigneeIds") List<String> assigneeIds,
                @JsonProperty("completionSubscriberIds") List<String> completionSubscriberIds) {
            this.accountId = accountId == null ? "" : accountId;
            this.todoId = todoId == null ? "" : todoId;
            this.content = content == null ? "" : content;
            this.description = description == null ? "" : description;
            this.dueOn = dueOn == null ? "" : dueOn;
            this.startsOn = startsOn == null ? "" : startsOn;
            this.assigneeIds = assigneeIds;
            this.completionSubscriberIds = completionSubscriberIds;
        }
    }

    /** UpdateScheduleEntryInput replaces the selected entry's core fields. */
    public static final class UpdateScheduleEntryInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** EntryID comes from listScheduleEntries. */
        public final String entryId;

        /** Summary is the non-blank replacement title. */
        public final String summary;

        /** Description is replacement rich text; blank clears it. */
        public final String description;

        /** StartsAt is RFC3339, or YYYY-MM-DD when AllDay is true. */
        public final String startsAt;

        /** EndsAt is RFC3339, or YYYY-MM-DD when AllDay is true. */
        public final String endsAt;

        /** AllDay treats StartsAt and EndsAt as calendar dates. */
        public final boolean allDay;

        /** Status preserves active or drafted publication state. */
        public final String status;

        /** ParticipantIDs replaces the participant list when provided; nil preserves it. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        public final List<String> participantIds;

        /** Construct the UpdateScheduleEntryInput wire value. */
        @JsonCreator
        public UpdateScheduleEntryInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("entryId") String entryId,
                @JsonProperty("summary") String summary,
                @JsonProperty("description") String description,
                @JsonProperty("startsAt") String startsAt,
                @JsonProperty("endsAt") String endsAt,
                @JsonProperty("allDay") boolean allDay,
                @JsonProperty("status") String status,
                @JsonProperty("participantIds") List<String> participantIds) {
            this.accountId = accountId == null ? "" : accountId;
            this.entryId = entryId == null ? "" : entryId;
            this.summary = summary == null ? "" : summary;
            this.description = description == null ? "" : description;
            this.startsAt = startsAt == null ? "" : startsAt;
            this.endsAt = endsAt == null ? "" : endsAt;
            this.allDay = allDay;
            this.status = status == null ? "" : status;
            this.participantIds = participantIds;
        }
    }

    /** ProjectPersonAccessResult identifies the requested membership state. */
    public static final class ProjectPersonAccessResult {
        /** ProjectID is the selected project. */
        public final String projectId;

        /** PersonID is the selected person. */
        public final String personId;

        /** Access is granted or revoked. */
        public final String access;

        /** Construct the ProjectPersonAccessResult wire value. */
        @JsonCreator
        public ProjectPersonAccessResult(
                @JsonProperty("projectId") String projectId,
                @JsonProperty("personId") String personId,
                @JsonProperty("access") String access) {
            this.projectId = projectId == null ? "" : projectId;
            this.personId = personId == null ? "" : personId;
            this.access = access == null ? "" : access;
        }
    }

    /** CreateProjectInput supplies the account, project name, and description. */
    public static final class CreateProjectInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** Name is the non-blank project name. */
        public final String name;

        /** Description is optional project context. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String description;

        /** Construct the CreateProjectInput wire value. */
        @JsonCreator
        public CreateProjectInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("name") String name,
                @JsonProperty("description") String description) {
            this.accountId = accountId == null ? "" : accountId;
            this.name = name == null ? "" : name;
            this.description = description == null ? "" : description;
        }
    }

    /** CreateTodoListInput supplies a to-do set and initial title. */
    public static final class CreateTodoListInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** TodoSetID comes from getProject. */
        public final String todoSetId;

        /** Name is the non-blank list title. */
        public final String name;

        /** Description is optional rich text. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String description;

        /** Construct the CreateTodoListInput wire value. */
        @JsonCreator
        public CreateTodoListInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("todoSetId") String todoSetId,
                @JsonProperty("name") String name,
                @JsonProperty("description") String description) {
            this.accountId = accountId == null ? "" : accountId;
            this.todoSetId = todoSetId == null ? "" : todoSetId;
            this.name = name == null ? "" : name;
            this.description = description == null ? "" : description;
        }
    }

    /** CreateTodoInput supplies a to-do list and its initial fields. */
    public static final class CreateTodoInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** TodoListID comes from the project's to-do set. */
        public final String todoListId;

        /** Content is a non-blank to-do title. */
        public final String content;

        /** Description is optional rich text. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String description;

        /** DueOn is an optional YYYY-MM-DD due date. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String dueOn;

        /** StartsOn is an optional YYYY-MM-DD start date. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String startsOn;

        /** AssigneeIDs are Basecamp person IDs. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        public final List<String> assigneeIds;

        /** CompletionSubscriberIDs are people notified on completion. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        public final List<String> completionSubscriberIds;

        /** Construct the CreateTodoInput wire value. */
        @JsonCreator
        public CreateTodoInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("todoListId") String todoListId,
                @JsonProperty("content") String content,
                @JsonProperty("description") String description,
                @JsonProperty("dueOn") String dueOn,
                @JsonProperty("startsOn") String startsOn,
                @JsonProperty("assigneeIds") List<String> assigneeIds,
                @JsonProperty("completionSubscriberIds") List<String> completionSubscriberIds) {
            this.accountId = accountId == null ? "" : accountId;
            this.todoListId = todoListId == null ? "" : todoListId;
            this.content = content == null ? "" : content;
            this.description = description == null ? "" : description;
            this.dueOn = dueOn == null ? "" : dueOn;
            this.startsOn = startsOn == null ? "" : startsOn;
            this.assigneeIds = assigneeIds;
            this.completionSubscriberIds = completionSubscriberIds;
        }
    }

    /** CreateMessageInput supplies a message board and initial content. */
    public static final class CreateMessageInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** MessageBoardID comes from getProject. */
        public final String messageBoardId;

        /** Subject is a non-blank title. */
        public final String subject;

        /** Content is optional rich text. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String content;

        /** Publish posts immediately when true; false saves a draft without notifying. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final boolean publish;

        /** SubscriberIDs are notified on publication; nil uses Basecamp's all-project default. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        public final List<String> subscriberIds;

        /** Construct the CreateMessageInput wire value. */
        @JsonCreator
        public CreateMessageInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("messageBoardId") String messageBoardId,
                @JsonProperty("subject") String subject,
                @JsonProperty("content") String content,
                @JsonProperty("publish") boolean publish,
                @JsonProperty("subscriberIds") List<String> subscriberIds) {
            this.accountId = accountId == null ? "" : accountId;
            this.messageBoardId = messageBoardId == null ? "" : messageBoardId;
            this.subject = subject == null ? "" : subject;
            this.content = content == null ? "" : content;
            this.publish = publish;
            this.subscriberIds = subscriberIds;
        }
    }

    /** CreateScheduleEntryInput supplies a calendar and interval. */
    public static final class CreateScheduleEntryInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** ScheduleID comes from getProject. */
        public final String scheduleId;

        /** Summary is the non-blank entry title. */
        public final String summary;

        /** Description is optional rich text. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String description;

        /** StartsAt is RFC3339, or YYYY-MM-DD when AllDay is true. */
        public final String startsAt;

        /** EndsAt is RFC3339, or YYYY-MM-DD when AllDay is true. */
        public final String endsAt;

        /** AllDay treats StartsAt and EndsAt as calendar dates. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final boolean allDay;

        /** Draft creates without publishing when true. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final boolean draft;

        /** ParticipantIDs are Basecamp person IDs. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        public final List<String> participantIds;

        /** Construct the CreateScheduleEntryInput wire value. */
        @JsonCreator
        public CreateScheduleEntryInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("scheduleId") String scheduleId,
                @JsonProperty("summary") String summary,
                @JsonProperty("description") String description,
                @JsonProperty("startsAt") String startsAt,
                @JsonProperty("endsAt") String endsAt,
                @JsonProperty("allDay") boolean allDay,
                @JsonProperty("draft") boolean draft,
                @JsonProperty("participantIds") List<String> participantIds) {
            this.accountId = accountId == null ? "" : accountId;
            this.scheduleId = scheduleId == null ? "" : scheduleId;
            this.summary = summary == null ? "" : summary;
            this.description = description == null ? "" : description;
            this.startsAt = startsAt == null ? "" : startsAt;
            this.endsAt = endsAt == null ? "" : endsAt;
            this.allDay = allDay;
            this.draft = draft;
            this.participantIds = participantIds;
        }
    }

    /** EnrollPersonInput invites or re-enrolls a person by email. */
    public static final class EnrollPersonInput {
        /** AccountID comes from listAccounts. */
        public final String accountId;

        /** Name is the person's non-blank display name. */
        public final String name;

        /** EmailAddress is a deliverable email address; it is not a credential. */
        public final String emailAddress;

        /** ProjectIDs optionally grant visible projects during enrollment. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        public final List<String> projectIds;

        /** Notify controls invitation email; nil uses Basecamp's true default. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        public final Boolean notify;

        /** Construct the EnrollPersonInput wire value. */
        @JsonCreator
        public EnrollPersonInput(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("name") String name,
                @JsonProperty("emailAddress") String emailAddress,
                @JsonProperty("projectIds") List<String> projectIds,
                @JsonProperty("notify") Boolean notify) {
            this.accountId = accountId == null ? "" : accountId;
            this.name = name == null ? "" : name;
            this.emailAddress = emailAddress == null ? "" : emailAddress;
            this.projectIds = projectIds;
            this.notify = notify;
        }
    }

    /** EnrollmentResult identifies the enrolled person and provider disposition. */
    public static final class EnrollmentResult {
        /** Person is the enrolled or existing account person. */
        public final Person person;

        /** Status is created or existing. */
        public final String status;

        /** Construct the EnrollmentResult wire value. */
        @JsonCreator
        public EnrollmentResult(
                @JsonProperty("person") Person person, @JsonProperty("status") String status) {
            this.person = person;
            this.status = status == null ? "" : status;
        }
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import com.fasterxml.jackson.annotation.*;

import java.util.Collections;
import java.util.List;

/** Inputs and projected results for Basecamp resource Queries. */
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
}

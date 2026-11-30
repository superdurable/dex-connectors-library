// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Close. */
public final class CloseSteps {
    private CloseSteps() {}

    /** Concrete Dex Step input for a ListLeads result. */
    public static final class ListLeadsResult extends QueryResult<LeadPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListLeadsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") LeadPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListLeads query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListLeadsInput, LeadPage, ListLeadsResult> newListLeadsStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<ListLeadsInput, LeadPage> operation,
                    ConnectionRef connection,
                    Function<I, ListLeadsInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListLeadsResult::new);
    }

    /** Concrete Dex Step input for a GetLead result. */
    public static final class GetLeadResult extends QueryResult<Lead> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetLeadResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Lead value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetLead query to a named connection and configure its branch targets. */
    public static <I> QueryStep.ConfigBuilder<I, GetLeadInput, Lead, GetLeadResult> newGetLeadStep(
            String stepType,
            Class<I> inputType,
            StepAnnotations annotations,
            Query<GetLeadInput, Lead> operation,
            ConnectionRef connection,
            Function<I, GetLeadInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetLeadResult::new);
    }

    /** Concrete Dex Step input for a ListContacts result. */
    public static final class ListContactsResult extends QueryResult<ContactPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListContactsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContactPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListContacts query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListContactsInput, ContactPage, ListContactsResult>
                    newListContactsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListContactsInput, ContactPage> operation,
                            ConnectionRef connection,
                            Function<I, ListContactsInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListContactsResult::new);
    }

    /** Concrete Dex Step input for a GetContact result. */
    public static final class GetContactResult extends QueryResult<Contact> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetContactResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Contact value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetContact query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetContactInput, Contact, GetContactResult>
                    newGetContactStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetContactInput, Contact> operation,
                            ConnectionRef connection,
                            Function<I, GetContactInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetContactResult::new);
    }

    /** Concrete Dex Step input for a ListOpportunities result. */
    public static final class ListOpportunitiesResult extends QueryResult<OpportunityPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListOpportunitiesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") OpportunityPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListOpportunities query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListOpportunitiesInput, OpportunityPage, ListOpportunitiesResult>
                    newListOpportunitiesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListOpportunitiesInput, OpportunityPage> operation,
                            ConnectionRef connection,
                            Function<I, ListOpportunitiesInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListOpportunitiesResult::new);
    }

    /** Concrete Dex Step input for a GetOpportunity result. */
    public static final class GetOpportunityResult extends QueryResult<Opportunity> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetOpportunityResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Opportunity value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetOpportunity query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetOpportunityInput, Opportunity, GetOpportunityResult>
                    newGetOpportunityStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetOpportunityInput, Opportunity> operation,
                            ConnectionRef connection,
                            Function<I, GetOpportunityInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetOpportunityResult::new);
    }

    /** Concrete Dex Step input for a ListTasks result. */
    public static final class ListTasksResult extends QueryResult<TaskPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListTasksResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TaskPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListTasks query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListTasksInput, TaskPage, ListTasksResult> newListTasksStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<ListTasksInput, TaskPage> operation,
                    ConnectionRef connection,
                    Function<I, ListTasksInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListTasksResult::new);
    }

    /** Concrete Dex Step input for a GetTask result. */
    public static final class GetTaskResult extends QueryResult<Task> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetTaskResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Task value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetTask query to a named connection and configure its branch targets. */
    public static <I> QueryStep.ConfigBuilder<I, GetTaskInput, Task, GetTaskResult> newGetTaskStep(
            String stepType,
            Class<I> inputType,
            StepAnnotations annotations,
            Query<GetTaskInput, Task> operation,
            ConnectionRef connection,
            Function<I, GetTaskInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetTaskResult::new);
    }

    /** Concrete Dex Step input for a ListNotes result. */
    public static final class ListNotesResult extends QueryResult<NotePage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListNotesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") NotePage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListNotes query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListNotesInput, NotePage, ListNotesResult> newListNotesStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<ListNotesInput, NotePage> operation,
                    ConnectionRef connection,
                    Function<I, ListNotesInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListNotesResult::new);
    }

    /** Concrete Dex Step input for a GetNote result. */
    public static final class GetNoteResult extends QueryResult<Note> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetNoteResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Note value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetNote query to a named connection and configure its branch targets. */
    public static <I> QueryStep.ConfigBuilder<I, GetNoteInput, Note, GetNoteResult> newGetNoteStep(
            String stepType,
            Class<I> inputType,
            StepAnnotations annotations,
            Query<GetNoteInput, Note> operation,
            ConnectionRef connection,
            Function<I, GetNoteInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetNoteResult::new);
    }

    /** Concrete Dex Step input for a ListCalls result. */
    public static final class ListCallsResult extends QueryResult<CallPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListCallsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CallPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListCalls query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListCallsInput, CallPage, ListCallsResult> newListCallsStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<ListCallsInput, CallPage> operation,
                    ConnectionRef connection,
                    Function<I, ListCallsInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListCallsResult::new);
    }

    /** Concrete Dex Step input for a GetCall result. */
    public static final class GetCallResult extends QueryResult<CallActivity> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetCallResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CallActivity value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetCall query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetCallInput, CallActivity, GetCallResult> newGetCallStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetCallInput, CallActivity> operation,
                    ConnectionRef connection,
                    Function<I, GetCallInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetCallResult::new);
    }

    /** Concrete Dex Step input for a ListEmails result. */
    public static final class ListEmailsResult extends QueryResult<EmailPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListEmailsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EmailPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListEmails query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListEmailsInput, EmailPage, ListEmailsResult>
                    newListEmailsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListEmailsInput, EmailPage> operation,
                            ConnectionRef connection,
                            Function<I, ListEmailsInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListEmailsResult::new);
    }

    /** Concrete Dex Step input for a GetEmail result. */
    public static final class GetEmailResult extends QueryResult<EmailActivity> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetEmailResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EmailActivity value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetEmail query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetEmailInput, EmailActivity, GetEmailResult>
                    newGetEmailStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetEmailInput, EmailActivity> operation,
                            ConnectionRef connection,
                            Function<I, GetEmailInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetEmailResult::new);
    }

    /** Concrete Dex Step input for a ListSMS result. */
    public static final class ListSMSResult extends QueryResult<SMSPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListSMSResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SMSPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListSMS query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListSMSInput, SMSPage, ListSMSResult> newListSMSStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<ListSMSInput, SMSPage> operation,
                    ConnectionRef connection,
                    Function<I, ListSMSInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListSMSResult::new);
    }

    /** Concrete Dex Step input for a GetSMS result. */
    public static final class GetSMSResult extends QueryResult<SMSActivity> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetSMSResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SMSActivity value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetSMS query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetSMSInput, SMSActivity, GetSMSResult> newGetSMSStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetSMSInput, SMSActivity> operation,
                    ConnectionRef connection,
                    Function<I, GetSMSInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetSMSResult::new);
    }

    /** Concrete Dex Step input for a ListMeetings result. */
    public static final class ListMeetingsResult extends QueryResult<MeetingPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListMeetingsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") MeetingPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListMeetings query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListMeetingsInput, MeetingPage, ListMeetingsResult>
                    newListMeetingsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListMeetingsInput, MeetingPage> operation,
                            ConnectionRef connection,
                            Function<I, ListMeetingsInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListMeetingsResult::new);
    }

    /** Concrete Dex Step input for a GetMeeting result. */
    public static final class GetMeetingResult extends QueryResult<MeetingActivity> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetMeetingResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") MeetingActivity value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetMeeting query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetMeetingInput, MeetingActivity, GetMeetingResult>
                    newGetMeetingStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetMeetingInput, MeetingActivity> operation,
                            ConnectionRef connection,
                            Function<I, GetMeetingInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetMeetingResult::new);
    }

    /** Concrete Dex Step input for a DeleteLead result. */
    public static final class DeleteLeadResult extends MutationResult<DeletedLead> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteLeadResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedLead value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DeleteLead mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteLeadInput, DeletedLead, DeleteLeadResult>
                    newDeleteLeadStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteLeadInput, DeletedLead> operation,
                            ConnectionRef connection,
                            Function<I, DeleteLeadInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteLeadResult::new);
    }

    /** Concrete Dex Step input for a DeleteContact result. */
    public static final class DeleteContactResult extends MutationResult<DeletedContact> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteContactResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedContact value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DeleteContact mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteContactInput, DeletedContact, DeleteContactResult>
                    newDeleteContactStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteContactInput, DeletedContact> operation,
                            ConnectionRef connection,
                            Function<I, DeleteContactInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteContactResult::new);
    }

    /** Concrete Dex Step input for a DeleteOpportunity result. */
    public static final class DeleteOpportunityResult extends MutationResult<DeletedOpportunity> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteOpportunityResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedOpportunity value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the DeleteOpportunity mutation to a named connection and configure its branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, DeleteOpportunityInput, DeletedOpportunity, DeleteOpportunityResult>
                    newDeleteOpportunityStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteOpportunityInput, DeletedOpportunity> operation,
                            ConnectionRef connection,
                            Function<I, DeleteOpportunityInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteOpportunityResult::new);
    }

    /** Concrete Dex Step input for a DeleteTask result. */
    public static final class DeleteTaskResult extends MutationResult<DeletedTask> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteTaskResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedTask value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DeleteTask mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteTaskInput, DeletedTask, DeleteTaskResult>
                    newDeleteTaskStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteTaskInput, DeletedTask> operation,
                            ConnectionRef connection,
                            Function<I, DeleteTaskInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteTaskResult::new);
    }

    /** Concrete Dex Step input for a DeleteNote result. */
    public static final class DeleteNoteResult extends MutationResult<DeletedNote> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteNoteResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedNote value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DeleteNote mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteNoteInput, DeletedNote, DeleteNoteResult>
                    newDeleteNoteStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteNoteInput, DeletedNote> operation,
                            ConnectionRef connection,
                            Function<I, DeleteNoteInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteNoteResult::new);
    }

    /** Concrete Dex Step input for a DeleteCall result. */
    public static final class DeleteCallResult extends MutationResult<DeletedCall> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteCallResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedCall value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DeleteCall mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteCallInput, DeletedCall, DeleteCallResult>
                    newDeleteCallStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteCallInput, DeletedCall> operation,
                            ConnectionRef connection,
                            Function<I, DeleteCallInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteCallResult::new);
    }

    /** Concrete Dex Step input for a DeleteEmail result. */
    public static final class DeleteEmailResult extends MutationResult<DeletedEmail> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteEmailResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedEmail value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DeleteEmail mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteEmailInput, DeletedEmail, DeleteEmailResult>
                    newDeleteEmailStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteEmailInput, DeletedEmail> operation,
                            ConnectionRef connection,
                            Function<I, DeleteEmailInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteEmailResult::new);
    }

    /** Concrete Dex Step input for a DeleteSMS result. */
    public static final class DeleteSMSResult extends MutationResult<DeletedSMS> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteSMSResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedSMS value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DeleteSMS mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteSMSInput, DeletedSMS, DeleteSMSResult>
                    newDeleteSMSStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteSMSInput, DeletedSMS> operation,
                            ConnectionRef connection,
                            Function<I, DeleteSMSInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteSMSResult::new);
    }

    /** Concrete Dex Step input for a DeleteMeeting result. */
    public static final class DeleteMeetingResult extends MutationResult<DeletedMeeting> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteMeetingResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedMeeting value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DeleteMeeting mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteMeetingInput, DeletedMeeting, DeleteMeetingResult>
                    newDeleteMeetingStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteMeetingInput, DeletedMeeting> operation,
                            ConnectionRef connection,
                            Function<I, DeleteMeetingInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteMeetingResult::new);
    }

    /** Concrete Dex Step input for a UpdateLead result. */
    public static final class UpdateLeadResult extends MutationResult<Lead> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateLeadResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Lead value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the UpdateLead mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateLeadInput, Lead, UpdateLeadResult>
                    newUpdateLeadStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateLeadInput, Lead> operation,
                            ConnectionRef connection,
                            Function<I, UpdateLeadInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateLeadResult::new);
    }

    /** Concrete Dex Step input for a UpdateContact result. */
    public static final class UpdateContactResult extends MutationResult<Contact> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateContactResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Contact value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the UpdateContact mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateContactInput, Contact, UpdateContactResult>
                    newUpdateContactStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateContactInput, Contact> operation,
                            ConnectionRef connection,
                            Function<I, UpdateContactInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateContactResult::new);
    }

    /** Concrete Dex Step input for a UpdateOpportunity result. */
    public static final class UpdateOpportunityResult extends MutationResult<Opportunity> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateOpportunityResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Opportunity value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the UpdateOpportunity mutation to a named connection and configure its branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, UpdateOpportunityInput, Opportunity, UpdateOpportunityResult>
                    newUpdateOpportunityStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateOpportunityInput, Opportunity> operation,
                            ConnectionRef connection,
                            Function<I, UpdateOpportunityInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateOpportunityResult::new);
    }

    /** Concrete Dex Step input for a UpdateTask result. */
    public static final class UpdateTaskResult extends MutationResult<Task> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateTaskResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Task value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the UpdateTask mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateTaskInput, Task, UpdateTaskResult>
                    newUpdateTaskStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateTaskInput, Task> operation,
                            ConnectionRef connection,
                            Function<I, UpdateTaskInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateTaskResult::new);
    }

    /** Concrete Dex Step input for a UpdateNote result. */
    public static final class UpdateNoteResult extends MutationResult<Note> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateNoteResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Note value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the UpdateNote mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateNoteInput, Note, UpdateNoteResult>
                    newUpdateNoteStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateNoteInput, Note> operation,
                            ConnectionRef connection,
                            Function<I, UpdateNoteInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateNoteResult::new);
    }

    /** Concrete Dex Step input for a UpdateCall result. */
    public static final class UpdateCallResult extends MutationResult<CallActivity> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateCallResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CallActivity value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the UpdateCall mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateCallInput, CallActivity, UpdateCallResult>
                    newUpdateCallStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateCallInput, CallActivity> operation,
                            ConnectionRef connection,
                            Function<I, UpdateCallInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateCallResult::new);
    }

    /** Concrete Dex Step input for a UpdateEmailDraft result. */
    public static final class UpdateEmailDraftResult extends MutationResult<EmailActivity> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateEmailDraftResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EmailActivity value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the UpdateEmailDraft mutation to a named connection and configure its branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, UpdateEmailDraftInput, EmailActivity, UpdateEmailDraftResult>
                    newUpdateEmailDraftStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateEmailDraftInput, EmailActivity> operation,
                            ConnectionRef connection,
                            Function<I, UpdateEmailDraftInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateEmailDraftResult::new);
    }

    /** Concrete Dex Step input for a UpdateSMSDraft result. */
    public static final class UpdateSMSDraftResult extends MutationResult<SMSActivity> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateSMSDraftResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SMSActivity value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the UpdateSMSDraft mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateSMSDraftInput, SMSActivity, UpdateSMSDraftResult>
                    newUpdateSMSDraftStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateSMSDraftInput, SMSActivity> operation,
                            ConnectionRef connection,
                            Function<I, UpdateSMSDraftInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateSMSDraftResult::new);
    }

    /** Concrete Dex Step input for a UpdateMeeting result. */
    public static final class UpdateMeetingResult extends MutationResult<MeetingActivity> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateMeetingResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") MeetingActivity value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the UpdateMeeting mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateMeetingInput, MeetingActivity, UpdateMeetingResult>
                    newUpdateMeetingStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateMeetingInput, MeetingActivity> operation,
                            ConnectionRef connection,
                            Function<I, UpdateMeetingInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateMeetingResult::new);
    }

    /** Concrete Dex Step input for a CreateLead result. */
    public static final class CreateLeadResult extends MutationResult<Lead> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateLeadResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Lead value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the CreateLead mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateLeadInput, Lead, CreateLeadResult>
                    newCreateLeadStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateLeadInput, Lead> operation,
                            ConnectionRef connection,
                            Function<I, CreateLeadInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateLeadResult::new);
    }

    /** Concrete Dex Step input for a CreateContact result. */
    public static final class CreateContactResult extends MutationResult<Contact> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateContactResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Contact value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the CreateContact mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateContactInput, Contact, CreateContactResult>
                    newCreateContactStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateContactInput, Contact> operation,
                            ConnectionRef connection,
                            Function<I, CreateContactInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateContactResult::new);
    }

    /** Concrete Dex Step input for a CreateOpportunity result. */
    public static final class CreateOpportunityResult extends MutationResult<Opportunity> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateOpportunityResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Opportunity value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the CreateOpportunity mutation to a named connection and configure its branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, CreateOpportunityInput, Opportunity, CreateOpportunityResult>
                    newCreateOpportunityStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateOpportunityInput, Opportunity> operation,
                            ConnectionRef connection,
                            Function<I, CreateOpportunityInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateOpportunityResult::new);
    }

    /** Concrete Dex Step input for a CreateTask result. */
    public static final class CreateTaskResult extends MutationResult<Task> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateTaskResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Task value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the CreateTask mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateTaskInput, Task, CreateTaskResult>
                    newCreateTaskStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateTaskInput, Task> operation,
                            ConnectionRef connection,
                            Function<I, CreateTaskInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateTaskResult::new);
    }

    /** Concrete Dex Step input for a CreateNote result. */
    public static final class CreateNoteResult extends MutationResult<Note> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateNoteResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Note value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the CreateNote mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateNoteInput, Note, CreateNoteResult>
                    newCreateNoteStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateNoteInput, Note> operation,
                            ConnectionRef connection,
                            Function<I, CreateNoteInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateNoteResult::new);
    }

    /** Concrete Dex Step input for a LogCall result. */
    public static final class LogCallResult extends MutationResult<CallActivity> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public LogCallResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CallActivity value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the LogCall mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, LogCallInput, CallActivity, LogCallResult> newLogCallStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Mutation<LogCallInput, CallActivity> operation,
                    ConnectionRef connection,
                    Function<I, LogCallInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                LogCallResult::new);
    }

    /** Concrete Dex Step input for a CreateEmail result. */
    public static final class CreateEmailResult extends MutationResult<EmailActivity> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateEmailResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EmailActivity value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the CreateEmail mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateEmailInput, EmailActivity, CreateEmailResult>
                    newCreateEmailStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateEmailInput, EmailActivity> operation,
                            ConnectionRef connection,
                            Function<I, CreateEmailInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateEmailResult::new);
    }

    /** Concrete Dex Step input for a SendEmailDraft result. */
    public static final class SendEmailDraftResult extends MutationResult<EmailActivity> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SendEmailDraftResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EmailActivity value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the SendEmailDraft mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, SendEmailDraftInput, EmailActivity, SendEmailDraftResult>
                    newSendEmailDraftStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<SendEmailDraftInput, EmailActivity> operation,
                            ConnectionRef connection,
                            Function<I, SendEmailDraftInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SendEmailDraftResult::new);
    }

    /** Concrete Dex Step input for a CreateSMS result. */
    public static final class CreateSMSResult extends MutationResult<SMSActivity> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateSMSResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SMSActivity value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the CreateSMS mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateSMSInput, SMSActivity, CreateSMSResult>
                    newCreateSMSStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateSMSInput, SMSActivity> operation,
                            ConnectionRef connection,
                            Function<I, CreateSMSInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateSMSResult::new);
    }

    /** Concrete Dex Step input for a SendSMSDraft result. */
    public static final class SendSMSDraftResult extends MutationResult<SMSActivity> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SendSMSDraftResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SMSActivity value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the SendSMSDraft mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, SendSMSDraftInput, SMSActivity, SendSMSDraftResult>
                    newSendSMSDraftStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<SendSMSDraftInput, SMSActivity> operation,
                            ConnectionRef connection,
                            Function<I, SendSMSDraftInput> mapInput) {
        if (!"close".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Close connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SendSMSDraftResult::new);
    }
}

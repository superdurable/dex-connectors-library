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
}

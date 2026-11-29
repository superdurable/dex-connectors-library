// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Harvest. */
public final class HarvestSteps {
    private HarvestSteps() {}

    /** Concrete Dex Step input for a ListProjects result. */
    public static final class ListProjectsResult extends QueryResult<ProjectPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListProjectsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ProjectPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListProjects query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListProjectsInput, ProjectPage, ListProjectsResult>
                    newListProjectsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListProjectsInput, ProjectPage> operation,
                            ConnectionRef connection,
                            Function<I, ListProjectsInput> mapInput) {
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListProjectsResult::new);
    }

    /** Concrete Dex Step input for a ListTimeEntries result. */
    public static final class ListTimeEntriesResult extends QueryResult<TimeEntryPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListTimeEntriesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TimeEntryPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListTimeEntries query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListTimeEntriesInput, TimeEntryPage, ListTimeEntriesResult>
                    newListTimeEntriesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListTimeEntriesInput, TimeEntryPage> operation,
                            ConnectionRef connection,
                            Function<I, ListTimeEntriesInput> mapInput) {
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListTimeEntriesResult::new);
    }

    /** Concrete Dex Step input for a ListClients result. */
    public static final class ListClientsResult extends QueryResult<ClientPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListClientsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ClientPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListClients query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListClientsInput, ClientPage, ListClientsResult>
                    newListClientsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListClientsInput, ClientPage> operation,
                            ConnectionRef connection,
                            Function<I, ListClientsInput> mapInput) {
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListClientsResult::new);
    }

    /** Concrete Dex Step input for a GetClient result. */
    public static final class GetClientResult extends QueryResult<ClientRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetClientResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ClientRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetClient query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetClientInput, ClientRecord, GetClientResult>
                    newGetClientStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetClientInput, ClientRecord> operation,
                            ConnectionRef connection,
                            Function<I, GetClientInput> mapInput) {
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetClientResult::new);
    }

    /** Concrete Dex Step input for a GetProject result. */
    public static final class GetProjectResult extends QueryResult<Project> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetProjectResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Project value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetProject query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetProjectInput, Project, GetProjectResult>
                    newGetProjectStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetProjectInput, Project> operation,
                            ConnectionRef connection,
                            Function<I, GetProjectInput> mapInput) {
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetProjectResult::new);
    }

    /** Concrete Dex Step input for a GetTimeEntry result. */
    public static final class GetTimeEntryResult extends QueryResult<TimeEntry> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetTimeEntryResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TimeEntry value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetTimeEntry query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetTimeEntryInput, TimeEntry, GetTimeEntryResult>
                    newGetTimeEntryStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetTimeEntryInput, TimeEntry> operation,
                            ConnectionRef connection,
                            Function<I, GetTimeEntryInput> mapInput) {
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetTimeEntryResult::new);
    }

    /** Concrete Dex Step input for a ListUsers result. */
    public static final class ListUsersResult extends QueryResult<UserPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListUsersResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") UserPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListUsers query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListUsersInput, UserPage, ListUsersResult> newListUsersStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<ListUsersInput, UserPage> operation,
                    ConnectionRef connection,
                    Function<I, ListUsersInput> mapInput) {
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListUsersResult::new);
    }

    /** Concrete Dex Step input for a GetUser result. */
    public static final class GetUserResult extends QueryResult<UserRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetUserResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") UserRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetUser query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetUserInput, UserRecord, GetUserResult> newGetUserStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetUserInput, UserRecord> operation,
                    ConnectionRef connection,
                    Function<I, GetUserInput> mapInput) {
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetUserResult::new);
    }

    /** Concrete Dex Step input for a GetCurrentUser result. */
    public static final class GetCurrentUserResult extends QueryResult<UserRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetCurrentUserResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") UserRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetCurrentUser query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetCurrentUserInput, UserRecord, GetCurrentUserResult>
                    newGetCurrentUserStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetCurrentUserInput, UserRecord> operation,
                            ConnectionRef connection,
                            Function<I, GetCurrentUserInput> mapInput) {
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetCurrentUserResult::new);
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
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListContactsResult::new);
    }

    /** Concrete Dex Step input for a GetContact result. */
    public static final class GetContactResult extends QueryResult<ContactRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetContactResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContactRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetContact query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetContactInput, ContactRecord, GetContactResult>
                    newGetContactStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetContactInput, ContactRecord> operation,
                            ConnectionRef connection,
                            Function<I, GetContactInput> mapInput) {
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetContactResult::new);
    }

    /** Concrete Dex Step input for a GetCompany result. */
    public static final class GetCompanyResult extends QueryResult<CompanyRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetCompanyResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CompanyRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetCompany query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetCompanyInput, CompanyRecord, GetCompanyResult>
                    newGetCompanyStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetCompanyInput, CompanyRecord> operation,
                            ConnectionRef connection,
                            Function<I, GetCompanyInput> mapInput) {
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetCompanyResult::new);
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
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListTasksResult::new);
    }

    /** Concrete Dex Step input for a GetTask result. */
    public static final class GetTaskResult extends QueryResult<TaskRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetTaskResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TaskRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetTask query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetTaskInput, TaskRecord, GetTaskResult> newGetTaskStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetTaskInput, TaskRecord> operation,
                    ConnectionRef connection,
                    Function<I, GetTaskInput> mapInput) {
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetTaskResult::new);
    }

    /** Concrete Dex Step input for a ListInvoices result. */
    public static final class ListInvoicesResult extends QueryResult<InvoicePage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListInvoicesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InvoicePage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListInvoices query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListInvoicesInput, InvoicePage, ListInvoicesResult>
                    newListInvoicesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListInvoicesInput, InvoicePage> operation,
                            ConnectionRef connection,
                            Function<I, ListInvoicesInput> mapInput) {
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListInvoicesResult::new);
    }

    /** Concrete Dex Step input for a GetInvoice result. */
    public static final class GetInvoiceResult extends QueryResult<InvoiceRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetInvoiceResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InvoiceRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetInvoice query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetInvoiceInput, InvoiceRecord, GetInvoiceResult>
                    newGetInvoiceStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetInvoiceInput, InvoiceRecord> operation,
                            ConnectionRef connection,
                            Function<I, GetInvoiceInput> mapInput) {
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetInvoiceResult::new);
    }

    /** Concrete Dex Step input for a ListExpenses result. */
    public static final class ListExpensesResult extends QueryResult<ExpensePage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListExpensesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ExpensePage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListExpenses query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListExpensesInput, ExpensePage, ListExpensesResult>
                    newListExpensesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListExpensesInput, ExpensePage> operation,
                            ConnectionRef connection,
                            Function<I, ListExpensesInput> mapInput) {
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListExpensesResult::new);
    }

    /** Concrete Dex Step input for a GetExpense result. */
    public static final class GetExpenseResult extends QueryResult<ExpenseRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetExpenseResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ExpenseRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetExpense query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetExpenseInput, ExpenseRecord, GetExpenseResult>
                    newGetExpenseStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetExpenseInput, ExpenseRecord> operation,
                            ConnectionRef connection,
                            Function<I, GetExpenseInput> mapInput) {
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetExpenseResult::new);
    }

    /** Concrete Dex Step input for a ListEstimates result. */
    public static final class ListEstimatesResult extends QueryResult<EstimatePage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListEstimatesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EstimatePage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListEstimates query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListEstimatesInput, EstimatePage, ListEstimatesResult>
                    newListEstimatesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListEstimatesInput, EstimatePage> operation,
                            ConnectionRef connection,
                            Function<I, ListEstimatesInput> mapInput) {
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListEstimatesResult::new);
    }

    /** Concrete Dex Step input for a GetEstimate result. */
    public static final class GetEstimateResult extends QueryResult<EstimateRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetEstimateResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EstimateRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetEstimate query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetEstimateInput, EstimateRecord, GetEstimateResult>
                    newGetEstimateStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetEstimateInput, EstimateRecord> operation,
                            ConnectionRef connection,
                            Function<I, GetEstimateInput> mapInput) {
        return bindQuery(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetEstimateResult::new);
    }

    /** Concrete Dex Step input for a UpdateClient result. */
    public static final class UpdateClientResult extends MutationResult<ClientRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateClientResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ClientRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the UpdateClient mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateClientInput, ClientRecord, UpdateClientResult>
                    newUpdateClientStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateClientInput, ClientRecord> operation,
                            ConnectionRef connection,
                            Function<I, UpdateClientInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateClientResult::new);
    }

    /** Concrete Dex Step input for a UpdateProject result. */
    public static final class UpdateProjectResult extends MutationResult<Project> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateProjectResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Project value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the UpdateProject mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateProjectInput, Project, UpdateProjectResult>
                    newUpdateProjectStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateProjectInput, Project> operation,
                            ConnectionRef connection,
                            Function<I, UpdateProjectInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateProjectResult::new);
    }

    /** Concrete Dex Step input for a StopTimeEntry result. */
    public static final class StopTimeEntryResult extends MutationResult<TimeEntry> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public StopTimeEntryResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TimeEntry value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the StopTimeEntry mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, TimeEntryActionInput, TimeEntry, StopTimeEntryResult>
                    newStopTimeEntryStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<TimeEntryActionInput, TimeEntry> operation,
                            ConnectionRef connection,
                            Function<I, TimeEntryActionInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                StopTimeEntryResult::new);
    }

    /** Concrete Dex Step input for a CreateClient result. */
    public static final class CreateClientResult extends MutationResult<ClientRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateClientResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ClientRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the CreateClient mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateClientInput, ClientRecord, CreateClientResult>
                    newCreateClientStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateClientInput, ClientRecord> operation,
                            ConnectionRef connection,
                            Function<I, CreateClientInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateClientResult::new);
    }

    /** Concrete Dex Step input for a CreateContact result. */
    public static final class CreateContactResult extends MutationResult<ContactRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateContactResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContactRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the CreateContact mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateContactInput, ContactRecord, CreateContactResult>
                    newCreateContactStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateContactInput, ContactRecord> operation,
                            ConnectionRef connection,
                            Function<I, CreateContactInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateContactResult::new);
    }

    /** Concrete Dex Step input for a CreateEstimate result. */
    public static final class CreateEstimateResult extends MutationResult<EstimateRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateEstimateResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EstimateRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the CreateEstimate mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateEstimateInput, EstimateRecord, CreateEstimateResult>
                    newCreateEstimateStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateEstimateInput, EstimateRecord> operation,
                            ConnectionRef connection,
                            Function<I, CreateEstimateInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateEstimateResult::new);
    }

    /** Concrete Dex Step input for a CreateExpense result. */
    public static final class CreateExpenseResult extends MutationResult<ExpenseRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateExpenseResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ExpenseRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the CreateExpense mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateExpenseInput, ExpenseRecord, CreateExpenseResult>
                    newCreateExpenseStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateExpenseInput, ExpenseRecord> operation,
                            ConnectionRef connection,
                            Function<I, CreateExpenseInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateExpenseResult::new);
    }

    /** Concrete Dex Step input for a CreateInvoice result. */
    public static final class CreateInvoiceResult extends MutationResult<InvoiceRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateInvoiceResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InvoiceRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the CreateInvoice mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateInvoiceInput, InvoiceRecord, CreateInvoiceResult>
                    newCreateInvoiceStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateInvoiceInput, InvoiceRecord> operation,
                            ConnectionRef connection,
                            Function<I, CreateInvoiceInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateInvoiceResult::new);
    }

    /** Concrete Dex Step input for a CreateProject result. */
    public static final class CreateProjectResult extends MutationResult<Project> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateProjectResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Project value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the CreateProject mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateProjectInput, Project, CreateProjectResult>
                    newCreateProjectStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateProjectInput, Project> operation,
                            ConnectionRef connection,
                            Function<I, CreateProjectInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateProjectResult::new);
    }

    /** Concrete Dex Step input for a CreateTask result. */
    public static final class CreateTaskResult extends MutationResult<TaskRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateTaskResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TaskRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the CreateTask mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateTaskInput, TaskRecord, CreateTaskResult>
                    newCreateTaskStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateTaskInput, TaskRecord> operation,
                            ConnectionRef connection,
                            Function<I, CreateTaskInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateTaskResult::new);
    }

    /** Concrete Dex Step input for a CreateTimeEntryByDuration result. */
    public static final class CreateTimeEntryByDurationResult extends MutationResult<TimeEntry> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateTimeEntryByDurationResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TimeEntry value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the CreateTimeEntryByDuration mutation to a named connection and configure its branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            CreateTimeEntryByDurationInput,
                            TimeEntry,
                            CreateTimeEntryByDurationResult>
                    newCreateTimeEntryByDurationStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateTimeEntryByDurationInput, TimeEntry> operation,
                            ConnectionRef connection,
                            Function<I, CreateTimeEntryByDurationInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateTimeEntryByDurationResult::new);
    }

    /** Concrete Dex Step input for a CreateTimeEntryByStartEnd result. */
    public static final class CreateTimeEntryByStartEndResult extends MutationResult<TimeEntry> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateTimeEntryByStartEndResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TimeEntry value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the CreateTimeEntryByStartEnd mutation to a named connection and configure its branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            CreateTimeEntryByStartEndInput,
                            TimeEntry,
                            CreateTimeEntryByStartEndResult>
                    newCreateTimeEntryByStartEndStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateTimeEntryByStartEndInput, TimeEntry> operation,
                            ConnectionRef connection,
                            Function<I, CreateTimeEntryByStartEndInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateTimeEntryByStartEndResult::new);
    }

    /** Concrete Dex Step input for a CreateUser result. */
    public static final class CreateUserResult extends MutationResult<UserRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateUserResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") UserRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the CreateUser mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateUserInput, UserRecord, CreateUserResult>
                    newCreateUserStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateUserInput, UserRecord> operation,
                            ConnectionRef connection,
                            Function<I, CreateUserInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateUserResult::new);
    }

    /** Concrete Dex Step input for a UpdateTimeEntry result. */
    public static final class UpdateTimeEntryResult extends MutationResult<TimeEntry> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateTimeEntryResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TimeEntry value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the UpdateTimeEntry mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateTimeEntryInput, TimeEntry, UpdateTimeEntryResult>
                    newUpdateTimeEntryStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateTimeEntryInput, TimeEntry> operation,
                            ConnectionRef connection,
                            Function<I, UpdateTimeEntryInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateTimeEntryResult::new);
    }

    /** Concrete Dex Step input for a UpdateUser result. */
    public static final class UpdateUserResult extends MutationResult<UserRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateUserResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") UserRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the UpdateUser mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateUserInput, UserRecord, UpdateUserResult>
                    newUpdateUserStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateUserInput, UserRecord> operation,
                            ConnectionRef connection,
                            Function<I, UpdateUserInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateUserResult::new);
    }

    /** Concrete Dex Step input for a UpdateContact result. */
    public static final class UpdateContactResult extends MutationResult<ContactRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateContactResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContactRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the UpdateContact mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateContactInput, ContactRecord, UpdateContactResult>
                    newUpdateContactStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateContactInput, ContactRecord> operation,
                            ConnectionRef connection,
                            Function<I, UpdateContactInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateContactResult::new);
    }

    /** Concrete Dex Step input for a UpdateCompany result. */
    public static final class UpdateCompanyResult extends MutationResult<CompanyRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateCompanyResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CompanyRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the UpdateCompany mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateCompanyInput, CompanyRecord, UpdateCompanyResult>
                    newUpdateCompanyStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateCompanyInput, CompanyRecord> operation,
                            ConnectionRef connection,
                            Function<I, UpdateCompanyInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateCompanyResult::new);
    }

    /** Concrete Dex Step input for a UpdateTask result. */
    public static final class UpdateTaskResult extends MutationResult<TaskRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateTaskResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TaskRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the UpdateTask mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateTaskInput, TaskRecord, UpdateTaskResult>
                    newUpdateTaskStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateTaskInput, TaskRecord> operation,
                            ConnectionRef connection,
                            Function<I, UpdateTaskInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateTaskResult::new);
    }

    /** Concrete Dex Step input for a UpdateInvoice result. */
    public static final class UpdateInvoiceResult extends MutationResult<InvoiceRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateInvoiceResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InvoiceRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the UpdateInvoice mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateInvoiceInput, InvoiceRecord, UpdateInvoiceResult>
                    newUpdateInvoiceStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateInvoiceInput, InvoiceRecord> operation,
                            ConnectionRef connection,
                            Function<I, UpdateInvoiceInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateInvoiceResult::new);
    }

    /** Concrete Dex Step input for a UpdateExpense result. */
    public static final class UpdateExpenseResult extends MutationResult<ExpenseRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateExpenseResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ExpenseRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the UpdateExpense mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateExpenseInput, ExpenseRecord, UpdateExpenseResult>
                    newUpdateExpenseStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateExpenseInput, ExpenseRecord> operation,
                            ConnectionRef connection,
                            Function<I, UpdateExpenseInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateExpenseResult::new);
    }

    /** Concrete Dex Step input for a UpdateEstimate result. */
    public static final class UpdateEstimateResult extends MutationResult<EstimateRecord> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public UpdateEstimateResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EstimateRecord value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the UpdateEstimate mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateEstimateInput, EstimateRecord, UpdateEstimateResult>
                    newUpdateEstimateStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateEstimateInput, EstimateRecord> operation,
                            ConnectionRef connection,
                            Function<I, UpdateEstimateInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                UpdateEstimateResult::new);
    }

    /** Concrete Dex Step input for a DeleteClient result. */
    public static final class DeleteClientResult extends MutationResult<DeletedClient> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteClientResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedClient value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DeleteClient mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteClientInput, DeletedClient, DeleteClientResult>
                    newDeleteClientStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteClientInput, DeletedClient> operation,
                            ConnectionRef connection,
                            Function<I, DeleteClientInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteClientResult::new);
    }

    /** Concrete Dex Step input for a DeleteProject result. */
    public static final class DeleteProjectResult extends MutationResult<DeletedProject> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteProjectResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedProject value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DeleteProject mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteProjectInput, DeletedProject, DeleteProjectResult>
                    newDeleteProjectStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteProjectInput, DeletedProject> operation,
                            ConnectionRef connection,
                            Function<I, DeleteProjectInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteProjectResult::new);
    }

    /** Concrete Dex Step input for a DeleteTimeEntry result. */
    public static final class DeleteTimeEntryResult extends MutationResult<DeletedTimeEntry> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteTimeEntryResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedTimeEntry value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DeleteTimeEntry mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, DeleteTimeEntryInput, DeletedTimeEntry, DeleteTimeEntryResult>
                    newDeleteTimeEntryStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteTimeEntryInput, DeletedTimeEntry> operation,
                            ConnectionRef connection,
                            Function<I, DeleteTimeEntryInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteTimeEntryResult::new);
    }

    /** Concrete Dex Step input for a DeleteTimeEntryExternalReference result. */
    public static final class DeleteTimeEntryExternalReferenceResult
            extends MutationResult<DeletedTimeEntryExternalReference> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteTimeEntryExternalReferenceResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedTimeEntryExternalReference value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the DeleteTimeEntryExternalReference mutation to a named connection and configure its
     * branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            DeleteTimeEntryInput,
                            DeletedTimeEntryExternalReference,
                            DeleteTimeEntryExternalReferenceResult>
                    newDeleteTimeEntryExternalReferenceStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteTimeEntryInput, DeletedTimeEntryExternalReference>
                                    operation,
                            ConnectionRef connection,
                            Function<I, DeleteTimeEntryInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteTimeEntryExternalReferenceResult::new);
    }

    /** Concrete Dex Step input for a DeleteUser result. */
    public static final class DeleteUserResult extends MutationResult<DeletedUser> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteUserResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedUser value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DeleteUser mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteUserInput, DeletedUser, DeleteUserResult>
                    newDeleteUserStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteUserInput, DeletedUser> operation,
                            ConnectionRef connection,
                            Function<I, DeleteUserInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteUserResult::new);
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
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteContactResult::new);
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
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteTaskResult::new);
    }

    /** Concrete Dex Step input for a DeleteInvoice result. */
    public static final class DeleteInvoiceResult extends MutationResult<DeletedInvoice> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteInvoiceResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedInvoice value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DeleteInvoice mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteInvoiceInput, DeletedInvoice, DeleteInvoiceResult>
                    newDeleteInvoiceStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteInvoiceInput, DeletedInvoice> operation,
                            ConnectionRef connection,
                            Function<I, DeleteInvoiceInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteInvoiceResult::new);
    }

    /** Concrete Dex Step input for a DeleteExpense result. */
    public static final class DeleteExpenseResult extends MutationResult<DeletedExpense> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteExpenseResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedExpense value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DeleteExpense mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteExpenseInput, DeletedExpense, DeleteExpenseResult>
                    newDeleteExpenseStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteExpenseInput, DeletedExpense> operation,
                            ConnectionRef connection,
                            Function<I, DeleteExpenseInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteExpenseResult::new);
    }

    /** Concrete Dex Step input for a DeleteEstimate result. */
    public static final class DeleteEstimateResult extends MutationResult<DeletedEstimate> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteEstimateResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedEstimate value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DeleteEstimate mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, DeleteEstimateInput, DeletedEstimate, DeleteEstimateResult>
                    newDeleteEstimateStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteEstimateInput, DeletedEstimate> operation,
                            ConnectionRef connection,
                            Function<I, DeleteEstimateInput> mapInput) {
        return bindMutation(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteEstimateResult::new);
    }

    private static <I, T, O, R extends MutationResult<O>>
            MutationStep.ConfigBuilder<I, T, O, R> bindMutation(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Mutation<T, O> operation,
                    ConnectionRef connection,
                    Function<I, T> mapInput,
                    MutationStep.MutationResultFactory<O, R> resultFactory) {
        if (!"harvest".equals(connection.getProvider()))
            throw new IllegalArgumentException("Harvest connection provider is invalid");
        return MutationStep.newConfig(
                stepType, inputType, annotations, operation, connection, mapInput, resultFactory);
    }

    private static <I, T, O, R extends QueryResult<O>>
            QueryStep.ConfigBuilder<I, T, O, R> bindQuery(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<T, O> operation,
                    ConnectionRef connection,
                    Function<I, T> mapInput,
                    QueryStep.QueryResultFactory<O, R> resultFactory) {
        if (!"harvest".equals(connection.getProvider()))
            throw new IllegalArgumentException("Harvest connection provider is invalid");
        return QueryStep.newConfig(
                stepType, inputType, annotations, operation, connection, mapInput, resultFactory);
    }
}

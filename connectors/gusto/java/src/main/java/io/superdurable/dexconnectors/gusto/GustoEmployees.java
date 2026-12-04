// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gusto;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Gusto. */
public final class GustoEmployees {
    private GustoEmployees() {}

    /** Concrete Dex Step input for a GetEmployee result. */
    public static final class GetEmployeeResult extends QueryResult<Employee> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetEmployeeResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Employee value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetEmployee query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetEmployeeInput, Employee, GetEmployeeResult>
                    newGetEmployeeStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetEmployeeInput, Employee> operation,
                            ConnectionRef connection,
                            Function<I, GetEmployeeInput> mapInput) {
        if (!"gusto".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Gusto connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetEmployeeResult::new);
    }

    /** Concrete Dex Step input for a ListEmployees result. */
    public static final class ListEmployeesResult extends QueryResult<EmployeesPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListEmployeesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EmployeesPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListEmployees query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListEmployeesInput, EmployeesPage, ListEmployeesResult>
                    newListEmployeesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListEmployeesInput, EmployeesPage> operation,
                            ConnectionRef connection,
                            Function<I, ListEmployeesInput> mapInput) {
        if (!"gusto".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Gusto connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListEmployeesResult::new);
    }
}

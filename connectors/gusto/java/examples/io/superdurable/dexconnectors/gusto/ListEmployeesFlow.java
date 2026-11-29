// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gusto;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.gusto.GustoEmployees.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one page of employees for the selected company. */
public final class ListEmployeesFlow implements Flow<ListEmployeesInput> {
    private final QueryStep<
                    ListEmployeesInput, ListEmployeesInput, EmployeesPage, ListEmployeesResult>
            query;
    private final ReturnEmployeesPage complete = new ReturnEmployeesPage();

    /** Bind the Gusto query when the Worker registers this Flow. */
    public ListEmployeesFlow(Query<ListEmployeesInput, EmployeesPage> operation) {
        query =
                new QueryStep<
                        ListEmployeesInput, ListEmployeesInput, EmployeesPage, ListEmployeesResult>(
                        GustoEmployees.newListEmployeesStep(
                                        "ListEmployees",
                                        ListEmployeesInput.class,
                                        new StepAnnotations(
                                                "employees",
                                                "Employees",
                                                "Read one page of employees for the selected"
                                                    + " company."),
                                        operation,
                                        new ConnectionRef("gusto", "gusto"),
                                        input -> input)
                                .branch("listed", ReturnEmployeesPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGustoListEmployees";
    }

    @Override
    public StepList<ListEmployeesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:employees group-label:"Employees"
    // dex:explanation text:"Return the selected employee fields."
    public static final class ReturnEmployeesPage implements Step<ListEmployeesResult> {
        @Override
        public Class<ListEmployeesResult> getInputType() {
            return ListEmployeesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListEmployeesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

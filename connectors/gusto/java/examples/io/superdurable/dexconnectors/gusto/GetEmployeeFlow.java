// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gusto;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.gusto.GustoEmployees.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected employee. */
public final class GetEmployeeFlow implements Flow<GetEmployeeInput> {
    private final QueryStep<GetEmployeeInput, GetEmployeeInput, Employee, GetEmployeeResult> query;
    private final ReturnEmployee complete = new ReturnEmployee();

    /** Bind the Gusto query when the Worker registers this Flow. */
    public GetEmployeeFlow(Query<GetEmployeeInput, Employee> operation) {
        query =
                new QueryStep<GetEmployeeInput, GetEmployeeInput, Employee, GetEmployeeResult>(
                        GustoEmployees.newGetEmployeeStep(
                                        "GetEmployee",
                                        GetEmployeeInput.class,
                                        new StepAnnotations(
                                                "employees",
                                                "Employees",
                                                "Read the selected employee."),
                                        operation,
                                        new ConnectionRef("gusto", "gusto"),
                                        input -> input)
                                .branch("found", ReturnEmployee.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGustoGetEmployee";
    }

    @Override
    public StepList<GetEmployeeInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:employees group-label:"Employees"
    // dex:explanation text:"Return the selected employee fields."
    public static final class ReturnEmployee implements Step<GetEmployeeResult> {
        @Override
        public Class<GetEmployeeResult> getInputType() {
            return GetEmployeeResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetEmployeeResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

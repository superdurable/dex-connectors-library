// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gusto;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.cfg.*;
import com.fasterxml.jackson.databind.type.LogicalType;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.Pattern;

final class EmployeeQueries {
    private static final Pattern UUID =
            Pattern.compile("[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}");
    private static final ObjectMapper WIRE =
            GustoClient.JSON
                    .copy()
                    .enable(MapperFeature.ACCEPT_CASE_INSENSITIVE_PROPERTIES)
                    .disable(
                            DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES,
                            DeserializationFeature.ACCEPT_FLOAT_AS_INT);

    static {
        MutableCoercionConfig strings = WIRE.coercionConfigFor(LogicalType.Textual);
        for (CoercionInputShape shape :
                Arrays.asList(
                        CoercionInputShape.Integer,
                        CoercionInputShape.Float,
                        CoercionInputShape.Boolean))
            strings.setCoercion(shape, CoercionAction.Fail);
    }

    private EmployeeQueries() {}

    private static boolean validUuid(String id) {
        return id != null && UUID.matcher(id).matches();
    }

    static final class Get extends GustoClient.EmployeeQuery<GetEmployeeInput, Employee> {
        Get(GustoClient client) {
            super(client, "getEmployee", new Employee("", "", "", "", ""));
        }

        String suffix(GetEmployeeInput input) {
            if (input == null || !validUuid(input.employeeId))
                throw new IllegalArgumentException("Invalid employee UUID");
            return "/v1/employees/" + input.employeeId;
        }

        String successBranch() {
            return "found";
        }

        Employee decode(byte[] body, GetEmployeeInput input) throws IOException {
            Employee selected =
                    employee(
                            WIRE.readValue(
                                    new String(body, StandardCharsets.UTF_8), WireEmployee.class));
            if (!input.employeeId.equalsIgnoreCase(selected.employeeId))
                throw new IOException("Employee identity differs");
            return selected;
        }
    }

    static final class ListPage
            extends GustoClient.EmployeeQuery<ListEmployeesInput, EmployeesPage> {
        ListPage(GustoClient client) {
            super(client, "listEmployees", new EmployeesPage(Collections.emptyList()));
        }

        String suffix(ListEmployeesInput input) {
            if (input == null
                    || !validUuid(input.companyId)
                    || input.page < 1
                    || input.perPage < 1
                    || input.perPage > 100)
                throw new IllegalArgumentException("Invalid company UUID or page");
            return "/v1/companies/"
                    + input.companyId
                    + "/employees?page="
                    + input.page
                    + "&per="
                    + input.perPage;
        }

        String successBranch() {
            return "listed";
        }

        EmployeesPage decode(byte[] body, ListEmployeesInput input) throws IOException {
            WireEmployee[] rows =
                    WIRE.readValue(new String(body, StandardCharsets.UTF_8), WireEmployee[].class);
            if (rows == null || rows.length > 100) throw new IOException("Invalid employee page");
            List<Employee> employees = new ArrayList<>(rows.length);
            for (WireEmployee row : rows) {
                Employee selected = employee(row);
                if (!input.companyId.equalsIgnoreCase(selected.companyId))
                    throw new IOException("Company identity differs");
                employees.add(selected);
            }
            return new EmployeesPage(employees);
        }
    }

    private static Employee employee(WireEmployee row) throws IOException {
        if (row == null
                || !validUuid(row.uuid)
                || !validUuid(row.company_uuid)
                || blankName(row.first_name)
                || blankName(row.last_name)) throw new IOException("Invalid employee fields");
        return new Employee(
                row.uuid,
                row.first_name,
                row.last_name,
                row.email == null ? "" : row.email,
                row.company_uuid);
    }

    private static boolean blankName(String name) {
        return name == null
                || name.codePoints()
                        .allMatch(
                                c -> c == 0x85 || Character.isSpaceChar(c) || (c >= 9 && c <= 13));
    }

    private static class WireEmployee {
        public String uuid, company_uuid, first_name, last_name, email;
    }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.suxin;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.suxin.SuxinSteps.*;

/** Read the organization list. */
public final class ListOrganizationsFlow
        implements Flow<ListOrganizationsFlow.OrganizationRequest> {
    /** Start this query for the organizations visible to this connection. */
    @com.fasterxml.jackson.annotation.JsonPropertyOrder
    public static final class OrganizationRequest {}

    private final QueryStep<
                    OrganizationRequest,
                    ListOrganizationsInput,
                    ListOrganizationsOutput,
                    ListOrganizationsResult>
            query;
    private final ReturnOrganizations complete = new ReturnOrganizations();

    /** Bind the Suxin query when the Worker registers this Flow. */
    public ListOrganizationsFlow(Query<ListOrganizationsInput, ListOrganizationsOutput> operation) {
        query =
                new QueryStep<
                        OrganizationRequest,
                        ListOrganizationsInput,
                        ListOrganizationsOutput,
                        ListOrganizationsResult>(
                        SuxinSteps.newListOrganizationsStep(
                                        "ListOrganizations",
                                        OrganizationRequest.class,
                                        new StepAnnotations(
                                                "suxin", "Suxin", "Read the organization list."),
                                        operation,
                                        new ConnectionRef("suxin", "suxin"),
                                        input -> new ListOrganizationsInput())
                                .branch("listed", ReturnOrganizations.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSuxinListOrganizations";
    }

    @Override
    public StepList<OrganizationRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:suxin group-label:"Suxin"
    // dex:explanation text:"Return the organization list."
    public static final class ReturnOrganizations implements Step<ListOrganizationsResult> {
        @Override
        public Class<ListOrganizationsResult> getInputType() {
            return ListOrganizationsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListOrganizationsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

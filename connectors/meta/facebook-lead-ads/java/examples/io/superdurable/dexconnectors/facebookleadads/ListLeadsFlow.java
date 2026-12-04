// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.facebookleadads;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.facebookleadads.FacebookLeadAdsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of lead identities for a form. */
public final class ListLeadsFlow implements Flow<ListLeadsInput> {
    private final QueryStep<ListLeadsInput, ListLeadsInput, LeadsPage, ListLeadsResult> query;
    private final ReturnLeadsPage complete = new ReturnLeadsPage();

    /** Bind the FacebookLeadAds query when the Worker registers this Flow. */
    public ListLeadsFlow(Query<ListLeadsInput, LeadsPage> operation) {
        query =
                new QueryStep<ListLeadsInput, ListLeadsInput, LeadsPage, ListLeadsResult>(
                        FacebookLeadAdsSteps.newListLeadsStep(
                                        "ListLeads",
                                        ListLeadsInput.class,
                                        new StepAnnotations(
                                                "facebook-lead-ads",
                                                "Facebook Lead Ads",
                                                "List one page of lead identities for a form."),
                                        operation,
                                        new ConnectionRef("facebook-lead-ads", "facebook-lead-ads"),
                                        input -> input)
                                .branch("listed", ReturnLeadsPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaFacebookLeadAdsListLeads";
    }

    @Override
    public StepList<ListLeadsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:facebook-lead-ads group-label:"Facebook Lead Ads"
    // dex:explanation text:"Return the listLeads result."
    public static final class ReturnLeadsPage implements Step<ListLeadsResult> {
        @Override
        public Class<ListLeadsResult> getInputType() {
            return ListLeadsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListLeadsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

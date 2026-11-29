// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.facebookleadads;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.facebookleadads.FacebookLeadAdsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of form identities for a Facebook Page. */
public final class ListLeadFormsFlow implements Flow<ListLeadFormsInput> {
    private final QueryStep<
                    ListLeadFormsInput, ListLeadFormsInput, LeadFormsPage, ListLeadFormsResult>
            query;
    private final ReturnLeadFormsPage complete = new ReturnLeadFormsPage();

    /** Bind the FacebookLeadAds query when the Worker registers this Flow. */
    public ListLeadFormsFlow(Query<ListLeadFormsInput, LeadFormsPage> operation) {
        query =
                new QueryStep<
                        ListLeadFormsInput, ListLeadFormsInput, LeadFormsPage, ListLeadFormsResult>(
                        FacebookLeadAdsSteps.newListLeadFormsStep(
                                        "ListLeadForms",
                                        ListLeadFormsInput.class,
                                        new StepAnnotations(
                                                "facebook-lead-ads",
                                                "Facebook Lead Ads",
                                                "List one page of form identities for a Facebook"
                                                    + " Page."),
                                        operation,
                                        new ConnectionRef("facebook-lead-ads", "facebook-lead-ads"),
                                        input -> input)
                                .branch("listed", ReturnLeadFormsPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaFacebookLeadAdsListLeadForms";
    }

    @Override
    public StepList<ListLeadFormsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:facebook-lead-ads group-label:"Facebook Lead Ads"
    // dex:explanation text:"Return the listLeadForms result."
    public static final class ReturnLeadFormsPage implements Step<ListLeadFormsResult> {
        @Override
        public Class<ListLeadFormsResult> getInputType() {
            return ListLeadFormsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListLeadFormsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}

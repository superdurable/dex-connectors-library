// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

/** Inputs and acknowledgements for Resend resource actions. */
public final class ResourceActionModels {
    private ResourceActionModels() {}

    /** Select the Resend resource for stopAutomation. */
    public static final class StopAutomationInput {
        /** Resend resource identifier. */
        @JsonProperty("id")
        public final String id;

        /** Restore StopAutomationInput from wire fields. */
        @JsonCreator
        public StopAutomationInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Provider acknowledgement for stopAutomation. */
    public static final class AutomationStatus {
        /** Resend resource identifier. */
        @JsonProperty("id")
        public final String id;

        /** Resulting automation state, which must be disabled. */
        @JsonProperty("status")
        public final String status;

        /** Restore AutomationStatus from wire fields. */
        @JsonCreator
        public AutomationStatus(
                @JsonProperty("id") String id, @JsonProperty("status") String status) {
            this.id = id == null ? "" : id;
            this.status = status == null ? "" : status;
        }
    }

    /** Select the Resend resource for publishTemplate. */
    public static final class PublishTemplateInput {
        /** Resend resource identifier. */
        @JsonProperty("id")
        public final String id;

        /** Restore PublishTemplateInput from wire fields. */
        @JsonCreator
        public PublishTemplateInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Provider acknowledgement for publishTemplate. */
    public static final class TemplateReference {
        /** Resend resource identifier. */
        @JsonProperty("id")
        public final String id;

        /** Restore TemplateReference from wire fields. */
        @JsonCreator
        public TemplateReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Select the Resend resource for cancelBroadcast. */
    public static final class CancelBroadcastInput {
        /** Resend resource identifier. */
        @JsonProperty("id")
        public final String id;

        /** Restore CancelBroadcastInput from wire fields. */
        @JsonCreator
        public CancelBroadcastInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Provider acknowledgement for cancelBroadcast. */
    public static final class BroadcastReference {
        /** Resend resource identifier. */
        @JsonProperty("id")
        public final String id;

        /** Restore BroadcastReference from wire fields. */
        @JsonCreator
        public BroadcastReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Select the Resend resource for verifyDomain. */
    public static final class VerifyDomainInput {
        /** Resend resource identifier. */
        @JsonProperty("id")
        public final String id;

        /** Restore VerifyDomainInput from wire fields. */
        @JsonCreator
        public VerifyDomainInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Provider acknowledgement for verifyDomain. */
    public static final class DomainReference {
        /** Resend resource identifier. */
        @JsonProperty("id")
        public final String id;

        /** Restore DomainReference from wire fields. */
        @JsonCreator
        public DomainReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Select the Resend resource for cancelScheduledEmail. */
    public static final class CancelScheduledEmailInput {
        /** Resend resource identifier. */
        @JsonProperty("id")
        public final String id;

        /** Restore CancelScheduledEmailInput from wire fields. */
        @JsonCreator
        public CancelScheduledEmailInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Provider acknowledgement for cancelScheduledEmail. */
    public static final class EmailReference {
        /** Resend resource identifier. */
        @JsonProperty("id")
        public final String id;

        /** Restore EmailReference from wire fields. */
        @JsonCreator
        public EmailReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Select the Resend resource for verifyDomainClaim. */
    public static final class VerifyDomainClaimInput {
        /** Placeholder domain identifier. */
        @JsonProperty("domainId")
        public final String domainId;

        /** Restore VerifyDomainClaimInput from wire fields. */
        @JsonCreator
        public VerifyDomainClaimInput(@JsonProperty("domainId") String domainId) {
            this.domainId = domainId == null ? "" : domainId;
        }
    }

    /** Contact segment membership fields for ContactSegmentInput. */
    public static final class ContactSegmentInput {
        /** Contact ID or email address. */
        @JsonProperty("contactId")
        public final String contactId;

        /** Resend segment ID. */
        @JsonProperty("segmentId")
        public final String segmentId;

        /** Restore ContactSegmentInput from its wire fields. */
        @JsonCreator
        public ContactSegmentInput(
                @JsonProperty("contactId") String contactId,
                @JsonProperty("segmentId") String segmentId) {
            this.contactId = contactId == null ? "" : contactId;
            this.segmentId = segmentId == null ? "" : segmentId;
        }
    }

    /** Contact segment membership fields for ContactSegmentReference. */
    public static final class ContactSegmentReference {
        /** Provider contact ID. */
        @JsonProperty("contact_id")
        public final String contactId;

        /** Resend segment ID. */
        @JsonProperty("segment_id")
        public final String segmentId;

        /** Restore ContactSegmentReference from its wire fields. */
        @JsonCreator
        public ContactSegmentReference(
                @JsonProperty("contact_id") String contactId,
                @JsonProperty("segment_id") String segmentId) {
            this.contactId = contactId == null ? "" : contactId;
            this.segmentId = segmentId == null ? "" : segmentId;
        }
    }

    /** Contact segment membership fields for RemovedContactSegment. */
    public static final class RemovedContactSegment {
        /** Provider contact ID. */
        @JsonProperty("contact_id")
        public final String contactId;

        /** Resend segment ID. */
        @JsonProperty("segment_id")
        public final String segmentId;

        /** Whether Resend acknowledged removal. */
        @JsonProperty("deleted")
        public final boolean deleted;

        /** Restore RemovedContactSegment from its wire fields. */
        @JsonCreator
        public RemovedContactSegment(
                @JsonProperty("contact_id") String contactId,
                @JsonProperty("segment_id") String segmentId,
                @JsonProperty("deleted") boolean deleted) {
            this.contactId = contactId == null ? "" : contactId;
            this.segmentId = segmentId == null ? "" : segmentId;
            this.deleted = deleted;
        }
    }
}

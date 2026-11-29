// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

/** Resource selections and deletion acknowledgements from Resend. */
public final class ResourceDeletionModels {
    private ResourceDeletionModels() {}

    /** Wire fields for DeleteContactInput. */
    public static final class DeleteContactInput {
        /** IDOrEmail is the contact ID or email address. */
        @JsonProperty("idOrEmail")
        public final String idOrEmail;

        /** Construct DeleteContactInput from its wire fields. */
        @JsonCreator
        public DeleteContactInput(@JsonProperty("idOrEmail") String idOrEmail) {
            this.idOrEmail = idOrEmail == null ? "" : idOrEmail;
        }
    }

    /** Wire fields for DeletedContact. */
    public static final class DeletedContact {
        /** Identifier acknowledged by Resend. */
        @JsonProperty("contact")
        public final String contact;

        /** Whether Resend acknowledged the deletion. */
        @JsonProperty("deleted")
        public final boolean deleted;

        /** Construct DeletedContact from its wire fields. */
        @JsonCreator
        public DeletedContact(
                @JsonProperty("contact") String contact, @JsonProperty("deleted") boolean deleted) {
            this.contact = contact == null ? "" : contact;
            this.deleted = deleted;
        }
    }

    /** Wire fields for DeleteDomainInput. */
    public static final class DeleteDomainInput {
        /** ID is the domain ID. */
        @JsonProperty("id")
        public final String id;

        /** Construct DeleteDomainInput from its wire fields. */
        @JsonCreator
        public DeleteDomainInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for DeletedDomain. */
    public static final class DeletedDomain {
        /** Identifier acknowledged by Resend. */
        @JsonProperty("id")
        public final String id;

        /** Whether Resend acknowledged the deletion. */
        @JsonProperty("deleted")
        public final boolean deleted;

        /** Construct DeletedDomain from its wire fields. */
        @JsonCreator
        public DeletedDomain(
                @JsonProperty("id") String id, @JsonProperty("deleted") boolean deleted) {
            this.id = id == null ? "" : id;
            this.deleted = deleted;
        }
    }

    /** Wire fields for DeleteTopicInput. */
    public static final class DeleteTopicInput {
        /** ID is the topic ID. */
        @JsonProperty("id")
        public final String id;

        /** Construct DeleteTopicInput from its wire fields. */
        @JsonCreator
        public DeleteTopicInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for DeletedTopic. */
    public static final class DeletedTopic {
        /** ID is the deleted topic ID. */
        @JsonProperty("id")
        public final String id;

        /** Deleted confirms that deletion succeeded. */
        @JsonProperty("deleted")
        public final boolean deleted;

        /** Construct DeletedTopic from its wire fields. */
        @JsonCreator
        public DeletedTopic(
                @JsonProperty("id") String id, @JsonProperty("deleted") boolean deleted) {
            this.id = id == null ? "" : id;
            this.deleted = deleted;
        }
    }

    /** Wire fields for DeleteSegmentInput. */
    public static final class DeleteSegmentInput {
        /** ID is the segment ID. */
        @JsonProperty("id")
        public final String id;

        /** Construct DeleteSegmentInput from its wire fields. */
        @JsonCreator
        public DeleteSegmentInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for DeletedSegment. */
    public static final class DeletedSegment {
        /** ID is the deleted segment ID. */
        @JsonProperty("id")
        public final String id;

        /** Deleted confirms that deletion succeeded. */
        @JsonProperty("deleted")
        public final boolean deleted;

        /** Construct DeletedSegment from its wire fields. */
        @JsonCreator
        public DeletedSegment(
                @JsonProperty("id") String id, @JsonProperty("deleted") boolean deleted) {
            this.id = id == null ? "" : id;
            this.deleted = deleted;
        }
    }

    /** Wire fields for DeleteContactPropertyInput. */
    public static final class DeleteContactPropertyInput {
        /** ID is the property ID. */
        @JsonProperty("id")
        public final String id;

        /** Construct DeleteContactPropertyInput from its wire fields. */
        @JsonCreator
        public DeleteContactPropertyInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for DeletedContactProperty. */
    public static final class DeletedContactProperty {
        /** ID is the deleted property ID. */
        @JsonProperty("id")
        public final String id;

        /** Deleted confirms that deletion succeeded. */
        @JsonProperty("deleted")
        public final boolean deleted;

        /** Construct DeletedContactProperty from its wire fields. */
        @JsonCreator
        public DeletedContactProperty(
                @JsonProperty("id") String id, @JsonProperty("deleted") boolean deleted) {
            this.id = id == null ? "" : id;
            this.deleted = deleted;
        }
    }

    /** Wire fields for DeleteBroadcastInput. */
    public static final class DeleteBroadcastInput {
        /** ID is the draft broadcast ID. */
        @JsonProperty("id")
        public final String id;

        /** Construct DeleteBroadcastInput from its wire fields. */
        @JsonCreator
        public DeleteBroadcastInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for DeletedBroadcast. */
    public static final class DeletedBroadcast {
        /** ID is the deleted broadcast ID. */
        @JsonProperty("id")
        public final String id;

        /** Deleted confirms that deletion succeeded. */
        @JsonProperty("deleted")
        public final boolean deleted;

        /** Construct DeletedBroadcast from its wire fields. */
        @JsonCreator
        public DeletedBroadcast(
                @JsonProperty("id") String id, @JsonProperty("deleted") boolean deleted) {
            this.id = id == null ? "" : id;
            this.deleted = deleted;
        }
    }

    /** Wire fields for DeleteTemplateInput. */
    public static final class DeleteTemplateInput {
        /** ID is the template ID or alias. */
        @JsonProperty("id")
        public final String id;

        /** Construct DeleteTemplateInput from its wire fields. */
        @JsonCreator
        public DeleteTemplateInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for DeletedTemplate. */
    public static final class DeletedTemplate {
        /** ID is the deleted template ID. */
        @JsonProperty("id")
        public final String id;

        /** Deleted confirms the deletion. */
        @JsonProperty("deleted")
        public final boolean deleted;

        /** Construct DeletedTemplate from its wire fields. */
        @JsonCreator
        public DeletedTemplate(
                @JsonProperty("id") String id, @JsonProperty("deleted") boolean deleted) {
            this.id = id == null ? "" : id;
            this.deleted = deleted;
        }
    }

    /** Wire fields for DeleteSuppressionInput. */
    public static final class DeleteSuppressionInput {
        /** Suppression is the ID or email address. */
        @JsonProperty("suppression")
        public final String suppression;

        /** Construct DeleteSuppressionInput from its wire fields. */
        @JsonCreator
        public DeleteSuppressionInput(@JsonProperty("suppression") String suppression) {
            this.suppression = suppression == null ? "" : suppression;
        }
    }

    /** Wire fields for DeletedSuppression. */
    public static final class DeletedSuppression {
        /** ID is the removed suppression ID. */
        @JsonProperty("id")
        public final String id;

        /** Deleted confirms removal. */
        @JsonProperty("deleted")
        public final boolean deleted;

        /** Construct DeletedSuppression from its wire fields. */
        @JsonCreator
        public DeletedSuppression(
                @JsonProperty("id") String id, @JsonProperty("deleted") boolean deleted) {
            this.id = id == null ? "" : id;
            this.deleted = deleted;
        }
    }

    /** Wire fields for DeleteWebhookInput. */
    public static final class DeleteWebhookInput {
        /** ID is the webhook ID. */
        @JsonProperty("id")
        public final String id;

        /** Construct DeleteWebhookInput from its wire fields. */
        @JsonCreator
        public DeleteWebhookInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for DeletedWebhook. */
    public static final class DeletedWebhook {
        /** ID is the removed webhook ID. */
        @JsonProperty("id")
        public final String id;

        /** Deleted confirms removal. */
        @JsonProperty("deleted")
        public final boolean deleted;

        /** Construct DeletedWebhook from its wire fields. */
        @JsonCreator
        public DeletedWebhook(
                @JsonProperty("id") String id, @JsonProperty("deleted") boolean deleted) {
            this.id = id == null ? "" : id;
            this.deleted = deleted;
        }
    }

    /** Wire fields for DeleteEventInput. */
    public static final class DeleteEventInput {
        /** Identifier is the event ID or name. */
        @JsonProperty("identifier")
        public final String identifier;

        /** Construct DeleteEventInput from its wire fields. */
        @JsonCreator
        public DeleteEventInput(@JsonProperty("identifier") String identifier) {
            this.identifier = identifier == null ? "" : identifier;
        }
    }

    /** Wire fields for DeletedEvent. */
    public static final class DeletedEvent {
        /** ID is the removed event ID. */
        @JsonProperty("id")
        public final String id;

        /** Deleted confirms removal. */
        @JsonProperty("deleted")
        public final boolean deleted;

        /** Construct DeletedEvent from its wire fields. */
        @JsonCreator
        public DeletedEvent(
                @JsonProperty("id") String id, @JsonProperty("deleted") boolean deleted) {
            this.id = id == null ? "" : id;
            this.deleted = deleted;
        }
    }

    /** Wire fields for DeleteAutomationInput. */
    public static final class DeleteAutomationInput {
        /** ID is the automation ID. */
        @JsonProperty("id")
        public final String id;

        /** Construct DeleteAutomationInput from its wire fields. */
        @JsonCreator
        public DeleteAutomationInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for DeletedAutomation. */
    public static final class DeletedAutomation {
        /** ID is the removed automation ID. */
        @JsonProperty("id")
        public final String id;

        /** Deleted confirms removal. */
        @JsonProperty("deleted")
        public final boolean deleted;

        /** Construct DeletedAutomation from its wire fields. */
        @JsonCreator
        public DeletedAutomation(
                @JsonProperty("id") String id, @JsonProperty("deleted") boolean deleted) {
            this.id = id == null ? "" : id;
            this.deleted = deleted;
        }
    }

    /** Wire fields for DeleteInboxInput. */
    public static final class DeleteInboxInput {
        /** ID is the inbox ID or email address. */
        @JsonProperty("id")
        public final String id;

        /** Construct DeleteInboxInput from its wire fields. */
        @JsonCreator
        public DeleteInboxInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for DeletedInbox. */
    public static final class DeletedInbox {
        /** ID is the removed inbox ID. */
        @JsonProperty("id")
        public final String id;

        /** Deleted confirms removal. */
        @JsonProperty("deleted")
        public final boolean deleted;

        /** Construct DeletedInbox from its wire fields. */
        @JsonCreator
        public DeletedInbox(
                @JsonProperty("id") String id, @JsonProperty("deleted") boolean deleted) {
            this.id = id == null ? "" : id;
            this.deleted = deleted;
        }
    }

    /** Wire fields for DeleteInboxLabelInput. */
    public static final class DeleteInboxLabelInput {
        /** InboxID is the inbox ID or email address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** LabelID is the label ID. */
        @JsonProperty("labelId")
        public final String labelId;

        /** Construct DeleteInboxLabelInput from its wire fields. */
        @JsonCreator
        public DeleteInboxLabelInput(
                @JsonProperty("inboxId") String inboxId, @JsonProperty("labelId") String labelId) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.labelId = labelId == null ? "" : labelId;
        }
    }

    /** Wire fields for DeletedInboxLabel. */
    public static final class DeletedInboxLabel {
        /** ID is the removed label ID. */
        @JsonProperty("id")
        public final String id;

        /** Deleted confirms removal. */
        @JsonProperty("deleted")
        public final boolean deleted;

        /** Construct DeletedInboxLabel from its wire fields. */
        @JsonCreator
        public DeletedInboxLabel(
                @JsonProperty("id") String id, @JsonProperty("deleted") boolean deleted) {
            this.id = id == null ? "" : id;
            this.deleted = deleted;
        }
    }

    /** Wire fields for DeleteInboxThreadInput. */
    public static final class DeleteInboxThreadInput {
        /** InboxID is the inbox ID or address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** ThreadID is the thread ID. */
        @JsonProperty("threadId")
        public final String threadId;

        /** Construct DeleteInboxThreadInput from its wire fields. */
        @JsonCreator
        public DeleteInboxThreadInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("threadId") String threadId) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.threadId = threadId == null ? "" : threadId;
        }
    }

    /** Wire fields for DeletedInboxThread. */
    public static final class DeletedInboxThread {
        /** ID is the thread ID. */
        @JsonProperty("id")
        public final String id;

        /** Deleted is true when this call moved the thread. */
        @JsonProperty("deleted")
        public final boolean deleted;

        /** Construct DeletedInboxThread from its wire fields. */
        @JsonCreator
        public DeletedInboxThread(
                @JsonProperty("id") String id, @JsonProperty("deleted") boolean deleted) {
            this.id = id == null ? "" : id;
            this.deleted = deleted;
        }
    }

    /** Wire fields for DeleteInboxDraftInput. */
    public static final class DeleteInboxDraftInput {
        /** InboxID is the inbox ID or address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** DraftID is the draft ID. */
        @JsonProperty("draftId")
        public final String draftId;

        /** Construct DeleteInboxDraftInput from its wire fields. */
        @JsonCreator
        public DeleteInboxDraftInput(
                @JsonProperty("inboxId") String inboxId, @JsonProperty("draftId") String draftId) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.draftId = draftId == null ? "" : draftId;
        }
    }

    /** Wire fields for DeletedInboxDraft. */
    public static final class DeletedInboxDraft {
        /** ID is the removed draft ID. */
        @JsonProperty("id")
        public final String id;

        /** Deleted confirms removal. */
        @JsonProperty("deleted")
        public final boolean deleted;

        /** Construct DeletedInboxDraft from its wire fields. */
        @JsonCreator
        public DeletedInboxDraft(
                @JsonProperty("id") String id, @JsonProperty("deleted") boolean deleted) {
            this.id = id == null ? "" : id;
            this.deleted = deleted;
        }
    }
}

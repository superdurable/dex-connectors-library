// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleforms;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

import java.util.*;

/** Public inputs and results for Google Forms queries. */
public final class FormsModels {
    private FormsModels() {}

    /** GetFormInput identifies one form. */
    public static final class GetFormInput {
        /**
         * FormID is the form ID, such as the formPicker unit's formId or the ID in
         * https://docs.google.com/forms/d/FORM_ID/edit. It is also the form's Drive file ID.
         */
        public final String formId;

        /** Construct a GetFormInput wire value. */
        @JsonCreator
        public GetFormInput(@JsonProperty("formId") String formId) {
            this.formId = formId == null ? "" : formId;
        }
    }

    /** Form is one form's content in form order. */
    public static final class Form {
        /** FormID is the form ID. */
        public final String formId;

        /** Title is the title respondents see. */
        public final String title;

        /** DocumentTitle is the file name shown in Google Drive. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String documentTitle;

        /** Description is the form description respondents see. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String description;

        /**
         * ResponderURI is the link respondents open to submit a response; its ID differs from
         * FormID.
         */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String responderUri;

        /**
         * LinkedSheetID is the Google Sheets spreadsheet that collects responses, when the form has
         * one.
         */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String linkedSheetId;

        /**
         * RevisionID changes when the form content changes. Google documents it as opaque and valid
         * for only 24 hours, so compare it only between reads made close together.
         */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String revisionId;

        /** IsQuiz reports a quiz form, whose responses carry grades and a total score. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final boolean isQuiz;

        /**
         * EmailCollectionType is Google's email collection setting, such as DO_NOT_COLLECT,
         * VERIFIED, or RESPONDER_INPUT; blank when Google does not report it. Collected addresses
         * appear as FormResponse.RespondentEmail.
         */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String emailCollectionType;

        /**
         * PublishState reports whether the form is published and accepting responses; nil for a
         * legacy form without publish settings.
         */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        public final FormPublishState publishState;

        /** Items lists every item, including section headers and media, in form order. */
        public final List<FormItem> items;

        /** Construct a Form wire value. */
        @JsonCreator
        public Form(
                @JsonProperty("formId") String formId,
                @JsonProperty("title") String title,
                @JsonProperty("documentTitle") String documentTitle,
                @JsonProperty("description") String description,
                @JsonProperty("responderUri") String responderUri,
                @JsonProperty("linkedSheetId") String linkedSheetId,
                @JsonProperty("revisionId") String revisionId,
                @JsonProperty("isQuiz") boolean isQuiz,
                @JsonProperty("emailCollectionType") String emailCollectionType,
                @JsonProperty("publishState") FormPublishState publishState,
                @JsonProperty("items") List<FormItem> items) {
            this.formId = formId == null ? "" : formId;
            this.title = title == null ? "" : title;
            this.documentTitle = documentTitle == null ? "" : documentTitle;
            this.description = description == null ? "" : description;
            this.responderUri = responderUri == null ? "" : responderUri;
            this.linkedSheetId = linkedSheetId == null ? "" : linkedSheetId;
            this.revisionId = revisionId == null ? "" : revisionId;
            this.isQuiz = isQuiz;
            this.emailCollectionType = emailCollectionType == null ? "" : emailCollectionType;
            this.publishState = publishState;
            this.items = items == null ? Collections.emptyList() : items;
        }

        /** All questions in display order, including grid rows. */
        public List<FormQuestion> questions() {
            List<FormQuestion> result = new ArrayList<>();
            for (FormItem item : items) result.addAll(item.questions);
            return result;
        }

        /** Find the question identified by an answer key. */
        public Optional<FormQuestion> questionById(String id) {
            return items.stream()
                    .flatMap(item -> item.questions.stream())
                    .filter(q -> q.questionId.equals(id))
                    .findFirst();
        }
    }

    /** FormPublishState is a form's publishing state. */
    public static final class FormPublishState {
        /** IsPublished reports that the form is published and visible to responders. */
        public final boolean isPublished;

        /** IsAcceptingResponses reports that the form accepts new responses. */
        public final boolean isAcceptingResponses;

        /** Construct a FormPublishState wire value. */
        @JsonCreator
        public FormPublishState(
                @JsonProperty("isPublished") boolean isPublished,
                @JsonProperty("isAcceptingResponses") boolean isAcceptingResponses) {
            this.isPublished = isPublished;
            this.isAcceptingResponses = isAcceptingResponses;
        }
    }

    /** FormItem is one item of a form. */
    public static final class FormItem {
        /** ItemID is the item ID. */
        public final String itemId;

        /** Kind is the item kind. */
        public final String kind;

        /**
         * Title is the item title: the question text of a question item, or the shared prompt of a
         * grid.
         */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String title;

        /** Description is the item's help text. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String description;

        /**
         * Questions lists the item's questions: one for a question item, one per row for a grid,
         * and none for other kinds.
         */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final List<FormQuestion> questions;

        /** Construct a FormItem wire value. */
        @JsonCreator
        public FormItem(
                @JsonProperty("itemId") String itemId,
                @JsonProperty("kind") String kind,
                @JsonProperty("title") String title,
                @JsonProperty("description") String description,
                @JsonProperty("questions") List<FormQuestion> questions) {
            this.itemId = itemId == null ? "" : itemId;
            this.kind = kind == null ? "" : kind;
            this.title = title == null ? "" : title;
            this.description = description == null ? "" : description;
            this.questions = questions == null ? Collections.emptyList() : questions;
        }
    }

    /** FormQuestion is one question that a FormResponse can answer under QuestionID. */
    public static final class FormQuestion {
        /** QuestionID is the question ID that keys its answer in every FormResponse. */
        public final String questionId;

        /** ItemID is the ID of the item that contains the question. */
        public final String itemId;

        /**
         * Title is the question text: the item title for a question item, or the row title for a
         * grid row.
         */
        public final String title;

        /** Type is the question type. */
        public final String type;

        /** IsRequired reports that a respondent must answer the question to submit. */
        public final boolean isRequired;

        /**
         * Choices lists the options of a choice question, or the columns of a grid row, in form
         * order.
         */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final List<FormChoice> choices;

        /** Scale is the range of a scale question. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        public final FormScale scale;

        /** RatingScaleLevel is the number of icons a rating question offers. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final long ratingScaleLevel;

        /** IncludesYear reports that a date question asks for the year. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final boolean includesYear;

        /** IncludesTime reports that a date question asks for a time of day too. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final boolean includesTime;

        /**
         * IsDuration reports that a time question asks for an elapsed time instead of a time of
         * day.
         */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final boolean isDuration;

        /**
         * PointValue is the most points a quiz question awards automatically; zero for an ungraded
         * question.
         */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final long pointValue;

        /** Construct a FormQuestion wire value. */
        @JsonCreator
        public FormQuestion(
                @JsonProperty("questionId") String questionId,
                @JsonProperty("itemId") String itemId,
                @JsonProperty("title") String title,
                @JsonProperty("type") String type,
                @JsonProperty("isRequired") boolean isRequired,
                @JsonProperty("choices") List<FormChoice> choices,
                @JsonProperty("scale") FormScale scale,
                @JsonProperty("ratingScaleLevel") long ratingScaleLevel,
                @JsonProperty("includesYear") boolean includesYear,
                @JsonProperty("includesTime") boolean includesTime,
                @JsonProperty("isDuration") boolean isDuration,
                @JsonProperty("pointValue") long pointValue) {
            this.questionId = questionId == null ? "" : questionId;
            this.itemId = itemId == null ? "" : itemId;
            this.title = title == null ? "" : title;
            this.type = type == null ? "" : type;
            this.isRequired = isRequired;
            this.choices = choices == null ? Collections.emptyList() : choices;
            this.scale = scale;
            this.ratingScaleLevel = ratingScaleLevel;
            this.includesYear = includesYear;
            this.includesTime = includesTime;
            this.isDuration = isDuration;
            this.pointValue = pointValue;
        }
    }

    /** FormChoice is one option of a choice question or one column of a grid. */
    public static final class FormChoice {
        /** Value is the option text, which is also the answer value when a respondent picks it. */
        public final String value;

        /** IsOther reports the Other option, whose answer value is the respondent's own text. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final boolean isOther;

        /** Construct a FormChoice wire value. */
        @JsonCreator
        public FormChoice(
                @JsonProperty("value") String value, @JsonProperty("isOther") boolean isOther) {
            this.value = value == null ? "" : value;
            this.isOther = isOther;
        }
    }

    /** FormScale is the numeric range of a scale question. */
    public static final class FormScale {
        /** Low is the lowest selectable number. */
        public final long low;

        /** High is the highest selectable number. */
        public final long high;

        /** LowLabel describes the lowest number. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String lowLabel;

        /** HighLabel describes the highest number. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String highLabel;

        /** Construct a FormScale wire value. */
        @JsonCreator
        public FormScale(
                @JsonProperty("low") long low,
                @JsonProperty("high") long high,
                @JsonProperty("lowLabel") String lowLabel,
                @JsonProperty("highLabel") String highLabel) {
            this.low = low;
            this.high = high;
            this.lowLabel = lowLabel == null ? "" : lowLabel;
            this.highLabel = highLabel == null ? "" : highLabel;
        }
    }

    /**
     * ListResponsesInput selects one page of a form's responses. Google documents no order for the
     * listing, so read every page before treating a time as complete.
     */
    public static final class ListResponsesInput {
        /** FormID is the form ID, such as the formPicker unit's formId. */
        public final String formId;

        /**
         * SubmittedAfter keeps responses submitted after, but not at, this time with Google's
         * "timestamp &gt; N" filter; zero has no lower bound.
         */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        public final Rfc3339NanoTimestamp submittedAfter;

        /**
         * SubmittedAtOrAfter keeps responses submitted at or after this time with Google's
         * "timestamp &gt;= N" filter; zero has no lower bound. Set at most one of the two times.
         */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        public final Rfc3339NanoTimestamp submittedAtOrAfter;

        /** PageSize is 1 to 1000 responses; zero uses the connection's responsePageSize. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final long pageSize;

        /**
         * PageToken continues a listing with its NextPageToken; blank reads the first page. Google
         * requires the same form and filter as the request that returned the token.
         */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String pageToken;

        /** Construct a ListResponsesInput wire value. */
        @JsonCreator
        public ListResponsesInput(
                @JsonProperty("formId") String formId,
                @JsonProperty("submittedAfter") Rfc3339NanoTimestamp submittedAfter,
                @JsonProperty("submittedAtOrAfter") Rfc3339NanoTimestamp submittedAtOrAfter,
                @JsonProperty("pageSize") long pageSize,
                @JsonProperty("pageToken") String pageToken) {
            this.formId = formId == null ? "" : formId;
            this.submittedAfter =
                    submittedAfter != null && submittedAfter.isZero() ? null : submittedAfter;
            this.submittedAtOrAfter =
                    submittedAtOrAfter != null && submittedAtOrAfter.isZero()
                            ? null
                            : submittedAtOrAfter;
            this.pageSize = pageSize;
            this.pageToken = pageToken == null ? "" : pageToken;
        }
    }

    /** ResponsePage is one page of a form's responses in Google's order. */
    public static final class ResponsePage {
        /** FormID is the form the responses answer. */
        public final String formId;

        /**
         * Responses lists the page's responses. Google may return a short or empty page while
         * NextPageToken is set.
         */
        public final List<FormResponse> responses;

        /** NextPageToken continues the listing; blank means Google has no further pages. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String nextPageToken;

        /** Construct a ResponsePage wire value. */
        @JsonCreator
        public ResponsePage(
                @JsonProperty("formId") String formId,
                @JsonProperty("responses") List<FormResponse> responses,
                @JsonProperty("nextPageToken") String nextPageToken) {
            this.formId = formId == null ? "" : formId;
            this.responses = responses == null ? Collections.emptyList() : responses;
            this.nextPageToken = nextPageToken == null ? "" : nextPageToken;
        }
    }

    /** GetResponseInput identifies one response of one form. */
    public static final class GetResponseInput {
        /** FormID is the form ID, such as the formPicker unit's formId. */
        public final String formId;

        /** ResponseID is the response ID, such as a FormResponse ResponseID from listResponses. */
        public final String responseId;

        /** Construct a GetResponseInput wire value. */
        @JsonCreator
        public GetResponseInput(
                @JsonProperty("formId") String formId,
                @JsonProperty("responseId") String responseId) {
            this.formId = formId == null ? "" : formId;
            this.responseId = responseId == null ? "" : responseId;
        }
    }

    /** FormResponse is one submitted response with its answers keyed by question ID. */
    public static final class FormResponse {
        /**
         * ResponseID is the response ID. It stays the same when a respondent edits the response.
         */
        public final String responseId;

        /** FormID is the form the response answers. */
        public final String formId;

        /** CreatedAt is when the response was first submitted, in UTC. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        public final Rfc3339NanoTimestamp createdAt;

        /**
         * LastSubmittedAt is when the response was most recently submitted, in UTC. It is later
         * than CreatedAt after a respondent edits the response, and grade changes do not move it.
         */
        public final Rfc3339NanoTimestamp lastSubmittedAt;

        /** RespondentEmail is the respondent's address when the form collects it. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String respondentEmail;

        /**
         * TotalScore is the response's points when the form is a quiz and the response was graded.
         */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        public final Double totalScore;

        /**
         * Answers lists the answered questions sorted by question ID; Google omits a skipped
         * question.
         */
        public final List<FormAnswer> answers;

        /** Construct a FormResponse wire value. */
        @JsonCreator
        public FormResponse(
                @JsonProperty("responseId") String responseId,
                @JsonProperty("formId") String formId,
                @JsonProperty("createdAt") Rfc3339NanoTimestamp createdAt,
                @JsonProperty("lastSubmittedAt") Rfc3339NanoTimestamp lastSubmittedAt,
                @JsonProperty("respondentEmail") String respondentEmail,
                @JsonProperty("totalScore") Double totalScore,
                @JsonProperty("answers") List<FormAnswer> answers) {
            this.responseId = responseId == null ? "" : responseId;
            this.formId = formId == null ? "" : formId;
            this.createdAt = createdAt != null && createdAt.isZero() ? null : createdAt;
            this.lastSubmittedAt =
                    lastSubmittedAt == null ? Rfc3339NanoTimestamp.ZERO : lastSubmittedAt;
            this.respondentEmail = respondentEmail == null ? "" : respondentEmail;
            this.totalScore = totalScore;
            this.answers = answers == null ? Collections.emptyList() : answers;
        }

        /** Find the answer for a question ID. */
        public Optional<FormAnswer> answerByQuestionId(String id) {
            return answers.stream().filter(answer -> answer.questionId.equals(id)).findFirst();
        }
    }

    /** FormAnswer is the answer to one question. */
    public static final class FormAnswer {
        /** QuestionID is the question's ID, as Form.QuestionByID finds it. */
        public final String questionId;

        /**
         * Values holds a text answer as Google formats it: the selected option text, one value per
         * selected option for a checkbox question, the entered text, or a number, date, or time as
         * text. See QuestionType for each format.
         */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final List<String> values;

        /** Files lists the Google Drive files uploaded to a file upload question. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final List<FormAnswerFile> files;

        /** Grade is the answer's grade when the form is a quiz. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        public final FormAnswerGrade grade;

        /** Construct a FormAnswer wire value. */
        @JsonCreator
        public FormAnswer(
                @JsonProperty("questionId") String questionId,
                @JsonProperty("values") List<String> values,
                @JsonProperty("files") List<FormAnswerFile> files,
                @JsonProperty("grade") FormAnswerGrade grade) {
            this.questionId = questionId == null ? "" : questionId;
            this.values = values == null ? Collections.emptyList() : values;
            this.files = files == null ? Collections.emptyList() : files;
            this.grade = grade;
        }
    }

    /** FormAnswerFile is one file uploaded to a file upload question. */
    public static final class FormAnswerFile {
        /** FileID is the uploaded file's Google Drive file ID. */
        public final String fileId;

        /** FileName is the file name stored in Google Drive. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String fileName;

        /** MimeType is the file's MIME type in Google Drive. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String mimeType;

        /** Construct a FormAnswerFile wire value. */
        @JsonCreator
        public FormAnswerFile(
                @JsonProperty("fileId") String fileId,
                @JsonProperty("fileName") String fileName,
                @JsonProperty("mimeType") String mimeType) {
            this.fileId = fileId == null ? "" : fileId;
            this.fileName = fileName == null ? "" : fileName;
            this.mimeType = mimeType == null ? "" : mimeType;
        }
    }

    /** FormAnswerGrade is the grade of one quiz answer. */
    public static final class FormAnswerGrade {
        /** Score is the points awarded for the answer. */
        public final double score;

        /** IsCorrect reports a correct answer; a zero score does not imply an incorrect one. */
        public final boolean isCorrect;

        /** Construct a FormAnswerGrade wire value. */
        @JsonCreator
        public FormAnswerGrade(
                @JsonProperty("score") double score, @JsonProperty("isCorrect") boolean isCorrect) {
            this.score = score;
            this.isCorrect = isCorrect;
        }
    }
}

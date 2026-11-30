// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::Rfc3339NanoTimestamp;
use serde::{Deserialize, Serialize};

/// GetFormInput identifies one form.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetFormInput {
    /// FormID is the form ID, such as the formPicker unit's formId or the ID in https://docs.google.com/forms/d/FORM_ID/edit. It is also the form's Drive file ID.
    pub form_id: String,
}

/// Form is one form's content in form order.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Form {
    /// FormID is the form ID.
    pub form_id: String,
    /// Title is the title respondents see.
    pub title: String,
    /// DocumentTitle is the file name shown in Google Drive.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub document_title: String,
    /// Description is the form description respondents see.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// ResponderURI is the link respondents open to submit a response; its ID differs from FormID.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub responder_uri: String,
    /// LinkedSheetID is the Google Sheets spreadsheet that collects responses, when the form has one.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub linked_sheet_id: String,
    /// RevisionID changes when the form content changes. Google documents it as opaque and valid for only 24 hours, so compare it only between reads made close together.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub revision_id: String,
    /// IsQuiz reports a quiz form, whose responses carry grades and a total score.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub is_quiz: bool,
    /// EmailCollectionType is Google's email collection setting, such as DO_NOT_COLLECT, VERIFIED, or RESPONDER_INPUT; blank when Google does not report it. Collected addresses appear as FormResponse.RespondentEmail.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub email_collection_type: String,
    /// PublishState reports whether the form is published and accepting responses; nil for a legacy form without publish settings.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub publish_state: Option<FormPublishState>,
    /// Items lists every item, including section headers and media, in form order.
    pub items: Vec<FormItem>,
}

/// FormPublishState is a form's publishing state.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct FormPublishState {
    /// IsPublished reports that the form is published and visible to responders.
    pub is_published: bool,
    /// IsAcceptingResponses reports that the form accepts new responses.
    pub is_accepting_responses: bool,
}

/// FormItem is one item of a form.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct FormItem {
    /// ItemID is the item ID.
    pub item_id: String,
    /// Kind is the item kind.
    pub kind: String,
    /// Title is the item title: the question text of a question item, or the shared prompt of a grid.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub title: String,
    /// Description is the item's help text.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// Questions lists the item's questions: one for a question item, one per row for a grid, and none for other kinds.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub questions: Vec<FormQuestion>,
}

/// FormQuestion is one question that a FormResponse can answer under QuestionID.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct FormQuestion {
    /// QuestionID is the question ID that keys its answer in every FormResponse.
    pub question_id: String,
    /// ItemID is the ID of the item that contains the question.
    pub item_id: String,
    /// Title is the question text: the item title for a question item, or the row title for a grid row.
    pub title: String,
    /// Type is the question type.
    pub r#type: String,
    /// IsRequired reports that a respondent must answer the question to submit.
    pub is_required: bool,
    /// Choices lists the options of a choice question, or the columns of a grid row, in form order.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub choices: Vec<FormChoice>,
    /// Scale is the range of a scale question.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub scale: Option<FormScale>,
    /// RatingScaleLevel is the number of icons a rating question offers.
    #[serde(skip_serializing_if = "is_zero_integer")]
    pub rating_scale_level: i64,
    /// IncludesYear reports that a date question asks for the year.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub includes_year: bool,
    /// IncludesTime reports that a date question asks for a time of day too.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub includes_time: bool,
    /// IsDuration reports that a time question asks for an elapsed time instead of a time of day.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub is_duration: bool,
    /// PointValue is the most points a quiz question awards automatically; zero for an ungraded question.
    #[serde(skip_serializing_if = "is_zero_integer")]
    pub point_value: i64,
}

/// FormChoice is one option of a choice question or one column of a grid.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct FormChoice {
    /// Value is the option text, which is also the answer value when a respondent picks it.
    pub value: String,
    /// IsOther reports the Other option, whose answer value is the respondent's own text.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub is_other: bool,
}

/// FormScale is the numeric range of a scale question.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct FormScale {
    /// Low is the lowest selectable number.
    pub low: i64,
    /// High is the highest selectable number.
    pub high: i64,
    /// LowLabel describes the lowest number.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub low_label: String,
    /// HighLabel describes the highest number.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub high_label: String,
}

/// ListResponsesInput selects one page of a form's responses. Google documents no order for the listing, so read every page before treating a time as complete.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListResponsesInput {
    /// FormID is the form ID, such as the formPicker unit's formId.
    pub form_id: String,
    /// SubmittedAfter keeps responses submitted after, but not at, this time with Google's "timestamp > N" filter; zero has no lower bound.
    #[serde(skip_serializing_if = "Rfc3339NanoTimestamp::is_zero")]
    pub submitted_after: Rfc3339NanoTimestamp,
    /// SubmittedAtOrAfter keeps responses submitted at or after this time with Google's "timestamp >= N" filter; zero has no lower bound. Set at most one of the two times.
    #[serde(skip_serializing_if = "Rfc3339NanoTimestamp::is_zero")]
    pub submitted_at_or_after: Rfc3339NanoTimestamp,
    /// PageSize is 1 to 1000 responses; zero uses the connection's responsePageSize.
    #[serde(skip_serializing_if = "is_zero_integer")]
    pub page_size: i64,
    /// PageToken continues a listing with its NextPageToken; blank reads the first page. Google requires the same form and filter as the request that returned the token.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub page_token: String,
}

/// ResponsePage is one page of a form's responses in Google's order.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ResponsePage {
    /// FormID is the form the responses answer.
    pub form_id: String,
    /// Responses lists the page's responses. Google may return a short or empty page while NextPageToken is set.
    pub responses: Vec<FormResponse>,
    /// NextPageToken continues the listing; blank means Google has no further pages.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_page_token: String,
}

/// GetResponseInput identifies one response of one form.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetResponseInput {
    /// FormID is the form ID, such as the formPicker unit's formId.
    pub form_id: String,
    /// ResponseID is the response ID, such as a FormResponse ResponseID from listResponses.
    pub response_id: String,
}

/// FormResponse is one submitted response with its answers keyed by question ID.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct FormResponse {
    /// ResponseID is the response ID. It stays the same when a respondent edits the response.
    pub response_id: String,
    /// FormID is the form the response answers.
    pub form_id: String,
    /// CreatedAt is when the response was first submitted, in UTC.
    #[serde(skip_serializing_if = "Rfc3339NanoTimestamp::is_zero")]
    pub created_at: Rfc3339NanoTimestamp,
    /// LastSubmittedAt is when the response was most recently submitted, in UTC. It is later than CreatedAt after a respondent edits the response, and grade changes do not move it.
    pub last_submitted_at: Rfc3339NanoTimestamp,
    /// RespondentEmail is the respondent's address when the form collects it.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub respondent_email: String,
    /// TotalScore is the response's points when the form is a quiz and the response was graded.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub total_score: Option<f64>,
    /// Answers lists the answered questions sorted by question ID; Google omits a skipped question.
    pub answers: Vec<FormAnswer>,
}

/// FormAnswer is the answer to one question.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct FormAnswer {
    /// QuestionID is the question's ID, as Form.QuestionByID finds it.
    pub question_id: String,
    /// Values holds a text answer as Google formats it: the selected option text, one value per selected option for a checkbox question, the entered text, or a number, date, or time as text. See QuestionType for each format.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub values: Vec<String>,
    /// Files lists the Google Drive files uploaded to a file upload question.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub files: Vec<FormAnswerFile>,
    /// Grade is the answer's grade when the form is a quiz.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub grade: Option<FormAnswerGrade>,
}

/// FormAnswerFile is one file uploaded to a file upload question.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct FormAnswerFile {
    /// FileID is the uploaded file's Google Drive file ID.
    pub file_id: String,
    /// FileName is the file name stored in Google Drive.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub file_name: String,
    /// MimeType is the file's MIME type in Google Drive.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub mime_type: String,
}

/// FormAnswerGrade is the grade of one quiz answer.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct FormAnswerGrade {
    /// Score is the points awarded for the answer.
    pub score: f64,
    /// IsCorrect reports a correct answer; a zero score does not imply an incorrect one.
    pub is_correct: bool,
}

fn is_zero_integer(value: &i64) -> bool {
    *value == 0
}

impl Form {
    /// Iterate over the questions in display order, including individual grid rows.
    pub fn questions(&self) -> impl Iterator<Item = &FormQuestion> {
        self.items.iter().flat_map(|item| item.questions.iter())
    }
    /// Find the question whose ID keys an answer.
    pub fn question_by_id(&self, id: &str) -> Option<&FormQuestion> {
        self.questions().find(|q| q.question_id == id)
    }
}
impl FormResponse {
    /// Find the respondent's answer for a question ID.
    pub fn answer_by_question_id(&self, id: &str) -> Option<&FormAnswer> {
        self.answers.iter().find(|a| a.question_id == id)
    }
}

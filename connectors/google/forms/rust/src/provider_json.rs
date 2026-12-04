// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::models::*;
use dex_connectors_sdk::Rfc3339NanoTimestamp;
use serde::{
    Deserialize, Deserializer,
    de::{MapAccess, Visitor},
};
use serde_json::value::RawValue;
use std::{
    borrow::Cow,
    collections::{BTreeMap, HashSet},
    fmt,
};

trait ReadField: Default {
    fn read(&mut self, raw: &RawValue) -> Option<()>;
}
macro_rules! scalar {
    ($($t:ty),+) => {$(impl ReadField for $t {
        fn read(&mut self,raw:&RawValue)->Option<()> {
            if raw.get()!="null"{*self=serde_json::from_str(raw.get()).ok()?;}
            Some(())
        }
    })+};
}
scalar!(String, bool, i64, f64, Rfc3339NanoTimestamp);
impl<T: ReadField> ReadField for Option<T> {
    fn read(&mut self, raw: &RawValue) -> Option<()> {
        if raw.get() == "null" {
            *self = None;
            Some(())
        } else {
            self.get_or_insert_with(T::default).read(raw)
        }
    }
}
impl<T: ReadField> ReadField for Vec<T> {
    fn read(&mut self, raw: &RawValue) -> Option<()> {
        if raw.get() == "null" {
            self.clear();
            return Some(());
        }
        let rows: Vec<&RawValue> = serde_json::from_str(raw.get()).ok()?;
        self.resize_with(rows.len(), T::default);
        for (output, row) in self.iter_mut().zip(rows) {
            output.read(row)?;
        }
        Some(())
    }
}
impl<T: ReadField> ReadField for BTreeMap<String, T> {
    fn read(&mut self, raw: &RawValue) -> Option<()> {
        if raw.get() == "null" {
            self.clear();
            return Some(());
        }
        for (key, field) in serde_json::from_str::<Members>(raw.get()).ok()?.0 {
            let mut entry = T::default();
            entry.read(field)?;
            self.insert(key, entry);
        }
        Some(())
    }
}
#[derive(Default)]
struct Present;
impl ReadField for Present {
    fn read(&mut self, _: &RawValue) -> Option<()> {
        Some(())
    }
}

// Go merges repeated struct fields in wire order and matches their names case-insensitively.
struct Members<'a>(Vec<(String, &'a RawValue)>);
impl<'de> Deserialize<'de> for Members<'de> {
    fn deserialize<D: Deserializer<'de>>(decoder: D) -> Result<Self, D::Error> {
        struct Object;
        impl<'de> Visitor<'de> for Object {
            type Value = Members<'de>;
            fn expecting(&self, f: &mut fmt::Formatter) -> fmt::Result {
                f.write_str("a Google Forms resource object")
            }
            fn visit_map<A: MapAccess<'de>>(self, mut map: A) -> Result<Self::Value, A::Error> {
                let mut fields = Vec::new();
                while let Some(entry) = map.next_entry()? {
                    fields.push(entry);
                }
                Ok(Members(fields))
            }
        }
        decoder.deserialize_map(Object)
    }
}
macro_rules! record {
    ($type:ident { $($field:ident : $wire:literal => $value:ty),* $(,)? }) => {
        #[derive(Default)]
        struct $type { $($field:$value,)* }
        impl ReadField for $type{
            fn read(&mut self,raw:&RawValue)->Option<()> {
                if raw.get()=="null"{return Some(());}
                for (name,value) in serde_json::from_str::<Members>(raw.get()).ok()?.0{
                    let folded=name.replace('ſ',"s").replace('K',"k").to_ascii_lowercase();
                    match folded.as_str(){$($wire=>self.$field.read(value)?,)* _=>{}}
                }
                Some(())
            }
        }
    };
}
record! { FormResource {
    form_id:"formid"=>String,
    info:"info"=>FormInfo,
    settings:"settings"=>Settings,
    items:"items"=>Vec<Item>,
    revision_id:"revisionid"=>String,
    responder_uri:"responderuri"=>String,
    linked_sheet_id:"linkedsheetid"=>String,
    publish_settings:"publishsettings"=>Option<PublishSettings>,
} }
record! { FormInfo {
    title:"title"=>String,
    document_title:"documenttitle"=>String,
    description:"description"=>String,
} }
record! { Settings {
    quiz_settings:"quizsettings"=>QuizSettings,
    email_collection_type:"emailcollectiontype"=>String,
} }
record! { QuizSettings {
    is_quiz:"isquiz"=>bool,
} }
record! { PublishSettings {
    publish_state:"publishstate"=>Option<Publishing>,
} }
record! { Publishing {
    is_published:"ispublished"=>bool,
    is_accepting_responses:"isacceptingresponses"=>bool,
} }
record! { Item {
    item_id:"itemid"=>String,
    title:"title"=>String,
    description:"description"=>String,
    question_item:"questionitem"=>Option<QuestionItem>,
    question_group_item:"questiongroupitem"=>Option<Group>,
    page_break_item:"pagebreakitem"=>Option<Present>,
    text_item:"textitem"=>Option<Present>,
    image_item:"imageitem"=>Option<Present>,
    video_item:"videoitem"=>Option<Present>,
} }
record! { QuestionItem {
    question:"question"=>Question,
} }
record! { Group {
    questions:"questions"=>Vec<Question>,
    grid:"grid"=>Option<Grid>,
} }
record! { Grid {
    columns:"columns"=>Choice,
} }
record! { Choice {
    kind:"type"=>String,
    options:"options"=>Vec<ChoiceOption>,
} }
record! { ChoiceOption {
    value:"value"=>String,
    is_other:"isother"=>bool,
} }
record! { Question {
    question_id:"questionid"=>String,
    required:"required"=>bool,
    grading:"grading"=>Option<Grading>,
    choice_question:"choicequestion"=>Option<Choice>,
    text_question:"textquestion"=>Option<TextQuestion>,
    scale_question:"scalequestion"=>Option<Scale>,
    date_question:"datequestion"=>Option<DateQuestion>,
    time_question:"timequestion"=>Option<TimeQuestion>,
    file_upload_question:"fileuploadquestion"=>Option<Present>,
    row_question:"rowquestion"=>Option<Row>,
    rating_question:"ratingquestion"=>Option<Rating>,
} }
record! { Grading {
    point_value:"pointvalue"=>i64,
} }
record! { TextQuestion {
    paragraph:"paragraph"=>bool,
} }
record! { Scale {
    low:"low"=>i64,
    high:"high"=>i64,
    low_label:"lowlabel"=>String,
    high_label:"highlabel"=>String,
} }
record! { DateQuestion {
    include_time:"includetime"=>bool,
    include_year:"includeyear"=>bool,
} }
record! { TimeQuestion {
    duration:"duration"=>bool,
} }
record! { Row {
    title:"title"=>String,
} }
record! { Rating {
    rating_scale_level:"ratingscalelevel"=>i64,
} }
record! { ResponseList {
    responses:"responses"=>Vec<Response>,
    next_page_token:"nextpagetoken"=>String,
} }
record! { Response {
    form_id:"formid"=>String,
    response_id:"responseid"=>String,
    create_time:"createtime"=>Rfc3339NanoTimestamp,
    last_submitted_time:"lastsubmittedtime"=>Rfc3339NanoTimestamp,
    respondent_email:"respondentemail"=>String,
    total_score:"totalscore"=>Option<f64>,
    answers:"answers"=>BTreeMap<String,Answer>,
} }
record! { Answer {
    question_id:"questionid"=>String,
    grade:"grade"=>Option<Grade>,
    text_answers:"textanswers"=>Option<Texts>,
    file_upload_answers:"fileuploadanswers"=>Option<Files>,
} }
record! { Grade {
    score:"score"=>f64,
    correct:"correct"=>bool,
} }
record! { Texts {
    answers:"answers"=>Vec<TextValue>,
} }
record! { TextValue {
    value:"value"=>String,
} }
record! { Files {
    answers:"answers"=>Vec<File>,
} }
record! { File {
    file_id:"fileid"=>String,
    file_name:"filename"=>String,
    mime_type:"mimetype"=>String,
} }
pub(super) fn provider_json(body: &[u8]) -> Cow<'_, str> {
    let text = String::from_utf8_lossy(body);
    let bytes = text.as_bytes();
    let mut result = String::new();
    let (mut cursor, mut previous) = (0, 0);
    while let Some(distance) = bytes[cursor..].iter().position(|byte| *byte == b'\\') {
        cursor += distance;
        if let Some(unit) = escape_unit(bytes, cursor) {
            if (0xD800..=0xDBFF).contains(&unit)
                && escape_unit(bytes, cursor + 6)
                    .is_some_and(|next| (0xDC00..=0xDFFF).contains(&next))
            {
                cursor += 12;
                continue;
            }
            if (0xD800..=0xDFFF).contains(&unit) {
                result.push_str(&text[previous..cursor]);
                result.push('\u{FFFD}');
                previous = cursor + 6;
            }
            cursor += 6;
        } else {
            cursor = (cursor + 2).min(bytes.len());
        }
    }
    if previous == 0 {
        text
    } else {
        result.push_str(&text[previous..]);
        Cow::Owned(result)
    }
}
fn escape_unit(bytes: &[u8], offset: usize) -> Option<u16> {
    let escape = bytes.get(offset..offset + 6)?;
    if !escape.starts_with(b"\\u") || !escape[2..].iter().all(u8::is_ascii_hexdigit) {
        return None;
    }
    u16::from_str_radix(std::str::from_utf8(&escape[2..]).ok()?, 16).ok()
}

fn decode<T: ReadField>(body: &[u8]) -> Option<T> {
    let wire = provider_json(body);
    let raw = serde_json::from_str(&wire).ok()?;
    let mut value = T::default();
    value.read(raw)?;
    Some(value)
}
impl Choice {
    fn project(&self, grid: bool) -> (String, Vec<FormChoice>) {
        let kind = match (self.kind.as_str(), grid) {
            ("RADIO", false) => "radio",
            ("RADIO", true) => "radioGrid",
            ("CHECKBOX", false) => "checkbox",
            ("CHECKBOX", true) => "checkboxGrid",
            ("DROP_DOWN", false) => "dropDown",
            _ => "unknown",
        };
        (
            kind.into(),
            self.options
                .iter()
                .map(|o| FormChoice {
                    value: o.value.clone(),
                    is_other: o.is_other,
                })
                .collect(),
        )
    }
}
impl Question {
    fn project(self, item_id: &str, title: &str, columns: Option<&Choice>) -> Option<FormQuestion> {
        if self.question_id.is_empty() {
            return None;
        }
        if [
            self.choice_question.is_some(),
            self.text_question.is_some(),
            self.scale_question.is_some(),
            self.date_question.is_some(),
            self.time_question.is_some(),
            self.file_upload_question.is_some(),
            self.rating_question.is_some(),
            self.row_question.is_some(),
        ]
        .into_iter()
        .filter(|v| *v)
        .count()
            > 1
        {
            return None;
        }
        let mut q = FormQuestion {
            question_id: self.question_id,
            item_id: item_id.into(),
            title: title.into(),
            r#type: "unknown".into(),
            is_required: self.required,
            point_value: self.grading.map_or(0, |g| g.point_value),
            ..Default::default()
        };
        if let Some(choice) = self.choice_question {
            (q.r#type, q.choices) = choice.project(false);
        }
        if let Some(text) = self.text_question {
            q.r#type = if text.paragraph {
                "paragraph"
            } else {
                "shortText"
            }
            .into();
        }
        if let Some(scale) = self.scale_question {
            q.r#type = "scale".into();
            q.scale = Some(FormScale {
                low: scale.low,
                high: scale.high,
                low_label: scale.low_label,
                high_label: scale.high_label,
            });
        }
        if let Some(date) = self.date_question {
            q.r#type = "date".into();
            q.includes_year = date.include_year;
            q.includes_time = date.include_time;
        }
        if let Some(time) = self.time_question {
            q.r#type = "time".into();
            q.is_duration = time.duration;
        }
        if self.file_upload_question.is_some() {
            q.r#type = "fileUpload".into();
        }
        if let Some(rating) = self.rating_question {
            q.r#type = "rating".into();
            q.rating_scale_level = rating.rating_scale_level;
        }
        if self.row_question.is_some()
            && let Some(choice) = columns
        {
            (q.r#type, q.choices) = choice.project(true);
        }
        Some(q)
    }
}
impl Item {
    fn project(self) -> Option<FormItem> {
        if self.item_id.is_empty() {
            return None;
        }
        let kinds = [
            ("question", self.question_item.is_some()),
            ("questionGroup", self.question_group_item.is_some()),
            ("pageBreak", self.page_break_item.is_some()),
            ("text", self.text_item.is_some()),
            ("image", self.image_item.is_some()),
            ("video", self.video_item.is_some()),
        ];
        let mut present = kinds.iter().filter(|(_, present)| *present);
        let kind = present.next().map_or("unknown", |(k, _)| k);
        if present.next().is_some() {
            return None;
        }
        let mut item = FormItem {
            item_id: self.item_id,
            title: self.title,
            description: self.description,
            kind: kind.into(),
            questions: Vec::new(),
        };
        if let Some(one) = self.question_item {
            item.questions
                .push(one.question.project(&item.item_id, &item.title, None)?);
        }
        if let Some(group) = self.question_group_item {
            let columns = group.grid.as_ref().map(|g| &g.columns);
            for q in group.questions {
                let title = q
                    .row_question
                    .as_ref()
                    .map(|r| r.title.clone())
                    .unwrap_or_default();
                item.questions
                    .push(q.project(&item.item_id, &title, columns)?);
            }
        }
        Some(item)
    }
}
pub(super) fn form(body: &[u8], expected: &str) -> Option<Form> {
    let entry: FormResource = decode(body)?;
    if entry.form_id != expected {
        return None;
    }
    let items = entry
        .items
        .into_iter()
        .map(Item::project)
        .collect::<Option<Vec<_>>>()?;
    let mut ids = HashSet::new();
    if !items
        .iter()
        .flat_map(|item| &item.questions)
        .all(|q| ids.insert(&q.question_id))
    {
        return None;
    }
    Some(Form {
        form_id: entry.form_id,
        title: entry.info.title,
        document_title: entry.info.document_title,
        description: entry.info.description,
        responder_uri: entry.responder_uri,
        linked_sheet_id: entry.linked_sheet_id,
        revision_id: entry.revision_id,
        is_quiz: entry.settings.quiz_settings.is_quiz,
        email_collection_type: entry.settings.email_collection_type,
        publish_state: entry
            .publish_settings
            .and_then(|s| s.publish_state)
            .map(|s| FormPublishState {
                is_published: s.is_published,
                is_accepting_responses: s.is_accepting_responses,
            }),
        items,
    })
}
impl Response {
    fn project(self, form_id: &str) -> Option<FormResponse> {
        if !super::valid_id(&self.response_id)
            || self.last_submitted_time.is_zero()
            || (!self.form_id.is_empty() && self.form_id != form_id)
        {
            return None;
        }
        let mut answers = Vec::new();
        for (question_id, answer) in self.answers {
            if question_id.is_empty()
                || (!answer.question_id.is_empty() && answer.question_id != question_id)
            {
                return None;
            }
            let mut files = Vec::new();
            for file in answer
                .file_upload_answers
                .into_iter()
                .flat_map(|a| a.answers)
            {
                if !super::valid_id(&file.file_id) {
                    return None;
                }
                files.push(FormAnswerFile {
                    file_id: file.file_id,
                    file_name: file.file_name,
                    mime_type: file.mime_type,
                });
            }
            answers.push(FormAnswer {
                question_id,
                files,
                values: answer
                    .text_answers
                    .into_iter()
                    .flat_map(|a| a.answers.into_iter().map(|t| t.value))
                    .collect(),
                grade: answer.grade.map(|g| FormAnswerGrade {
                    score: g.score,
                    is_correct: g.correct,
                }),
            });
        }
        Some(FormResponse {
            response_id: self.response_id,
            form_id: form_id.into(),
            created_at: self.create_time.to_utc(),
            last_submitted_at: self.last_submitted_time.to_utc(),
            respondent_email: self.respondent_email,
            total_score: self.total_score,
            answers,
        })
    }
}
pub(super) fn response(body: &[u8], form_id: &str, response_id: &str) -> Option<FormResponse> {
    let entry: Response = decode(body)?;
    if entry.response_id != response_id {
        return None;
    }
    entry.project(form_id)
}
pub(super) fn page(body: &[u8], form_id: &str, page_size: usize) -> Option<ResponsePage> {
    let list: ResponseList = decode(body)?;
    if list.responses.len() > page_size {
        return None;
    }
    let responses = list
        .responses
        .into_iter()
        .map(|r| r.project(form_id))
        .collect::<Option<Vec<_>>>()?;
    let mut ids = HashSet::new();
    if !responses.iter().all(|r| ids.insert(&r.response_id)) {
        return None;
    }
    Some(ResponsePage {
        form_id: form_id.into(),
        responses,
        next_page_token: list.next_page_token,
    })
}

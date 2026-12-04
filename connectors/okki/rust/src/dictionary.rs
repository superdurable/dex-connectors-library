// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::provider_fields::OkkiFields;
use serde::{Deserialize, Serialize};

/// Select the company field dictionary configured by the connection.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
pub struct ListCustomerFieldsInput {}
/// Metadata for one OKKI company field.
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq)]
#[serde(rename_all = "camelCase")]
pub struct CustomerField {
    /// Tenant field ID as returned by OKKI.
    pub id: String,
    /// Field label in the company's CRM.
    pub name: String,
    /// Positive provider field type code.
    pub field_type: i64,
}
/// Up to 500 field definitions in provider order.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
pub struct CustomerFields {
    /// Definitions with nonempty IDs.
    pub fields: Vec<CustomerField>,
}
pub(super) fn parse(body: &[u8]) -> Option<(i64, Option<CustomerFields>)> {
    let root: OkkiFields = serde_json::from_str(std::str::from_utf8(body).ok()?).ok()?;
    let code = root.optional::<i64>("code").ok()??;
    let rows = root.optional::<Vec<Option<OkkiFields>>>("data").ok()?;
    let Some(rows) = rows else {
        return Some((code, None));
    };
    let mut result = (rows.len() <= 500).then(CustomerFields::default);
    for row in rows {
        let row = row.unwrap_or_default();
        let name = row.optional::<String>("name").ok()?.unwrap_or_default();
        let field_type = row.optional::<i64>("field_type").ok()?.unwrap_or_default();
        let Some(fields) = result.as_mut() else {
            continue;
        };
        let id = match row.raw("id") {
            Some("null") => continue,
            Some(raw) if raw.starts_with('"') => serde_json::from_str::<String>(raw).ok()?,
            Some(raw)
                if raw
                    .as_bytes()
                    .first()
                    .is_some_and(|c| c.is_ascii_digit() || *c == b'-') =>
            {
                raw.to_owned()
            }
            _ => {
                result = None;
                continue;
            }
        };
        if id.is_empty() {
            continue;
        }
        if id.len() > 128 || name.is_empty() || name.len() > 512 || field_type <= 0 {
            result = None;
            continue;
        }
        fields.fields.push(CustomerField {
            id,
            name,
            field_type,
        });
    }
    Some((code, result))
}

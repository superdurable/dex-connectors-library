// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_tencent_wecom::SendApplicationMessageInput;
use serde_json::Value;

#[test]
fn reproduces_recorded_application_posts() {
    let recordings: Value = serde_json::from_str(include_str!("support/scenarios.json")).unwrap();
    let mut posts = 0;
    for scenario in recordings["scenarios"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|s| s["operation"] == "sendApplicationMessage")
    {
        for exchange in scenario["exchanges"]
            .as_array()
            .unwrap()
            .iter()
            .filter(|e| e["method"] == "POST")
        {
            let input: SendApplicationMessageInput =
                serde_json::from_value(scenario["input"].clone()).unwrap();
            let expected = &exchange["requestBody"];
            assert_eq!(
                serde_json::from_slice::<Value>(
                    &input
                        .request_body(expected["agentid"].as_u64().unwrap())
                        .unwrap()
                )
                .unwrap(),
                *expected
            );
            posts += 1;
        }
    }
    assert!(posts >= 2);
}

#[test]
fn preserves_byte_order_and_go_escaping_for_duplicate_checking() {
    let mut input = SendApplicationMessageInput {
        to_all_members: true,
        message_type: "markdown".into(),
        content: "<&>\u{2028}\u{2029}".into(),
        ..Default::default()
    };
    let expected = br#"{"touser":"@all","msgtype":"markdown","agentid":1,"markdown":{"content":"\u003c\u0026\u003e\u2028\u2029"},"enable_duplicate_check":1,"duplicate_check_interval":14400}"#;
    assert_eq!(input.request_body(1).unwrap(), expected);
    input.to_user_ids.push("member".into());
    assert!(input.request_body(1).is_err());
    input.to_all_members = false;
    input.is_confidential = true;
    assert!(input.request_body(1).is_err());
    input.message_type = "text".into();
    input.content = "é".repeat(1024);
    assert!(input.request_body(1).is_ok());
    input.content.push('x');
    assert!(input.request_body(1).is_err());
}

#[test]
fn validates_recipient_boundaries() {
    let mut input: SendApplicationMessageInput = serde_json::from_str(r#"{"toUserIds":null,"toDepartmentIds":["9999999999"],"toTagIds":null,"messageType":"text","content":"message"}"#).unwrap();
    assert!(input.request_body(9_999_999_999).is_ok());
    assert!(input.request_body(10_000_000_000).is_err());
    for group in ["", "01", "0", "-1", "10000000000", "９"] {
        input.to_department_ids = vec![group.into()];
        assert!(input.request_body(1).is_err());
    }
    input.to_department_ids.clear();
    for user in ["", "@all", "a|b", "a b", "用户"] {
        input.to_user_ids = vec![user.into()];
        assert!(input.request_body(1).is_err());
    }
    input.to_user_ids = vec!["u".repeat(64); 1000];
    input.to_tag_ids = vec!["2".into(); 100];
    assert!(input.request_body(1).is_ok());
    input.to_tag_ids.push("3".into());
    assert!(input.request_body(1).is_err());
    input.to_tag_ids.clear();
    input.to_user_ids.push("u".into());
    assert!(input.request_body(1).is_err());
}

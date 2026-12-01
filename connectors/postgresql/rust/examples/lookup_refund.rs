// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_postgresql::{
    Client, QueryRowsInput, QueryRowsOperation, RowSet, new_query_rows_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use serde::{Deserialize, Serialize};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "postgresql";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct RefundLookup {
    order_id: String,
}

// dex:group group-id:refund-ledger group-label:"Refund ledger"
// dex:explanation text:"Return the refund ledger rows for the selected order."
struct ReturnRefund;

impl Step for ReturnRefund {
    type Input = QueryResult<Option<RowSet>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct LookupRefundFlow {
    query: QueryStep<RefundLookup, QueryRowsOperation>,
    complete: ReturnRefund,
}

impl LookupRefundFlow {
    fn new(operation: QueryRowsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRefund;
        let config = QueryStepConfig::new(
            "ReadRefund",
            StepAnnotations::new(
                "refund-ledger",
                "Refund ledger",
                "Look up the order's refund in the PostgreSQL ledger.",
            ),
            operation,
            ConnectionRef::new("postgresql", CONNECTION_NAME),
            |input: &RefundLookup| QueryRowsInput {
                statement: "select refund_id, amount_usd from refund_ledger where order_id = $1"
                    .into(),
                parameters: vec![input.order_id.clone().into()],
            },
            BTreeMap::from([("completed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_query_rows_step(config)?,
            complete,
        })
    }
}

impl Flow for LookupRefundFlow {
    type StartInput = RefundLookup;

    fn flow_type(&self) -> &'static str {
        "RustPostgresqlLookupRefund"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(LookupRefundFlow::new(client.query_rows())?)
}

#[test]
#[ignore = "requires Dex and a PostgreSQL fixture with the refund ledger schema and order dex-rust-fixture"]
fn looks_up_a_refund_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_postgresql::{Config, Credentials, SslMode};
    use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
    use std::collections::HashMap;

    let setting = |name: &str| std::env::var(format!("POSTGRESQL_CONNECTOR_TEST_{name}"));
    let credentials = StaticCredentialProvider::new(HashMap::from([(
        ConnectionRef::new("postgresql", CONNECTION_NAME),
        Credentials {
            password: SecretString::new(setting("PASSWORD")?),
        },
    )]));
    let client = Arc::new(Client::new(
        Config {
            host: setting("HOST")?,
            port: setting("PORT")?.parse()?,
            database: setting("DATABASE")?,
            user: setting("USER")?,
            ssl_mode: match setting("SSL_MODE")?.as_str() {
                "disable" => SslMode::Disable,
                "require" => SslMode::Require,
                "verify-ca" => SslMode::VerifyCa,
                "verify-full" => SslMode::VerifyFull,
                _ => return Err("Invalid example TLS mode".into()),
            },
            ..Config::default()
        },
        Arc::new(credentials),
    )?);
    let result: RowSet = support::read_once(
        || LookupRefundFlow::new(client.query_rows()),
        RefundLookup {
            order_id: "dex-rust-fixture".into(),
        },
    )?;
    assert_eq!(
        result
            .columns
            .iter()
            .map(|column| column.type_oid)
            .collect::<Vec<_>>(),
        [20, 1700]
    );
    assert_eq!(result.rows.len(), 1);
    assert_eq!(result.rows[0]["amount_usd"], "17.30");
    assert!(result.rows[0]["refund_id"].as_str().is_some());
    assert!(!result.truncated);
    Ok(())
}

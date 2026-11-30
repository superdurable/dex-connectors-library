// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::models::*;
use serde::{
    Deserialize, Deserializer,
    de::{MapAccess, Visitor},
};
use serde_json::value::RawValue;
use std::{collections::BTreeMap, fmt};

pub(crate) enum MarketDataError {
    NoData,
    Invalid,
}
type Result<T> = std::result::Result<T, MarketDataError>;

// Repeated JSON members overlay Go structs and slices in provider order.
#[derive(Default)]
pub(crate) struct Members(Vec<(String, Box<RawValue>)>);

impl<'de> Deserialize<'de> for Members {
    fn deserialize<D: Deserializer<'de>>(deserializer: D) -> std::result::Result<Self, D::Error> {
        struct ObjectVisitor;
        impl<'de> Visitor<'de> for ObjectVisitor {
            type Value = Members;
            fn expecting(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
                f.write_str("an object")
            }
            fn visit_map<M: MapAccess<'de>>(
                self,
                mut map: M,
            ) -> std::result::Result<Members, M::Error> {
                let mut members = Vec::new();
                while let Some(member) = map.next_entry()? {
                    members.push(member);
                }
                Ok(Members(members))
            }
        }
        deserializer.deserialize_map(ObjectVisitor)
    }
}

impl Members {
    pub(crate) fn parse(text: &str) -> Result<Self> {
        serde_json::from_str::<Option<Self>>(text)
            .map(Option::unwrap_or_default)
            .map_err(|_| MarketDataError::Invalid)
    }
    pub(crate) fn exact(&self, name: &str) -> Option<&RawValue> {
        self.0
            .iter()
            .rev()
            .find(|(key, _)| key == name)
            .map(|(_, v)| v.as_ref())
    }
    fn matching<'a>(&'a self, name: &'a str) -> impl Iterator<Item = &'a RawValue> {
        self.0
            .iter()
            .filter(move |(key, _)| {
                key.eq_ignore_ascii_case(name)
                    || (!key.is_ascii()
                        && key
                            .replace('ſ', "s")
                            .replace('K', "K")
                            .eq_ignore_ascii_case(name))
            })
            .map(|(_, v)| v.as_ref())
    }
    fn strings<const N: usize>(&self, names: [&str; N], fields: &mut [String; N]) -> Result<()> {
        for (index, key) in names.iter().enumerate() {
            for value in self.matching(key) {
                if let Some(text) = serde_json::from_str::<Option<String>>(value.get())
                    .map_err(|_| MarketDataError::Invalid)?
                {
                    fields[index] = text;
                }
            }
        }
        Ok(())
    }
    fn nested<const N: usize>(&self, name: &str, names: [&str; N]) -> Result<[String; N]> {
        let mut fields = std::array::from_fn(|_| String::new());
        for value in self.matching(name) {
            Self::parse(value.get())?.strings(names, &mut fields)?;
        }
        Ok(fields)
    }
    fn rows<const N: usize>(&self, key: &str, names: [&str; N]) -> Result<Vec<[String; N]>> {
        let mut backing = Vec::new();
        let mut length = None;
        for value in self.matching(key) {
            let rows = serde_json::from_str::<Option<Vec<Box<RawValue>>>>(value.get())
                .map_err(|_| MarketDataError::Invalid)?;
            length = rows.as_ref().map(Vec::len);
            let rows = rows.unwrap_or_default();
            if rows.is_empty() {
                backing.clear();
            }
            for (index, row) in rows.iter().enumerate() {
                if index == backing.len() {
                    backing.push(std::array::from_fn(|_| String::new()));
                }
                Self::parse(row.get())?.strings(names, &mut backing[index])?;
            }
        }
        backing.truncate(length.ok_or(MarketDataError::Invalid)?);
        for row in &backing {
            complete(row)?;
        }
        Ok(backing)
    }
}
fn complete<const N: usize>(fields: &[String; N]) -> Result<()> {
    if fields.iter().any(String::is_empty) {
        Err(MarketDataError::Invalid)
    } else {
        Ok(())
    }
}
pub(crate) fn quote(document: &Members) -> Result<GlobalQuoteOutput> {
    let fields = document.nested(
        "Global Quote",
        ["01. symbol", "05. price", "07. latest trading day"],
    )?;
    if fields.iter().all(String::is_empty) {
        return Err(MarketDataError::NoData);
    }
    complete(&fields)?;
    let [symbol, price, latest_trading_day] = fields;
    Ok(GlobalQuoteOutput {
        symbol,
        price,
        latest_trading_day,
    })
}
pub(crate) fn daily(document: &Members, symbol: &str) -> Result<DailySeriesOutput> {
    let mut series = BTreeMap::new();
    for value in document.matching("Time Series (Daily)") {
        if value.get() == "null" {
            series.clear();
            continue;
        }
        for (date, day) in Members::parse(value.get())?.0 {
            let mut fields = Default::default();
            Members::parse(day.get())?.strings(
                ["1. open", "2. high", "3. low", "4. close", "5. volume"],
                &mut fields,
            )?;
            series.insert(date, fields);
        }
    }
    if series.is_empty() {
        return Err(MarketDataError::NoData);
    }
    let mut days = Vec::with_capacity(series.len());
    for (date, fields) in series.into_iter().rev() {
        complete(&fields)?;
        let [open, high, low, close, volume] = fields;
        days.push(DailyPrice {
            date,
            open,
            high,
            low,
            close,
            volume,
        });
    }
    Ok(DailySeriesOutput {
        symbol: symbol.to_owned(),
        days,
    })
}
pub(crate) fn search(document: &Members) -> Result<SymbolSearchOutput> {
    let rows = document.rows("bestMatches", ["1. symbol", "2. name", "4. region"])?;
    Ok(SymbolSearchOutput {
        matches: rows
            .into_iter()
            .map(|[symbol, name, region]| SymbolMatch {
                symbol,
                name,
                region,
            })
            .collect(),
    })
}
pub(crate) fn currency(document: &Members) -> Result<CurrencyExchangeRateOutput> {
    let fields = document.nested(
        "Realtime Currency Exchange Rate",
        [
            "1. From_Currency Code",
            "3. To_Currency Code",
            "5. Exchange Rate",
            "6. Last Refreshed",
        ],
    )?;
    if fields[..3].iter().all(String::is_empty) {
        return Err(MarketDataError::NoData);
    }
    complete(&fields)?;
    let [from_currency, to_currency, rate, last_refreshed] = fields;
    Ok(CurrencyExchangeRateOutput {
        from_currency,
        to_currency,
        rate,
        last_refreshed,
    })
}
pub(crate) fn status(document: &Members, region_filter: &str) -> Result<MarketStatusOutput> {
    let rows = document.rows(
        "markets",
        [
            "market_type",
            "region",
            "primary_exchanges",
            "current_status",
        ],
    )?;
    Ok(MarketStatusOutput {
        markets: rows
            .into_iter()
            .filter(|row| region_filter.is_empty() || row[1] == region_filter)
            .map(
                |[market_type, region, primary_exchanges, current_status]| TradingMarket {
                    market_type,
                    region,
                    primary_exchanges,
                    current_status,
                },
            )
            .collect(),
    })
}
pub(crate) fn movers(document: &Members, limit: i64) -> Result<MarketMoversOutput> {
    let mut updated = Default::default();
    document.strings(["last_updated"], &mut updated)?;
    complete(&updated)?;
    let [last_updated] = updated;
    let rankings = |key: &str| -> Result<Vec<MarketMover>> {
        let mut rows = document.rows(key, ["ticker", "price"])?;
        if limit > 0 {
            rows.truncate(limit as usize);
        }
        Ok(rows
            .into_iter()
            .map(|[ticker, price]| MarketMover { ticker, price })
            .collect())
    };
    Ok(MarketMoversOutput {
        last_updated,
        top_gainers: rankings("top_gainers")?,
        top_losers: rankings("top_losers")?,
        most_actively_traded: rankings("most_actively_traded")?,
    })
}

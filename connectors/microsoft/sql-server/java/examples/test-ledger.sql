-- Copyright (c) 2026 Super Durable
-- SPDX-License-Identifier: MIT

CREATE TABLE dbo.refund_ledger (
    refund_id BIGINT IDENTITY(9007199254740993, 1) PRIMARY KEY,
    order_id NVARCHAR(64) NOT NULL UNIQUE,
    amount_usd DECIMAL(12, 2) NOT NULL,
    idempotency_key UNIQUEIDENTIFIER NULL
);

INSERT INTO dbo.refund_ledger (order_id, amount_usd)
VALUES (N'sql-server-java-fixture', 17.30);

CREATE TABLE dbo.refund_daily_totals (
    refund_date DATE PRIMARY KEY,
    total_usd DECIMAL(12, 2) NOT NULL
);

INSERT INTO dbo.refund_daily_totals (refund_date, total_usd)
VALUES ('2026-12-01', 0);

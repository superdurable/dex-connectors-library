// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

// The javaconnectorfixture command serves deterministic TDS responses for Java connector tests.
package main

import (
	"context"
	"flag"
	"fmt"
	"net"
	"os"
	"os/signal"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"
	"sync"
	"time"

	"github.com/superdurable/dex-connectors-library/connectors/microsoft/sql-server/go/internal/scriptedtds"
	"github.com/superdurable/dex-connectors-library/connectors/microsoft/sql-server/go/internal/testcertificates"
)

func main() {
	directory := flag.String("directory", "", "existing directory for the port and public certificate")
	flag.Parse()
	if err := serve(*directory); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

func serve(directory string) error {
	if directory == "" {
		return fmt.Errorf("fixture directory is required")
	}
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt)
	defer stop()
	authority, err := testcertificates.Issue([]string{"localhost"}, []net.IP{net.ParseIP("127.0.0.1")})
	if err != nil {
		return err
	}
	ledger := fixtureLedger{refunds: make(map[string]refund), totals: make(map[string]int64), deadlockedDates: make(map[string]bool)}
	server, err := scriptedtds.Start(scriptedtds.Options{
		Password: "fixture-password", Encryption: scriptedtds.EncryptionOn, TLS: authority.ServerTLS,
	}, scriptedtds.Script{Execute: ledger.execute})
	if err != nil {
		return err
	}
	if err := os.WriteFile(filepath.Join(directory, "ca.pem"), authority.CertificatePEM, 0o600); err != nil {
		return fmt.Errorf("write CA: %w; close fixture: %v", err, server.Close())
	}
	if err := os.WriteFile(filepath.Join(directory, "port"), fmt.Appendf(nil, "%d\n", server.Port()), 0o600); err != nil {
		return fmt.Errorf("write port: %w; close fixture: %v", err, server.Close())
	}
	<-ctx.Done()
	return server.Close()
}

var jdbcExecute = regexp.MustCompile(`^EXEC sp_executesql @P0,@P1(?:,@P[0-9]+)*$`)

type refund struct {
	amount         string
	idempotencyKey string
}

type fixtureLedger struct {
	mu              sync.Mutex
	refunds         map[string]refund
	totals          map[string]int64
	deadlockedDates map[string]bool
}

var refundColumns = []scriptedtds.Column{
	{Name: "refund_id", Type: scriptedtds.TypeBigInt},
	{Name: "amount_usd", Type: scriptedtds.TypeDecimal, Precision: 12, Scale: 2},
}

var uuid = regexp.MustCompile(`^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$`)

func (ledger *fixtureLedger) execute(statement scriptedtds.Statement) scriptedtds.Execution {
	if statement.IsBatch {
		return scriptedtds.Execution{}
	}
	if statement.TransactionDescriptor == 0 {
		return rejected(102, "missing transaction")
	}
	// JDBC binds the inner SQL, declarations, and values in an outer sp_executesql RPC.
	sql, parameters := statement.SQL, statement.Parameters
	if jdbcExecute.MatchString(sql) {
		if len(parameters) < 2 {
			return rejected(102, "expected JDBC sp_executesql wrapper")
		}
		sql, parameters = parameters[0].Text, parameters[2:]
	}
	sql = strings.ToUpper(strings.TrimSpace(sql))
	switch {
	case strings.Contains(sql, "FIXTURE_MISSING"):
		return rejected(208, "synthetic provider diagnostic")
	case strings.Contains(sql, "FIXTURE_DEADLOCK"):
		return rejected(1205, "synthetic provider diagnostic")
	case strings.Contains(sql, "FIXTURE_DELAY"):
		return scriptedtds.Execution{Delay: 4 * time.Second}
	case strings.Contains(sql, "FIXTURE_EXTRA"):
		return scriptedtds.Execution{Columns: []scriptedtds.Column{{Name: "n", Type: scriptedtds.TypeInt}},
			Rows: [][]any{{int64(1)}}, ExtraResultSet: true}
	case strings.Contains(sql, "FIXTURE_EXACT_TYPES"):
		return scriptedtds.Execution{
			Columns: []scriptedtds.Column{
				{Name: "amount", Type: scriptedtds.TypeMoney},
				{Name: "moment", Type: scriptedtds.TypeDateTimeOffset},
			},
			Rows: [][]any{{"922337203685477.5807", "2026-12-01T12:01:02.1200001+05:30"}},
		}
	case strings.Contains(sql, "FIXTURE_PLP"):
		return scriptedtds.Execution{
			Columns: []scriptedtds.Column{{Name: "payload", Type: scriptedtds.TypeNVarCharMax}},
			Rows:    [][]any{{"cash 💵"}, {strings.Repeat("x", 65536)}},
		}
	case strings.Contains(sql, "FIXTURE_LARGE") && strings.HasPrefix(sql, "UPDATE"):
		return scriptedtds.Execution{Columns: []scriptedtds.Column{{Name: "payload", Type: scriptedtds.TypeNVarChar}},
			Rows: [][]any{{"1"}, {"2"}, {"3"}}}
	case strings.Contains(sql, "FIXTURE_LARGE"):
		return scriptedtds.Execution{Columns: []scriptedtds.Column{{Name: "payload", Type: scriptedtds.TypeNVarChar, Length: 4000}},
			Rows: [][]any{{"fits"}, {strings.Repeat("x", 2000)}}}
	case strings.Contains(sql, "FIXTURE_ROWS"):
		return scriptedtds.Execution{Columns: []scriptedtds.Column{{Name: "n", Type: scriptedtds.TypeInt}},
			Rows: [][]any{{int64(1)}, {int64(2)}, {int64(3)}}}
	case strings.Contains(sql, "FIXTURE_TRIGGER_COUNTS"):
		return scriptedtds.Execution{RowsAffected: 1, TriggerRowsAffected: 2}
	case strings.Contains(sql, "FIXTURE_UNKNOWN_COMMIT"):
		return scriptedtds.Execution{RowsAffected: 1, CommitAction: scriptedtds.RejectCommitWithServerError}
	case strings.Contains(sql, "FIXTURE_REJECT_COMMIT"):
		return scriptedtds.Execution{RowsAffected: 1, CommitAction: scriptedtds.RejectCommitWithNoTransaction}
	case strings.HasPrefix(sql, "INSERT INTO DBO.REFUND_LEDGER"):
		return ledger.insertRefund(parameters)
	case strings.HasPrefix(sql, "UPDATE DBO.REFUND_DAILY_TOTALS"):
		return ledger.addToDailyTotal(parameters)
	case strings.Contains(sql, "DBO.REFUND_DAILY_TOTALS"):
		if len(parameters) != 1 {
			return rejected(102, "daily total query bindings do not match")
		}
		ledger.mu.Lock()
		defer ledger.mu.Unlock()
		return scriptedtds.Execution{
			Columns: []scriptedtds.Column{{Name: "total_usd", Type: scriptedtds.TypeDecimal, Precision: 12, Scale: 2}},
			Rows:    [][]any{{strconv.FormatInt(ledger.totals[parameters[0].Text], 10) + ".00"}},
		}
	case strings.Contains(sql, "DBO.REFUND_LEDGER"):
		if len(parameters) != 1 {
			return rejected(102, "refund query bindings do not match")
		}
		ledger.mu.Lock()
		defer ledger.mu.Unlock()
		order := parameters[0].Text
		if order == "sql-server-java-fixture" {
			return scriptedtds.Execution{Columns: refundColumns, Rows: [][]any{{int64(9007199254740993), "17.30"}}}
		}
		out := scriptedtds.Execution{Columns: refundColumns}
		if entry, ok := ledger.refunds[order]; ok {
			out.Rows = [][]any{{int64(9007199254740994), entry.amount}}
		}
		return out
	default:
		return rejected(102, "unexpected fixture statement")
	}
}

func (ledger *fixtureLedger) insertRefund(parameters []scriptedtds.Parameter) scriptedtds.Execution {
	if len(parameters) != 3 || !uuid.MatchString(parameters[2].Text) {
		return rejected(102, "refund insert bindings do not match")
	}
	order, amount, key := parameters[0].Text, parameters[1].Text, parameters[2].Text
	ledger.mu.Lock()
	defer ledger.mu.Unlock()
	out := scriptedtds.Execution{Columns: refundColumns}
	if existing, ok := ledger.refunds[order]; ok {
		if hasLostRefundCommit(order) && existing.idempotencyKey != key {
			return rejected(102, "idempotency key changed across retry")
		}
		return out
	}
	out.Rows = [][]any{{int64(9007199254740994), amount}}
	if hasLostRefundCommit(order) {
		out.CommitAction = scriptedtds.CommitThenDropConnection
	}
	out.OnCommit = func() {
		ledger.mu.Lock()
		defer ledger.mu.Unlock()
		ledger.refunds[order] = refund{amount: amount, idempotencyKey: key}
	}
	return out
}

func hasLostRefundCommit(order string) bool {
	return strings.HasPrefix(order, "sql-server-java-retry-") || strings.HasPrefix(order, "sql-server-rust-retry-")
}

func (ledger *fixtureLedger) addToDailyTotal(parameters []scriptedtds.Parameter) scriptedtds.Execution {
	if len(parameters) != 2 || parameters[1].Text != "17.00" {
		return rejected(102, "daily total bindings do not match")
	}
	date := parameters[0].Text
	out := scriptedtds.Execution{RowsAffected: 1}
	switch date {
	case "2026-12-02", "2026-12-04":
		out.CommitAction = scriptedtds.CommitThenDropConnection
	case "2026-12-03", "2026-12-05":
		ledger.mu.Lock()
		if !ledger.deadlockedDates[date] {
			ledger.deadlockedDates[date] = true
			out.CommitAction = scriptedtds.RejectCommitWithDeadlock
		}
		ledger.mu.Unlock()
	default:
		return rejected(102, "unexpected fixture date")
	}
	out.OnCommit = func() {
		ledger.mu.Lock()
		defer ledger.mu.Unlock()
		ledger.totals[date] += 17
	}
	return out
}

func rejected(number int32, message string) scriptedtds.Execution {
	return scriptedtds.Execution{Error: &scriptedtds.ServerError{Number: number, State: 1, Severity: 16, Message: message}}
}

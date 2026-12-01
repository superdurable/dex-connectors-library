// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

// The javaqueryfixture command serves deterministic TDS responses for Java connector tests.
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
	"strings"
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
	server, err := scriptedtds.Start(scriptedtds.Options{
		Password: "fixture-password", Encryption: scriptedtds.EncryptionOn, TLS: authority.ServerTLS,
	}, scriptedtds.Script{Execute: execute})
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

func execute(statement scriptedtds.Statement) scriptedtds.Execution {
	if statement.IsBatch {
		return scriptedtds.Execution{}
	}
	if statement.TransactionDescriptor == 0 {
		return rejected(102, "missing transaction")
	}
	// JDBC binds the inner SQL, declarations, and values in an outer sp_executesql RPC.
	if !jdbcExecute.MatchString(statement.SQL) || len(statement.Parameters) < 2 {
		return rejected(102, "expected JDBC sp_executesql wrapper")
	}
	sql := strings.ToUpper(strings.TrimSpace(statement.Parameters[0].Text))
	parameters := statement.Parameters[2:]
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
	case strings.Contains(sql, "FIXTURE_LARGE"):
		return scriptedtds.Execution{Columns: []scriptedtds.Column{{Name: "payload", Type: scriptedtds.TypeNVarChar, Length: 4000}},
			Rows: [][]any{{"fits"}, {strings.Repeat("x", 2000)}}}
	case strings.Contains(sql, "FIXTURE_ROWS"):
		return scriptedtds.Execution{Columns: []scriptedtds.Column{{Name: "n", Type: scriptedtds.TypeInt}},
			Rows: [][]any{{int64(1)}, {int64(2)}, {int64(3)}}}
	case strings.Contains(sql, "DBO.REFUND_LEDGER"):
		if len(parameters) != 1 || parameters[0].Text != "sql-server-java-fixture" {
			return rejected(102, "bound order does not match the fixture")
		}
		return scriptedtds.Execution{Columns: []scriptedtds.Column{
			{Name: "refund_id", Type: scriptedtds.TypeBigInt},
			{Name: "amount_usd", Type: scriptedtds.TypeDecimal, Precision: 12, Scale: 2},
		}, Rows: [][]any{{int64(9007199254740993), "17.30"}}}
	default:
		return rejected(102, "unexpected fixture statement")
	}
}

func rejected(number int32, message string) scriptedtds.Execution {
	return scriptedtds.Execution{Error: &scriptedtds.ServerError{Number: number, State: 1, Severity: 16, Message: message}}
}

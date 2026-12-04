// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mysql;

import java.io.DataInputStream;
import java.io.EOFException;
import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.net.SocketException;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;

final class CommitRelay implements AutoCloseable {
    enum Fault { DROP_COMMIT_REPLY, REJECT_AFTER_ROLLBACK }

    private final ExecutorService threads = Executors.newCachedThreadPool();
    private final ServerSocket listener;
    private final int targetPort;
    private final Fault fault;
    private final AtomicBoolean armed = new AtomicBoolean(true);
    private final AtomicInteger sessions = new AtomicInteger();
    private final AtomicInteger commits = new AtomicInteger();
    private final CompletableFuture<Void> faultObserved = new CompletableFuture<>();

    CommitRelay(int targetPort, Fault fault) throws IOException {
        this.targetPort = targetPort;
        this.fault = fault;
        listener = new ServerSocket();
        listener.bind(new InetSocketAddress("127.0.0.1", 0));
        threads.execute(this::accept);
    }

    int port() { return listener.getLocalPort(); }
    int sessions() { return sessions.get(); }
    int commits() { return commits.get(); }

    void verifyFault() throws InterruptedException, ExecutionException, TimeoutException {
        faultObserved.get(10, TimeUnit.SECONDS);
    }

    @Override public void close() throws Exception {
        listener.close();
        threads.shutdown();
        if (!threads.awaitTermination(10, TimeUnit.SECONDS)) {
            threads.shutdownNow();
            throw new IllegalStateException("MySQL test relay did not stop");
        }
    }

    private void accept() {
        while (!listener.isClosed()) {
            try {
                Socket client = listener.accept();
                sessions.incrementAndGet();
                threads.execute(() -> forward(client));
            } catch (IOException failure) {
                if (!listener.isClosed()) faultObserved.completeExceptionally(failure);
                return;
            }
        }
    }

    private void forward(Socket client) {
        try (Socket downstream = client; Socket upstream = new Socket("127.0.0.1", targetPort)) {
            upstream.setSoTimeout(8000);
            downstream.setSoTimeout(8000);
            AtomicReference<Fault> active = new AtomicReference<>();
            threads.execute(() -> forwardReplies(upstream, downstream, active));
            DataInputStream input = new DataInputStream(downstream.getInputStream());
            OutputStream output = upstream.getOutputStream();
            while (true) {
                Packet packet = Packet.read(input);
                if (packet.isCommit()) {
                    commits.incrementAndGet();
                    if (armed.compareAndSet(true, false)) {
                        active.set(fault);
                        if (fault == Fault.REJECT_AFTER_ROLLBACK) {
                            packet = Packet.query("ROLLBACK");
                        }
                    }
                }
                packet.send(output);
            }
        } catch (EOFException | SocketException closed) {
            // The injected disconnect and normal COM_QUIT both close the stream.
        } catch (IOException failure) {
            faultObserved.completeExceptionally(failure);
        }
    }

    private void forwardReplies(Socket upstream, Socket downstream, AtomicReference<Fault> active) {
        try {
            DataInputStream input = new DataInputStream(upstream.getInputStream());
            OutputStream output = downstream.getOutputStream();
            while (true) {
                Packet packet = Packet.read(input);
                Fault injected = active.getAndSet(null);
                if (injected == null) {
                    packet.send(output);
                    continue;
                }
                if (packet.payload.length == 0 || packet.payload[0] != 0) {
                    throw new IOException("MySQL did not acknowledge the relay transaction command");
                }
                if (injected == Fault.DROP_COMMIT_REPLY) {
                    faultObserved.complete(null);
                    downstream.close();
                    return;
                }
                Packet.deadlock(packet.sequence).send(output);
                faultObserved.complete(null);
            }
        } catch (EOFException | SocketException closed) {
            // A cleared fixture connection ends both forwarding directions.
        } catch (IOException failure) {
            faultObserved.completeExceptionally(failure);
        }
    }

    private static final class Packet {
        final int sequence;
        final byte[] payload;

        Packet(int sequence, byte[] payload) {
            this.sequence = sequence;
            this.payload = payload;
        }

        static Packet read(DataInputStream input) throws IOException {
            int size = input.readUnsignedByte() | input.readUnsignedByte() << 8 | input.readUnsignedByte() << 16;
            int sequence = input.readUnsignedByte();
            byte[] payload = new byte[size];
            input.readFully(payload);
            return new Packet(sequence, payload);
        }

        static Packet query(String sql) {
            byte[] payload = ("\u0003" + sql).getBytes(StandardCharsets.US_ASCII);
            return new Packet(0, payload);
        }

        static Packet deadlock(int sequence) {
            // ER_LOCK_DEADLOCK with SQLSTATE 40001 after the real server has acknowledged ROLLBACK.
            return new Packet(sequence, new byte[] {(byte) 0xff, (byte) 0xbd, 0x04, '#', '4', '0', '0', '0', '1'});
        }

        boolean isCommit() {
            return sequence == 0 && payload.length > 1 && payload[0] == 3
                    && new String(payload, 1, payload.length - 1, StandardCharsets.US_ASCII).trim().equalsIgnoreCase("COMMIT");
        }

        void send(OutputStream output) throws IOException {
            output.write(new byte[] {(byte) payload.length, (byte) (payload.length >> 8),
                (byte) (payload.length >> 16), (byte) sequence});
            output.write(payload);
            output.flush();
        }
    }
}

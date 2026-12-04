// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.EOFException;
import java.io.IOException;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.net.SocketException;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;

/** Loopback relay that drops the first server COMMIT acknowledgement. */
final class CommitRelay implements AutoCloseable {
    private static final int FRAME_LIMIT = 32 << 20;
    private final ServerSocket listener;
    private final ExecutorService threads = Executors.newCachedThreadPool();
    private final AtomicInteger sessions = new AtomicInteger();
    private final Future<Void> serving;
    private final int targetPort;

    CommitRelay(int targetPort) throws IOException {
        this.targetPort = targetPort;
        listener = new ServerSocket(0, 5, InetAddress.getByName("127.0.0.1"));
        serving = threads.submit(() -> {
            serve();
            return null;
        });
    }

    int port() { return listener.getLocalPort(); }

    int sessions() { return sessions.get(); }

    @Override public void close() throws Exception {
        listener.close();
        try {
            serving.get(12, TimeUnit.SECONDS);
        } finally {
            threads.shutdownNow();
        }
    }

    private void serve() throws Exception {
        while (!listener.isClosed()) {
            Socket frontend;
            try {
                frontend = listener.accept();
            } catch (SocketException closed) {
                if (listener.isClosed()) return;
                throw closed;
            }
            try (Socket client = frontend; Socket server = new Socket("127.0.0.1", targetPort)) {
                client.setSoTimeout(10000);
                server.setSoTimeout(10000);
                bridge(client, server, sessions.incrementAndGet() == 1);
            }
        }
    }

    private void bridge(Socket frontend, Socket backend, boolean dropAck) throws Exception {
        DataInputStream request = new DataInputStream(frontend.getInputStream());
        DataOutputStream toServer = new DataOutputStream(backend.getOutputStream());
        DataInputStream response = new DataInputStream(backend.getInputStream());
        DataOutputStream toClient = new DataOutputStream(frontend.getOutputStream());
        forward(toServer, -1, readFrame(request));

        AtomicBoolean dropping = new AtomicBoolean();
        Future<Boolean> receiving = threads.submit(() -> {
            try {
                while (true) {
                    int type = response.readUnsignedByte();
                    byte[] frame = readFrame(response);
                    if (!dropping.get()) {
                        forward(toClient, type, frame);
                    } else if (type == 'C' && isCommit(frame)) {
                        return true;
                    } else if (type == 'E' || type == 'C') {
                        throw new IOException("PostgreSQL did not acknowledge COMMIT (received " + (char) type + ")");
                    }
                }
            } catch (EOFException closed) {
                if (dropping.get()) throw closed;
                return false;
            }
        });
        try {
            while (true) {
                int type = request.readUnsignedByte();
                byte[] frame = readFrame(request);
                boolean commit = dropAck && type == 'Q' && isCommit(frame);
                if (commit) dropping.set(true);
                forward(toServer, type, frame);
                if (commit) {
                    if (!receiving.get(10, TimeUnit.SECONDS)) throw new IOException("COMMIT did not reach PostgreSQL");
                    return;
                }
                if (type == 'X') break;
            }
        } catch (EOFException closed) {
            if (dropAck) throw closed;
        } finally {
            if (!receiving.isDone()) backend.close();
            try {
                receiving.get(10, TimeUnit.SECONDS);
            } catch (java.util.concurrent.ExecutionException error) {
                if (dropping.get() || !(error.getCause() instanceof SocketException)) throw error;
            } catch (TimeoutException timeout) {
                receiving.cancel(true);
                throw timeout;
            }
        }
    }

    private static byte[] readFrame(DataInputStream input) throws IOException {
        int size = input.readInt();
        if (size < 4 || size > FRAME_LIMIT) throw new IOException("Invalid PostgreSQL fixture frame");
        byte[] payload = new byte[size - 4];
        input.readFully(payload);
        return payload;
    }

    private static void forward(DataOutputStream output, int type, byte[] payload) throws IOException {
        if (type >= 0) output.writeByte(type);
        output.writeInt(payload.length + 4);
        output.write(payload);
        output.flush();
    }

    private static boolean isCommit(byte[] payload) {
        return "COMMIT\0".equals(new String(payload, StandardCharsets.US_ASCII));
    }
}

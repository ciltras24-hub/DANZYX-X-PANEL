const ITERATIONS = 100000;

const cors = {
  "Content-Type": "application/json",
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Authorization"
};

function reply(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: cors
  });
}

function toBase64(bytes) {
  let binary = "";
  for (const byte of bytes) binary += String.fromCharCode(byte);
  return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

function fromBase64(value) {
  let base64 = value.replace(/-/g, "+").replace(/_/g, "/");
  base64 += "=".repeat((4 - base64.length % 4) % 4);
  const binary = atob(base64);
  return Uint8Array.from(binary, c => c.charCodeAt(0));
}
async function passwordHash(password, salt, iterations = ITERATIONS) {
  const key = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(password),
    "PBKDF2",
    false,
    ["deriveBits"]
  );

  const bits = await crypto.subtle.deriveBits({
    name: "PBKDF2",
    hash: "SHA-256",
    salt,
    iterations
  }, key, 256);

  return new Uint8Array(bits);
}

async function makePasswordHash(password) {
  const salt = crypto.getRandomValues(new Uint8Array(16));
  const hash = await passwordHash(password, salt);

  return `pbkdf2$${ITERATIONS}$${toBase64(salt)}$${toBase64(hash)}`;
}

async function verifyPassword(password, stored) {
  try {
    const [algorithm, iterations, saltText, hashText] = stored.split("$");
    if (algorithm !== "pbkdf2") return false;

    const salt = fromBase64(saltText);
    const expected = fromBase64(hashText);
    const actual = await passwordHash(password, salt, Number(iterations));

    if (actual.length !== expected.length) return false;

    let difference = 0;
    for (let i = 0; i < actual.length; i++) {
      difference |= actual[i] ^ expected[i];
    }
    return difference === 0;
  } catch {
    return false;
  }
}

async function sha256(value) {
  const digest = await crypto.subtle.digest(
    "SHA-256",
    new TextEncoder().encode(value)
  );
  return toBase64(new Uint8Array(digest));
}

async function authenticate(request, env) {
  const authorization = request.headers.get("Authorization") || "";
  if (!authorization.startsWith("Bearer ")) return null;

  const token = authorization.slice(7);
  if (!token) return null;

  const tokenHash = await sha256(token);

  return await env.DB.prepare(`
    SELECT users.id, users.username, users.role
    FROM sessions
    JOIN users ON users.id = sessions.user_id
    WHERE sessions.token_hash = ?
      AND datetime(sessions.expires_at) > datetime('now')
      AND users.is_active = 1
  `).bind(tokenHash).first();
}

export default {
  async fetch(request, env) {
    if (request.method === "OPTIONS") {
      return new Response(null, { headers: cors });
    }

    try {
      const url = new URL(request.url);

      if (url.pathname === "/health" && request.method === "GET") {
        return reply({
          ok: true,
          service: "DANZYX X PANEL API",
          status: "online"
        });
      }

      if (!env.DB) {
        return reply({ ok: false, message: "Database belum terhubung." }, 500);
      }

      if (url.pathname === "/api/login" && request.method === "POST") {
        const body = await request.json();
        const username = String(body.username || "").trim();
        const password = String(body.password || "");

        if (!username || !password) {
          return reply({ ok: false, message: "Username dan password wajib diisi." }, 400);
        }

        const user = await env.DB.prepare(`
          SELECT id, username, password_hash, role
          FROM users
          WHERE username = ? AND is_active = 1
        `).bind(username).first();

        if (!user) {
          return reply({ ok: false, code: "ADMIN_NOT_FOUND" }, 401);
        }
        if (!(await verifyPassword(password, user.password_hash))) {
          const parts = user.password_hash.split("$");
          const salt = fromBase64(parts[2]);
          const expected = fromBase64(parts[3]);
          const actual = await passwordHash(password, salt, Number(parts[1]));

          return reply({
            ok: false,
            code: "PASSWORD_DIAGNOSTIC",
            actualLength: actual.length,
            expectedLength: expected.length,
            actualTag: await sha256(toBase64(actual)),
            expectedTag: await sha256(toBase64(expected))
          }, 401);
        }

        const tokenBytes = crypto.getRandomValues(new Uint8Array(32));
        const token = toBase64(tokenBytes);
        const tokenHash = await sha256(token);
        const expires = new Date(Date.now() + 7 * 86400000).toISOString();

        await env.DB.prepare(`
          INSERT INTO sessions (user_id, token_hash, expires_at)
          VALUES (?, ?, ?)
        `).bind(user.id, tokenHash, expires).run();

        return reply({
          ok: true,
          token,
          role: user.role,
          username: user.username
        });
      }

      if (url.pathname === "/api/me" && request.method === "GET") {
        const user = await authenticate(request, env);
        if (!user) return reply({ ok: false, message: "Sesi tidak valid." }, 401);

        return reply({ ok: true, user });
      }

      if (url.pathname === "/api/admin/users" && request.method === "POST") {
        const admin = await authenticate(request, env);

        if (!admin || admin.role !== "admin") {
          return reply({ ok: false, message: "Akses khusus admin." }, 403);
        }

        const body = await request.json();
        const username = String(body.username || "").trim();
        const password = String(body.password || "");

        if (!/^[a-zA-Z0-9_]{3,24}$/.test(username)) {
          return reply({
            ok: false,
            message: "Username harus 3-24 karakter: huruf, angka, atau garis bawah."
          }, 400);
        }

        if (password.length < 10 || password.length > 128) {
          return reply({
            ok: false,
            message: "Password harus 10-128 karakter."
          }, 400);
        }

        const hash = await makePasswordHash(password);

        try {
          await env.DB.prepare(`
            INSERT INTO users (username, password_hash, role)
            VALUES (?, ?, 'member')
          `).bind(username, hash).run();
        } catch {
          return reply({ ok: false, message: "Username sudah digunakan." }, 409);
        }

        return reply({
          ok: true,
          message: "Akun member berhasil dibuat.",
          username,
          role: "member"
        }, 201);
      }


      // Proxy daftar nomor dan pesan OTP
      if (
        (url.pathname === "/api/numbers" ||
         url.pathname === "/api/messages") &&
        request.method === "GET"
      ) {
        const user = await authenticate(request, env);

        if (!user) {
          return reply({
            ok: false,
            message: "Sesi tidak valid. Silakan login kembali."
          }, 401);
        }

        if (!env.IVASMS_API_KEY) {
          return reply({
            ok: false,
            message: "Konfigurasi layanan nomor belum tersedia."
          }, 503);
        }

        const isNumbers = url.pathname === "/api/numbers";
        const upstream = new URL(
          isNumbers
            ? "https://www.ivasms.com/api/v1/numbers"
            : "https://www.ivasms.com/api/v1/messages"
        );

        const page = Number(url.searchParams.get("page") || 1);
        const perPage = Number(url.searchParams.get("per_page") || 50);

        if (
          !Number.isInteger(page) || page < 1 ||
          !Number.isInteger(perPage) || perPage < 1
        ) {
          return reply({
            ok: false,
            message: "Parameter halaman tidak valid."
          }, 400);
        }

        upstream.searchParams.set("page", String(page));
        upstream.searchParams.set(
          "per_page",
          String(Math.min(perPage, 100))
        );

        if (isNumbers) {
          const range = url.searchParams.get("range_name");

          if (range) {
            upstream.searchParams.set("range_name", range);
          }
        } else {
          const number = url.searchParams.get("number") || "";

          if (!/^\+?[0-9]{5,20}$/.test(number)) {
            return reply({
              ok: false,
              message: "Nomor telepon tidak valid."
            }, 400);
          }

          upstream.searchParams.set("number", number);

          const startDate = url.searchParams.get("start_date");
          const endDate = url.searchParams.get("end_date");
          const datePattern = /^\d{4}-\d{2}-\d{2}$/;

          if (
            (startDate && !datePattern.test(startDate)) ||
            (endDate && !datePattern.test(endDate))
          ) {
            return reply({
              ok: false,
              message: "Format tanggal harus YYYY-MM-DD."
            }, 400);
          }

          if (startDate) {
            upstream.searchParams.set("start_date", startDate);
          }

          if (endDate) {
            upstream.searchParams.set("end_date", endDate);
          }
        }

        let response;

        try {
          response = await fetch(upstream.toString(), {
            method: "GET",
            headers: {
              "Authorization": `Bearer ${env.IVASMS_API_KEY}`,
              "Accept": "application/json"
            }
          });
        } catch {
          return reply({
            ok: false,
            message: "Tidak dapat menghubungi layanan nomor."
          }, 502);
        }

        let data;

        try {
          data = await response.json();
        } catch {
          return reply({
            ok: false,
            message: "Respons layanan tidak valid."
          }, 502);
        }

        if (!response.ok) {
          return reply({
            ok: false,
            message: "Layanan menolak permintaan.",
            upstream_status: response.status
          }, 502);
        }

        if (data.success !== true || !Array.isArray(data.data)) {
          return reply({
            ok: false,
            message: "Format data layanan tidak sesuai."
          }, 502);
        }

        return reply(data);
      }

      return reply({ ok: false, message: "Endpoint tidak ditemukan." }, 404);

      } catch (error) {
  return reply({
    ok: false,
    message: String(error?.message || error)
  }, 500);
}

  }
};

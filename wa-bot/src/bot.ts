import makeWASocket, {
  DisconnectReason,
  useMultiFileAuthState,
  downloadMediaMessage,
  fetchLatestBaileysVersion,
  proto,
  WASocket,
} from "@whiskeysockets/baileys";
import { Boom } from "@hapi/boom";
import * as fs from "fs";
import * as path from "path";
import * as os from "os";
import { spawn } from "child_process";
import pino from "pino";
import qrcode from "qrcode-terminal";

// ─── Constants ───────────────────────────────────────────────────────────────

const CATEGORIES = [
  "Women's Apparel",
  "Kids Wear",
  "Jewellery",
  "Footwear",
  "Bags",
];

const VIDEO_STYLES = [
  "UGC Style",
  "Ad Style",
  "Lifestyle Reel",
  "Trending Reel",
];

// Path to the project root (one level up from wa-bot/)
const PROJECT_ROOT = path.resolve(__dirname, "../../");
const PIPELINE_RUNNER = path.join(PROJECT_ROOT, "pipeline_runner.py");

// ─── Session types ────────────────────────────────────────────────────────────

type Step =
  | "awaiting_image"
  | "awaiting_product_name"
  | "awaiting_category"
  | "awaiting_style"
  | "processing";

interface UserSession {
  step: Step;
  imagePath?: string;
  productName?: string;
  category?: string;
  style?: string;
}

const sessions: Record<string, UserSession> = {};

// ─── Pipeline runner ──────────────────────────────────────────────────────────

function runPipeline(
  imagePath: string,
  category: string,
  style: string,
  productName: string
): Promise<string> {
  return new Promise((resolve, reject) => {
    const child = spawn("python3", [
      PIPELINE_RUNNER,
      imagePath,
      category,
      style,
      productName,
    ]);

    let stdout = "";
    let stderr = "";

    child.stdout.on("data", (d) => (stdout += d.toString()));
    child.stderr.on("data", (d) => {
      stderr += d.toString();
      process.stderr.write(d); // mirror pipeline logs to console
    });

    child.on("close", (code) => {
      if (code !== 0) {
        reject(new Error(`Pipeline exited with code ${code}\n${stderr}`));
      } else {
        const outputPath = stdout.trim();
        if (!outputPath) {
          reject(new Error("Pipeline returned no output path"));
        } else {
          resolve(outputPath);
        }
      }
    });
  });
}

// ─── Message helpers ──────────────────────────────────────────────────────────

async function sendText(sock: WASocket, jid: string, text: string) {
  await sock.sendMessage(jid, { text });
}

function menuText(prompt: string, options: string[]): string {
  const lines = options.map((o, i) => `  ${i + 1}. ${o}`);
  return `${prompt}\n\n${lines.join("\n")}\n\nReply with the number.`;
}

// ─── Message handler ──────────────────────────────────────────────────────────

async function handleMessage(
  sock: WASocket,
  msg: proto.IWebMessageInfo
) {
  const jid = msg.key.remoteJid;
  if (!jid) return;

  // Ignore messages sent by the bot itself
  if (msg.key.fromMe) return;

  const content = msg.message;
  if (!content) return;

  const session: UserSession = sessions[jid] ?? { step: "awaiting_image" };
  sessions[jid] = session;

  // ── Image received ──────────────────────────────────────────────────────────
  if (
    content.imageMessage &&
    (session.step === "awaiting_image" || session.step === "awaiting_product_name")
  ) {
    console.log(`[${jid}] Image received`);

    // Download image to a temp file
    const buffer = await downloadMediaMessage(msg, "buffer", {});
    const tmpPath = path.join(os.tmpdir(), `zoop_${jid.replace(/[^a-z0-9]/gi, "_")}_${Date.now()}.jpg`);
    fs.writeFileSync(tmpPath, buffer as Buffer);

    session.imagePath = tmpPath;
    session.step = "awaiting_product_name";

    await sendText(
      sock,
      jid,
      "Got your product image! 📸\nWhat is the name of this product?\n(e.g. Floral Kurti, Gold Necklace, Kids Frock)"
    );
    return;
  }

  // ── Text messages ───────────────────────────────────────────────────────────
  const text = (
    content.conversation ??
    content.extendedTextMessage?.text ??
    ""
  ).trim();

  if (!text) return;

  // Start / help
  if (text.toLowerCase() === "/start" || text.toLowerCase() === "hi" || text.toLowerCase() === "hello") {
    session.step = "awaiting_image";
    await sendText(sock, jid, "Welcome to ZOOP Reel Generator! 🎬\nSend me a product image to get started.");
    return;
  }

  switch (session.step) {
    case "awaiting_image": {
      await sendText(sock, jid, "Please send a product image first to get started.");
      break;
    }

    case "awaiting_product_name": {
      session.productName = text;
      session.step = "awaiting_category";
      console.log(`[${jid}] Product name: ${text}`);

      await sendText(
        sock,
        jid,
        menuText(`Got it — *${text}*! 👌\nNow select the category:`, CATEGORIES)
      );
      break;
    }

    case "awaiting_category": {
      const choice = parseInt(text, 10);
      if (isNaN(choice) || choice < 1 || choice > CATEGORIES.length) {
        await sendText(sock, jid, `Please reply with a number between 1 and ${CATEGORIES.length}.`);
        break;
      }
      session.category = CATEGORIES[choice - 1];
      session.step = "awaiting_style";
      console.log(`[${jid}] Category: ${session.category}`);

      await sendText(
        sock,
        jid,
        menuText("Now choose your video style:", VIDEO_STYLES)
      );
      break;
    }

    case "awaiting_style": {
      const choice = parseInt(text, 10);
      if (isNaN(choice) || choice < 1 || choice > VIDEO_STYLES.length) {
        await sendText(sock, jid, `Please reply with a number between 1 and ${VIDEO_STYLES.length}.`);
        break;
      }
      session.style = VIDEO_STYLES[choice - 1];
      session.step = "processing";
      console.log(`[${jid}] Style: ${session.style}`);

      await sendText(
        sock,
        jid,
        "Got it! Generating your reel now... this takes 3–5 minutes ⏳"
      );

      // Run pipeline in background
      runPipeline(
        session.imagePath!,
        session.category!,
        session.style!,
        session.productName ?? ""
      )
        .then(async (outputPath) => {
          console.log(`[${jid}] Video ready at ${outputPath}`);
          await sock.sendMessage(jid, {
            video: fs.readFileSync(outputPath),
            caption: `Your ${session.style} reel is ready! 🎬`,
            mimetype: "video/mp4",
          });
          // Reset session
          sessions[jid] = { step: "awaiting_image" };
          // Clean up temp image
          if (session.imagePath) fs.unlink(session.imagePath, () => {});
        })
        .catch(async (err) => {
          console.error(`[${jid}] Pipeline error:`, err);
          await sendText(sock, jid, `Something went wrong: ${err.message}`);
          sessions[jid] = { step: "awaiting_image" };
        });

      break;
    }

    case "processing": {
      await sendText(sock, jid, "Your reel is still being generated, please wait... ⏳");
      break;
    }
  }
}

// ─── Bot bootstrap ────────────────────────────────────────────────────────────

async function startBot() {
  const { state, saveCreds } = await useMultiFileAuthState("auth_info");
  const { version } = await fetchLatestBaileysVersion();
  console.log(`Using WA version: ${version.join(".")}`);

  const sock = makeWASocket({
    version,
    auth: state,
    printQRInTerminal: false,
    logger: pino({ level: "warn" }) as any,
    browser: ["ZOOP Bot", "Chrome", "120.0.0"],
  });

  sock.ev.on("connection.update", ({ connection, lastDisconnect, qr }) => {
    if (qr) {
      console.log("\nScan this QR code with WhatsApp:\n");
      qrcode.generate(qr, { small: true });
    }

    if (connection === "close") {
      const code = (lastDisconnect?.error as Boom)?.output?.statusCode;
      const shouldReconnect = code !== DisconnectReason.loggedOut;
      console.log(`Connection closed (code ${code}). Reconnecting: ${shouldReconnect}`);
      if (shouldReconnect) startBot();
    } else if (connection === "open") {
      console.log("WhatsApp bot connected! Ready to receive messages.");
    }
  });

  sock.ev.on("creds.update", saveCreds);

  sock.ev.on("messages.upsert", async ({ messages, type }) => {
    if (type !== "notify") return;
    for (const msg of messages) {
      try {
        await handleMessage(sock, msg);
      } catch (err) {
        console.error("Unhandled error in handleMessage:", err);
      }
    }
  });
}

startBot().catch(console.error);

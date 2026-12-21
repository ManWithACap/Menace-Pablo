import { fileURLToPath } from "node:url";
import dotenv from "dotenv";
import {
  Client,
  Events,
  GatewayIntentBits,
  REST,
  Routes,
  SlashCommandBuilder,
} from "discord.js";

dotenv.config({ path: fileURLToPath(new URL("../.env", import.meta.url)) });

function requiredEnv(name: string): string {
  const value = process.env[name];
  if (!value) {
    throw new Error(`Missing ${name}. Set it in menace/.env.`);
  }
  return value;
}

const token = requiredEnv("DISCORD_TOKEN");
const applicationId = requiredEnv("DISCORD_APPLICATION_ID");
const commands = [
  new SlashCommandBuilder()
    .setName("ping-m")
    .setDescription("Check whether Menace is responsive."),
];

const client = new Client({ intents: [GatewayIntentBits.Guilds] });

client.on(Events.InteractionCreate, async (interaction) => {
  if (!interaction.isChatInputCommand()) return;
  if (interaction.commandName === "ping-m") {
    await interaction.reply("Pong!");
  }
});

async function start(): Promise<void> {
  const rest = new REST({ version: "10" }).setToken(token);
  await rest.put(Routes.applicationCommands(applicationId), {
    body: commands.map((command) => command.toJSON()),
  });

  client.once(Events.ClientReady, (readyClient) => {
    console.log(`Menace is online as ${readyClient.user.tag}.`);
  });

  await client.login(token);
}

start().catch((error: unknown) => {
  console.error("Failed to start Menace:", error);
  process.exitCode = 1;
});

import { fileURLToPath } from "node:url";
import dotenv from "dotenv";
import type { APIApplicationCommand } from "discord.js";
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
const guildId = requiredEnv("DISCORD_GUILD_ID");
if (!/^[1-9]\d*$/.test(guildId)) {
  throw new Error("DISCORD_GUILD_ID must be a positive numeric server ID.");
}

const commands = [
  new SlashCommandBuilder()
    .setName("ping-m")
    .setDescription("Check whether Menace is responsive."),
];
const commandNames = new Set(commands.map((command) => command.name));

const client = new Client({ intents: [GatewayIntentBits.Guilds] });

client.on(Events.InteractionCreate, async (interaction) => {
  if (!interaction.isChatInputCommand()) return;
  if (interaction.commandName === "ping-m") {
    await interaction.reply("Pong!");
  }
});

async function start(): Promise<void> {
  const rest = new REST({ version: "10" }).setToken(token);
  const existingGlobalCommands = (await rest.get(
    Routes.applicationCommands(applicationId),
  )) as APIApplicationCommand[];
  let removedGlobalCommandCount = 0;
  for (const command of existingGlobalCommands) {
    if (commandNames.has(command.name)) {
      await rest.delete(
        Routes.applicationCommand(applicationId, command.id),
      );
      removedGlobalCommandCount += 1;
    }
  }
  if (removedGlobalCommandCount > 0) {
    console.log(
      `Removed ${removedGlobalCommandCount} matching global command(s).`,
    );
  }

  await rest.put(Routes.applicationGuildCommands(applicationId, guildId), {
    body: commands.map((command) => command.toJSON()),
  });
  console.log(`Synced ${commands.length} commands to guild ${guildId}.`);

  client.once(Events.ClientReady, (readyClient) => {
    console.log(`Menace is online as ${readyClient.user.tag}.`);
  });

  await client.login(token);
}

start().catch((error: unknown) => {
  console.error("Failed to start Menace:", error);
  process.exitCode = 1;
});

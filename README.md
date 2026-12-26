# Cheburek

Discord bot that generates text messages using the Markov chain.

[Add Cheburek to your server!](https://discord.com/oauth2/authorize?client_id=1203243071936929833&permissions=34816&integration_type=0&scope=bot)

## Features

- Per-server data storage (words & images)
- Text generation based on messages sent by users using Markov chains
- Show learned words & images statistics
- Generate funny pictures (memes, demotivators, Fresco)

## How to start

**Run Cheburek using Docker Compose:**

1. Create a file named `docker-compose.yml`

   ```yaml
   services:
     cheburek:
       image: ghcr.io/cheburek-bot/cheburek:latest
       restart: unless-stopped
       environment:
         - TOKEN=<your bot token>
         - MESSAGE_CHANCE=0.1
         - IMAGE_CHANGE=0.3
         - MAX_IMAGES_SIZE_PER_GUILD=100
       volumes:
         - ./data:/usr/src/app/data
   ```

2. Run Cheburek

   ```sh
   docker compose up -d
   ```

**Alternatively, clone the repository and run Cheburek using uv:**

1. Clone the repository

   ```sh
   git clone https://github.com/zorreth/cheburek
   ```

2. Copy and configure `.env`

   ```sh
   cp .env.example .env
   ```

3. Start bot using uv

   ```sh
   uv run cheburek
   ```

## Credits

- Idea & implementation by `zorreth`
- Profile picture by `re.alexa`

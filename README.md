# Coral Wellness

Bilingual Telegram Mini App MVP. Independent affiliate project.

## Deployment
Copy `.env.example` to `.env`. Set a strong random ADMIN_KEY, BOT_TOKEN from BotFather, ADMIN_CHAT_ID and optional OPENAI_API_KEY. Never commit secrets.

Run `docker compose up -d --build`. Open http://localhost:8000. Health endpoint: `/api/health`. Use a persistent volume and HTTPS reverse proxy. Configure BotFather menu button with the HTTPS URL. Admin must start the bot before notifications can work.

## Before public launch
Verify official product labels, imagery rights, affiliate links, privacy policy, Russian personal-data requirements, data residency and deletion process. Do not collect medical information. Add rate limits, abuse protection, backups, audit logging and test Telegram authentication, notifications and OpenAI availability. Catalog is incomplete and prices are not verified. No hosting or bot provisioned yet.

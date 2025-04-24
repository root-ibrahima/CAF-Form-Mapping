# Étape 1 — Installer les deps (avec jest)
FROM node:18-alpine AS deps

WORKDIR /app
ENV NODE_ENV=development

COPY backend/package*.json ./backend/
RUN cd backend && npm ci

# Étape finale — Image CI pour GitLab
FROM node:18-alpine

WORKDIR /app/backend

# Copie les deps installées
COPY --from=deps /app/backend/node_modules ./node_modules

# Copie le reste du code
COPY backend .

# Pour test local (optionnel)
CMD ["npm", "test"]

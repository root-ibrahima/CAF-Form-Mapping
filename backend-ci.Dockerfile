# Stage 1: Build (npm install with caching)
FROM node:18 AS deps

WORKDIR /app
COPY backend/package*.json ./backend/
WORKDIR /app/backend
RUN npm ci --prefer-offline --no-audit --progress=false

# Stage 2: Test Runner (l'image utilisée par GitLab CI)
FROM node:18-slim

WORKDIR /app/backend

# Copie seulement les deps installées
COPY --from=deps /app/backend/node_modules ./node_modules

# Copie le reste du code (léger, pas le cache npm)
COPY backend .

# Par défaut, npm test (CI usage)
CMD ["npm", "test"]

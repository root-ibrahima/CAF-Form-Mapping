# Projet de Mappage de Formulaires CAF

## Aperçu

Ce projet fournit une application pour le mappage des formulaires CAF, avec une architecture backend.

## Structure du Projet

- `backend/` - API et logique métier (Node.js)
- `docs/` - Documentation du projet

## Prérequis

- Node.js (v14+)
- npm ou yarn

## Backend

- Gère le traitement et la persistance des données
- Gère la logique de mappage des formulaires

### Installation Backend

```bash
cd backend
npm install
npm run start:dev
```

### Tests Backend

```bash
cd backend
npm run test
npm run test:cov     # Pour les tests avec couverture
npm run test:e2e     # Pour les tests end-to-end
```

## Déploiement

Instructions pour déployer le backend dans un environnement de production.

### Build et déploiement

```bash
# Backend
cd backend
npm run build
npm run start:prod

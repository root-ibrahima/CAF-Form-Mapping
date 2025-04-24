# Projet de Mappage de Formulaires CAF

## Aperçu

Ce projet fournit une application pour le mappage des formulaires CAF, avec une architecture backend et frontend.

## Backend

- Gère le traitement et la persistance des données
- Fournit des points d'API pour le frontend
- Gère la logique de mappage des formulaires

### Installation Back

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

## Intégration

Le frontend communique avec le backend via des appels API RESTful. Consultez la documentation API pour les points d'accès disponibles.

## Déploiement

Instructions pour déployer le backend dans un environnement de production.

### Build et déploiement

```bash
# Backend
cd backend
npm run build
npm run start:prod

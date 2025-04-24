// backend/src/index.js

/**
 * Point d’entrée de l’application Express
 * - Charge les variables d’environnement
 * - Configure le serveur (CORS, JSON, sécurité)
 * - Monte les routes
 * - Démarre l’écoute sur le port configuré (uniquement si lancé directement)
 */

require('dotenv').config();
const express        = require('express');
const cors           = require('cors');
const helmet         = require('helmet');
const rateLimit      = require('express-rate-limit');
const config         = require('./config');
const logementRoutes = require('./routes/logementRoutes');

const app = express();

// Sécurité HTTP headers
app.use(helmet());

// Protection contre brute-force
app.use(rateLimit({
  windowMs: 60 * 1000,   
  max: 100,
}));

// CORS
app.use(cors(config.cors));

// Parse JSON
app.use(express.json());

// Routes
app.use('/api/logement', logementRoutes);

// Health check
app.get('/', (req, res) => {
  res.status(200).send('API CAF Form-Mapping : OK');
});

// Si ce fichier est exécuté directement (node src/index.js), on démarre le serveur.
// Sinon (require dans les tests), on n’appelle pas listen()
if (require.main === module) {
  app.listen(config.port, () => {
    console.log(`Serveur démarré en [${config.env}] sur le port ${config.port}`);
  });
}

module.exports = app;

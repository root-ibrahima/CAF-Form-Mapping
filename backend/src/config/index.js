// backend/src/config/index.js

/**
 * Configuration centrale de l'application
 * Chargement des variables d'environnement et paramètres globaux
 */

const path = require('path');
require('dotenv').config();

module.exports = {
    // Environnement d'exécution : 'development' | 'production' | 'test'
    env: process.env.NODE_ENV || 'development',

    // Port HTTP du serveur
    port: parseInt(process.env.PORT, 10) || 3000,
    
    // Origine CORS
    corsOrigin: process.env.CORS_ORIGIN || '*',

    // Chemin vers le fichier de mapping des logements
    mappingFile: process.env.MAPPING_FILE || path.join(__dirname, '../models/logementMapping.json'),

    // Configuration CORS complète (si besoin)
    cors: {
        origin: process.env.CORS_ORIGIN || '*',
        optionsSuccessStatus: 204
    },

    // Configuration JSON Web Token (si besoin d'authentification future)
    jwt: {
        secret: process.env.JWT_SECRET || 'votre_jwt_secret',
        expiresIn: process.env.JWT_EXPIRES_IN || '1h'
    }
};

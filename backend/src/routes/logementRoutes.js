// backend/src/routes/logementRoutes.js

/**
 * Routes pour la ressource "logement"
 * Montées sous /api/logement
 */

const express = require('express');
const router  = express.Router();
const {
  getMapping,
  getFlow,
  submit
} = require('../controllers/logementController');

/**
 * GET  /api/logement
 * Retourne les champs communs et la liste des types de logement
 */
router.get('/', getMapping);

/**
 * GET  /api/logement/:type/:sousType?
 * Retourne le flow (sous-étapes et champs) pour un type de logement
 * :sousType est optionnel si le type n'en a pas
 */
router.get('/:type/:sousType?', getFlow);

/**
 * POST /api/logement
 * Reçoit les données du formulaire (commun + flow) pour validation et traitement
 */
router.post('/', submit);

module.exports = router;

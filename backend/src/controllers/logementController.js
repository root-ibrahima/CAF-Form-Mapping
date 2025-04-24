// backend/src/controllers/logementController.js

/**
 * Contrôleur pour la ressource "logement"
 * - getMapping : renvoie les champs communs et la liste des types
 * - getFlow    : renvoie le flow (sous-étapes + champs) pour un type / sous-type
 * - submit     : valide et traite les données envoyées
 */

const { communSchema, schemaPour } = require('../validation/logementValidation');
const mapping                       = require('../models/logementMapping');

exports.getMapping = (req, res) => {
  res.json({
    commun: mapping.commun,
    types:  Object.keys(mapping.flow)
  });
};

exports.getFlow = (req, res) => {
  const { type, sousType } = req.params;
  const node = mapping.flow[type];
  if (!node) {
    return res.status(404).json({ error: `Type inconnu : ${type}` });
  }
  res.json(node);
};

exports.submit = async (req, res) => {
  try {
    // Log du corps de la requête pour debug
    console.log('REQ.BODY =>', JSON.stringify(req.body));

    // 1) Validation des champs communs (ex: codePostal)
    await communSchema.validateAsync(req.body, { abortEarly: false });

    // 2) Préparation des données spécifiques
    const { type, sousType, ...rest } = req.body;

    // 2.1) Vérifier que le type existe dans le mapping
    if (!mapping.flow[type]) {
      return res.status(400).json({ error: [`Type inconnu : ${type}`] });
    }

    // 3) Construction du schema en passant req.body pour lire meuble/statut
    const schema = schemaPour(type, sousType, req.body);

    // 4) Validation des champs selon le type/sousType
    await schema.validateAsync(rest, { abortEarly: false });

    // 5) TODO : votre logique métier (calcul APL, enregistrement, etc.)
    console.log('Submit OK');
    return res.json({ success: true });

  } catch (err) {
    if (err.isJoi) {
      // Erreurs de validation Joi
      const messages = err.details.map(d => d.message);
      return res.status(400).json({ error: messages });
    }
    // Erreur serveur inattendue
    console.error(err);
    return res.status(500).json({ error: 'Erreur interne du serveur' });
  }
};

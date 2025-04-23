// backend/src/validation/logementValidation.js

/**
 * Définit les schémas Joi pour valider les données du formulaire logement
 */

const Joi     = require('joi');
const mapping = require('../models/logementMapping');

//
// Schéma pour les champs "communs" (toujours requis)
//
const communSchema = Joi.object({
  codePostal: Joi.string()
    .length(5)
    .pattern(/^\d{5}$/)
    .required()
}).unknown(true);  // autorise les autres clés (type, meuble, etc.)

/**
 * Construit dynamiquement un schéma Joi pour les champs spécifiques
 * @param {string} type     - type de logement (ex: "chambre", "appartementMaison", ...)
 * @param {string} sousType - sous-type éventuel (ex: "studio" pour "crous")
 * @param {object} body     - le corps de la requête pour accéder à meuble/statut
 * @returns Joi.ObjectSchema
 */
function schemaPour(type, sousType, body = {}) {
  const node = mapping.flow[type];
  if (!node) {
    throw new Error(`Type inconnu pour validation : ${type}`);
  }

  let fields;

  // 1) Cas simple : node.fields est un tableau
  if (Array.isArray(node.fields)) {
    fields = node.fields;

  // 2) Type CROUS ou autre avec sousType mais fields au top
  } else if (node.sousType && Array.isArray(node.fields)) {
    fields = node.fields;

  // 3) Cas "chambre" (hors CROUS) : node.meuble + node.fields objet { "true":[], "false":[] }
  } else if (Array.isArray(node.meuble) && typeof node.fields === 'object') {
    const flagMeuble = Boolean(body.meuble);
    fields = node.fields[String(flagMeuble)];

  // 4) Cas "appartementMaison" avec sousFlow
  } else if (node.sousFlow) {
    const statut = body.statut;
    const subNode = node.sousFlow[statut];
    if (!subNode) {
      throw new Error(`Statut inconnu pour ${type} : ${statut}`);
    }
    // si subNode.fields est un tableau
    if (Array.isArray(subNode.fields)) {
      fields = subNode.fields;
    } else {
      // subNode.fields est un objet { "true":[], "false":[] }
      const flagMeuble = Boolean(body.meuble);
      fields = subNode.fields[String(flagMeuble)];
    }

  } else {
    throw new Error(`Impossible de construire le schéma pour type=${type}, sousType=${sousType}`);
  }

  // Construire le schema Joi à partir du tableau fields
  const desc = {};
  fields.forEach(f => {
    let rule = f.type === 'number' ? Joi.number() : Joi.string();
    if (f.required) {
      rule = rule.required();
    }
    desc[f.key] = rule;
  });

  return Joi.object(desc).unknown(true);
}

module.exports = { communSchema, schemaPour };

const fs = require('fs');
const path = require('path');
const mapping = require('../src/models/logementMapping');

const outputDir = path.join(__dirname, '../test/payloads');

// Assure que le dossier existe
if (!fs.existsSync(outputDir)) fs.mkdirSync(outputDir, { recursive: true });

function generateCommunPayload() {
  return {
    codePostal: '75001',
    situationFamiliale: 'seul',
    resourcesNettes: ['aucunRevenu'],
    nombreEnfants: 0,
    enfantFlow: {
      ageMoins21: [false],
      sousFlow: { false: { statut: ['étudiant'] } }
    }
  };
}

Object.entries(mapping.flow).forEach(([type, node]) => {
  let payload = generateCommunPayload();
  payload.type = type;

  try {
    // 1) Si node.fields est un array directement
    if (Array.isArray(node.fields)) {
      node.fields.forEach(f => {
        payload[f.key] = f.type === 'number' ? 123 : 'val';
      });
    }

    // 2) Si node.fields dépend du meuble (booléen)
    else if (Array.isArray(node.meuble) && typeof node.fields === 'object') {
      payload.meuble = true;
      const fields = node.fields['true'];
      fields.forEach(f => {
        payload[f.key] = f.type === 'number' ? 456 : 'valeur';
      });
    }

    // 3) Si sousFlow existe
    else if (node.sousFlow) {
      payload.statut = Object.keys(node.sousFlow)[0];
      const subNode = node.sousFlow[payload.statut];

      if (Array.isArray(subNode.fields)) {
        subNode.fields.forEach(f => {
          payload[f.key] = f.type === 'number' ? 789 : 'abc';
        });
      } else if (typeof subNode.fields === 'object') {
        payload.meuble = false;
        const fields = subNode.fields['false'];
        fields.forEach(f => {
          payload[f.key] = f.type === 'number' ? 111 : 'str';
        });
      }
    }

    // 4) Cas spécial sousType + fields
    if (node.sousType && Array.isArray(node.fields)) {
      payload.sousType = 'test';
      node.fields.forEach(f => {
        payload[f.key] = f.type === 'number' ? 222 : 'sousVal';
      });
    }

    const filename = `payload_${type}.json`;
    const filepath = path.join(outputDir, filename);
    fs.writeFileSync(filepath, JSON.stringify(payload, null, 2));
    console.log(`✅ Généré : ${filename}`);
  } catch (err) {
    console.warn(`⚠️  Erreur pour type "${type}" : ${err.message}`);
  }
});

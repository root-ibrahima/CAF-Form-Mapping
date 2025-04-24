// backend/test/e2e/logement.e2e.test.js

/**
 * Tests End-to-End pour l'API CAF Form-Mapping logement.
 * Nécessite que votre Express app soit exportée depuis src/app.js
 * et démarrée dans src/index.js via `require('./app').listen(...)`.
 */

const request = require('supertest');
const fs      = require('fs');
const path    = require('path');
const app     = require('../../src/index');

describe('API Logement (E2E) - Endpoints de base', () => {

  // Health check
  it('GET / doit répondre 200 OK', async () => {
    const res = await request(app).get('/');
    expect(res.status).toBe(200);
    expect(res.text).toMatch(/OK/);
  });

  // GET mapping global
  it('GET /api/logement renvoie champs communs et types', async () => {
    const res = await request(app).get('/api/logement');
    expect(res.status).toBe(200);
    expect(res.body).toHaveProperty('commun');
    expect(Array.isArray(res.body.commun)).toBe(true);
    expect(res.body).toHaveProperty('types');
    expect(res.body.types).toContain('appartementMaison');
  });

  // GET flow pour un type existant
  it('GET /api/logement/appartementMaison renvoie le flow', async () => {
    const res = await request(app).get('/api/logement/appartementMaison');
    expect(res.status).toBe(200);
    expect(res.body).toHaveProperty('statut');
    expect(res.body.sousFlow).toHaveProperty('location');
  });

  // GET flow pour un type inconnu
  it('GET /api/logement/unknown renvoie 404', async () => {
    const res = await request(app).get('/api/logement/unknown');
    expect(res.status).toBe(404);
    expect(res.body.error).toMatch(/Type inconnu/);
  });

  // POST validation échoue si champs manquants
  it('POST /api/logement sans body renvoie 400 avec message', async () => {
    const res = await request(app)
      .post('/api/logement')
      .send({})
      .set('Content-Type', 'application/json');

    expect(res.status).toBe(400);
    expect(res.body.error).toEqual(
      expect.arrayContaining([expect.stringContaining('"codePostal" is required')])
    );
  });

  // POST flow chambre valide
  it('POST /api/logement pour chambre (meublé) renvoie success', async () => {
    const payload = {
      codePostal: '75001',
      type:       'chambre',
      meuble:     true,
      partLoyerCc: 350,
      situationFamiliale: 'seul',
      resourcesNettes:    ['salaires'],
      nombreEnfants:      0,
      enfantFlow: {
        ageMoins21: [false],
        sousFlow: { false: { statut: ['salarié'] } }
      }
    };
    const res = await request(app)
      .post('/api/logement')
      .send(payload)
      .set('Content-Type', 'application/json');

    expect(res.status).toBe(200);
    expect(res.body).toEqual({ success: true });
  });

  // POST appartementMaison / location non meublé valide
  it('POST /api/logement pour appartementMaison non meublé renvoie success', async () => {
    const payload = {
      codePostal: '13001',
      type:       'appartementMaison',
      statut:     'location',
      meuble:     false,
      montantPartLoyerHc: 500,
      situationFamiliale: 'couple',
      conjointSituationActuelle: 'rsa',
      resourcesNettes: ['allocationsChomageEtPrereTraite'],
      indemnisationChomage: true,
      conjointIndemnisationChomage: false,
      nombreEnfants: 1,
      enfantFlow: {
        ageMoins21: [true],
        sousFlow: {
          true: {
            revenuPlus4500: [false],
            sousFlow: { false: { fields: [] } },
            statut: ['étudiant']
          }
        }
      }
    };
    const res = await request(app)
      .post('/api/logement')
      .send(payload)
      .set('Content-Type', 'application/json');

    expect(res.status).toBe(200);
    expect(res.body.success).toBe(true);
  });

  // POST type invalide provoque erreur Joi
  it('POST /api/logement avec type invalide renvoie 400', async () => {
    const payload = {
      codePostal: '75001',
      type:       'inconnu',
      situationFamiliale: 'seul',
      resourcesNettes: ['aucunRevenu'],
      nombreEnfants: 0,
      enfantFlow: { ageMoins21: [false], sousFlow: { false: { statut: ['autre'] } } }
    };
    const res = await request(app)
      .post('/api/logement')
      .send(payload)
      .set('Content-Type', 'application/json');

    expect(res.status).toBe(400);
    expect(res.body.error.length).toBeGreaterThan(0);
  });

});

describe('E2E POST /api/logement - Scénarios complets (payloads)', () => {
  const payloadDir = path.join(__dirname, '../payloads');
  const files = fs.readdirSync(payloadDir).filter(f => f.endsWith('.json'));

  files.forEach(file => {
    const payload = require(path.join(payloadDir, file));
    it(`⚙️  Payload ${file} -> status 200`, async () => {
      console.log(`⚙️  Test payload: ${file}`);
      const res = await request(app)
        .post('/api/logement')
        .send(payload)
        .set('Content-Type', 'application/json');
      expect(res.status).toBe(200);
      expect(res.body).toEqual({ success: true });
    });
  });
});

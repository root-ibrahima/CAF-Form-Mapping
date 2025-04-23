// backend/scripts/extractLogementMapping.js

/**
 * Génère backend/src/models/logementMapping.json
 * à partir du simulateur CAF (Headless Chrome + Puppeteer)
 */
const fs        = require('fs');
const puppeteer = require('puppeteer');

(async () => {
  const URL = 'https://wwwd.caf.fr/wps/portal/.../LeLogement#/declaration';
  const browser = await puppeteer.launch({ headless: true });
  const page    = await browser.newPage();
  await page.goto(URL, { waitUntil: 'networkidle2' });

  // Récupère le champ code postal
  const mapping = { commun: [], flow: {} };
  const cpLabel = await page.$eval('label[for="code-postal-caf"]', el => el.innerText.trim());
  mapping.commun.push({ key: 'codePostal', label: cpLabel, type: 'text', required: true });

  // Identifie les types de logement
  const types = await page.$$eval('button[data-type-logement]', btns =>
    btns.map(b => ({ id: b.getAttribute('data-id'), label: b.innerText.trim() }))
  );

  for (let t of types) {
    mapping.flow[t.id] = {};
    // clique et attends API
    await Promise.all([
      page.click(`button[data-id="${t.id}"]`),
      page.waitForResponse(r => r.url().includes('/api/') && r.status()===200)
    ]);

    // cherche sous-types, statut, meuble… ou passe direct aux champs finaux
    const sous = await page.$$eval('button[data-sous-type]', btns => btns.map(b=>b.getAttribute('data-id')));
    if (sous.length) {
      mapping.flow[t.id].sousType = sous;
      mapping.flow[t.id].fieldsBySous = {};
      for (let st of sous) {
        await page.click(`button[data-id="${st}"]`);
        const fields = await page.$$eval('input[name], select[name]', els =>
          els.map(e => ({
            key: e.name,
            label: document.querySelector(`label[for="${e.id}"]`)?.innerText.replace('*','').trim()|| e.name,
            type: e.tagName==='SELECT'?'select':e.type||'text',
            required: e.required,
            options: e.tagName==='SELECT'? [...e.options].map(o=>o.innerText.trim()).filter(v=>v):undefined
          }))
        );
        mapping.flow[t.id].fieldsBySous[st] = fields;
      }
    } else {
      const fields = await page.$$eval('input[name], select[name]', els =>
        els.map(e => ({
          key: e.name,
          label: document.querySelector(`label[for="${e.id}"]`)?.innerText.replace('*','').trim()|| e.name,
          type: e.tagName==='SELECT'?'select':e.type||'text',
          required: e.required,
          options: e.tagName==='SELECT'? [...e.options].map(o=>o.innerText.trim()).filter(v=>v):undefined
        }))
      );
      mapping.flow[t.id].fields = fields;
    }
  }

  fs.writeFileSync(
    __dirname + '/../src/models/logementMapping.json',
    JSON.stringify(mapping, null, 2),
    'utf-8'
  );
  console.log('logementMapping.json généré.');
  await browser.close();
})();

// frontend/src/services/logementService.js
import axios from 'axios';

export async function fetchMapping() {
  return (await axios.get('/api/logement')).data;
}

export async function fetchFlow(type, sousType) {
  return (await axios.get(`/api/logement/${type}/${sousType||''}`)).data;
}

export async function sendData(payload) {
  return (await axios.post('/api/logement/submit', payload)).data;
}

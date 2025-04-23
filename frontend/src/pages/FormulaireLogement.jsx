// frontend/src/pages/FormulaireLogement.jsx
import React, { useState, useEffect } from 'react';
import { fetchMapping, fetchFlow, sendData } from '../services/logementService';

export default function FormulaireLogement() {
  const [communs, setCommuns] = useState([]);
  const [types, setTypes]     = useState([]);
  const [flow, setFlow]       = useState({});
  const [step, setStep]       = useState('communs');
  const [data, setData]       = useState({});

  useEffect(() => {
    fetchMapping().then(({ commun, types }) => { setCommuns(commun); setTypes(types); });
  }, []);

  const onSelectType = async (type) => {
    setData({ ...data, type });
    const node = await fetchFlow(type);
    setFlow(node);
    setStep(node.sousType ? 'sousType' : 'fields');
  };

  const onSelectSousType = async (s) => {
    setData({ ...data, sousType: s });
    const node = await fetchFlow(data.type, s);
    setFlow(node);
    setStep('fields');
  };

  const handleChange = e => {
    const { name, value, type } = e.target;
    setData({ ...data, [name]: type==='checkbox'?e.target.checked:value });
  };

  const handleSubmit = e => {
    e.preventDefault();
    sendData(data).then(() => alert('Envoyé !'));
  };

  return (
    <form onSubmit={handleSubmit}>
      {step==='communs' && communs.map(f=>(
        <div key={f.key}>
          <label>{f.label}</label>
          <input name={f.key} type={f.type} required={f.required} onChange={handleChange}/>
        </div>
      ))}
      {step==='communs' && types.map(t=>(
        <button key={t} type="button" onClick={()=>onSelectType(t)}>{t}</button>
      ))}
      {step==='sousType' && flow.sousType.map(s=>(
        <button key={s} type="button" onClick={()=>onSelectSousType(s)}>{s}</button>
      ))}
      {step==='fields' && flow.fields.map(f=>(
        <div key={f.key}>
          <label>{f.label}</label>
          {f.type==='select' 
            ? <select name={f.key} required={f.required} onChange={handleChange}>
                <option value="">--</option>
                {f.options.map(o=><option key={o}>{o}</option>)}
              </select>
            : <input name={f.key} type={f.type} required={f.required} onChange={handleChange}/>
          }
        </div>
      ))}
      {step==='fields' && <button type="submit">Valider</button>}
    </form>
  );
}

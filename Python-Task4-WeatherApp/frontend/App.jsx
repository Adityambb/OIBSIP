import React, {useState} from 'react';
import {createRoot} from 'react-dom/client';
function WeatherApp(){
  const [location,setLocation]=useState('Kolkata'), [unit,setUnit]=useState('C'), [data,setData]=useState(null), [notice,setNotice]=useState('Search for a city to view the forecast.'), [error,setError]=useState(false), [busy,setBusy]=useState(false);
  const temp=c=>((unit==='F')?c*9/5+32:c).toFixed(1)+'°'+unit;
  async function search(e){
    e.preventDefault(); setBusy(true);setError(false);setData(null);setNotice('Loading weather…');
    try{
      const response=await fetch('/api/weather?location='+encodeURIComponent(location.trim()));
      const payload=await response.json();
      if(!response.ok)throw new Error(payload.error||'Could not retrieve weather');
      setData(payload);setNotice('Current data · '+payload.timezone);
    }catch(e){setError(true);setNotice(e.message||'Could not reach the server.')}finally{setBusy(false)}
  }
  return <main>
    <header><div><h1>Atmos</h1><p className="small">Local weather, clearly.</p></div><select id="unit" aria-label="Temperature units" value={unit} onChange={e=>setUnit(e.target.value)}><option value="C">°C</option><option value="F">°F</option></select></header>
    <form onSubmit={search}><input id="location" aria-label="City or ZIP code" value={location} onChange={e=>setLocation(e.target.value)} placeholder="City or postal code" required maxLength={120}/><button id="go" disabled={busy}>{busy?'Loading…':'Get weather'}</button></form>
    <p id="notice" className={error?'error':''} role="status">{notice}</p>
    {!data && !error && !busy && <div className="empty">☁<br/>Your current conditions, hourly outlook and five-day forecast will appear here.</div>}
    {data && <section id="result">
      <div className="card hero"><div><p id="place">{data.location} · {data.time.replace('T',' ')}</p><div className="temperature" id="temperature">{temp(data.temperature)}</div><p id="condition">{data.description}</p><p className="small">Humidity {data.humidity}% · Wind {data.wind} km/h · {data.temperature}°C / {(data.temperature*9/5+32).toFixed(1)}°F</p></div><div className="symbol" aria-hidden="true">{data.symbol}</div></div>
      <section className="card"><h2>Next 6 hours</h2><div id="hours" className="grid">{data.hourly.map(h=><div key={h.time} className="tile"><small>{h.time.slice(-5)}</small><span>{h.symbol}</span><strong>{temp(h.temp)}</strong><small>{h.description}</small></div>)}</div></section>
      <section className="card"><h2>5-day forecast</h2><div id="days">{data.daily.map(d=><div key={d.date} className="day"><strong>{d.date}</strong><span>{d.symbol} {d.description}</span><span>{temp(d.low)} – {temp(d.high)}</span></div>)}</div></section>
      <p className="small">Weather data from <a href="https://open-meteo.com/" style={{color:'#d1eaff'}}>Open-Meteo</a>.</p>
    </section>}
  </main>
}
createRoot(document.getElementById('root')).render(<WeatherApp/>);

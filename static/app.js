"use strict";
// El navegador nunca realiza peticiones a rickandmortyapi.com: solo a Flask.
const $ = (id) => document.getElementById(id);
const form = $("searchForm");
const resourceInput = $("resource");
const state = {page: 1, previous: null, next: null};
let lastRaw = "";
const labels = {character:"PERSONAJES",episode:"EPISODIOS",location:"UBICACIONES"};

function element(tag, className, content) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (content !== undefined) node.textContent = String(content);
  return node;
}
function line(parent, name, value) {
  parent.appendChild(element("p", "", `${name}: ${value ?? "No informado"}`));
}
function validCharacterImage(raw) {
  try {
    const url = new URL(raw);
    return url.protocol === "https:" && url.hostname === "rickandmortyapi.com" && url.pathname.startsWith("/api/character/avatar/") ? url.href : null;
  } catch { return null; }
}
function card(record, resource) {
  const item = element("article", "data-card");
  if (resource === "character") {
    const image = validCharacterImage(record.image);
    if (image) {const img = element("img"); img.src=image;img.alt=`Personaje: ${record.name ?? "sin nombre"}`;img.loading="lazy";item.appendChild(img);}
  }
  const body = element("div", "card-main");
  body.appendChild(element("p","card-meta",`${resource} #${record.id ?? "?"}`));
  body.appendChild(element("h3","",record.name ?? "Sin nombre"));
  if (resource === "character") {
    const st = (record.status || "unknown").toLowerCase();
    body.appendChild(element("span",`tag ${st === "dead" ? "dead" : st === "alive" ? "" : "unknown"}`,st === "alive"?"Vivo":st === "dead"?"Muerto":"Desconocido"));
    line(body,"Especie",record.species);line(body,"Género",record.gender);
    line(body,"Origen",record.origin?.name);line(body,"Ubicación",record.location?.name);
  } else if (resource === "episode") {
    line(body,"Código",record.episode);line(body,"Emisión",record.air_date);
    line(body,"Personajes",Array.isArray(record.characters)?record.characters.length:"Sin datos");
  } else {
    line(body,"Tipo",record.type);line(body,"Dimensión",record.dimension);
    line(body,"Residentes",Array.isArray(record.residents)?record.residents.length:"Sin datos");
  }
  item.appendChild(body);return item;
}
function showMessage(message, isError=false) {
  const root = $("messages");root.replaceChildren();
  root.appendChild(element("div",`notice ${isError?"error":""}`,message));
}
function updateResourceFields() {
  const isCharacter=resourceInput.value === "character";
  $("statusWrap").hidden = !isCharacter;
  $("speciesWrap").hidden = !isCharacter;
  $("resourceLabel").textContent=labels[resourceInput.value];
}
function paramsFor(page) {
  const params=new URLSearchParams({resource:resourceInput.value,page:String(page)});
  const name=$("name").value.trim(); if(name)params.set("name",name);
  if(resourceInput.value === "character") {
    if($("status").value !== "all")params.set("status",$("status").value);
    const species=$("species").value.trim();if(species)params.set("species",species);
  }
  return params;
}
async function load(page=1) {
  const params=paramsFor(page), uri=`/api/explore?${params.toString()}`;
  $("http-url").textContent=uri;$("http-status").textContent="Consultando…";
  $("loading").hidden=false;$("searchBtn").disabled=true;
  try {
    const response=await fetch(uri,{headers:{Accept:"application/json"}});
    const payload=await response.json();
    $("http-status").textContent=`HTTP ${response.status}`;
    lastRaw=JSON.stringify(payload,null,2);
    $("rawJson").textContent=lastRaw.length>14000?lastRaw.slice(0,14000)+"\n… [vista abreviada]":lastRaw;
    $("cards").replaceChildren();
    $("pagination").hidden=true;
    if(!payload.ok){showMessage(payload.error ?? "No se obtuvieron resultados.",true);$("summary").textContent="Consulta sin resultados.";return;}
    $("messages").replaceChildren();
    const fragment=document.createDocumentFragment();
    payload.results.forEach((r)=>fragment.appendChild(card(r,payload.resource)));
    $("cards").appendChild(fragment);
    state.page=page;state.previous=payload.pagination.prev;state.next=payload.pagination.next;
    $("pagination").hidden=false;
    $("prevBtn").disabled=!state.previous;$("nextBtn").disabled=!state.next;
    $("pageSummary").textContent=`Página ${page} de ${payload.pagination.pages ?? "?"}`;
    $("summary").textContent=`${payload.pagination.count ?? 0} registros encontrados · ${payload.results.length} mostrados`;
    // La URL incluye los filtros para que el resultado sea reproducible.
    history.replaceState({},"",`/?${params.toString()}`);
  } catch {
    $("cards").replaceChildren();$("pagination").hidden=true;
    $("http-status").textContent="Error de red";
    showMessage("No se pudo completar la solicitud al servidor.",true);
  } finally {$("loading").hidden=true;$("searchBtn").disabled=false;}
}
resourceInput.addEventListener("change",updateResourceFields);
form.addEventListener("submit",(event)=>{event.preventDefault();load(1);});
$("resetBtn").addEventListener("click",()=>{form.reset();updateResourceFields();load(1);});
$("prevBtn").addEventListener("click",()=>{if(state.previous)load(state.previous);});
$("nextBtn").addEventListener("click",()=>{if(state.next)load(state.next);});
$("copyJson").addEventListener("click",async()=>{
  if(!lastRaw)return;
  try{await navigator.clipboard.writeText(lastRaw);$("copyJson").textContent="Copiado";}
  catch{$("copyJson").textContent="No permitido";}
});
const supplied=new URLSearchParams(location.search);
for(const key of ["resource","name","status","species"]){
  const node=$(key);if(node && supplied.has(key)){
    if(node.tagName === "SELECT" && Array.from(node.options).some(o=>o.value === supplied.get(key))) node.value=supplied.get(key);
    else if(node.tagName === "INPUT")node.value=supplied.get(key).slice(0,node.maxLength);
  }
}
updateResourceFields();
const initialPage=Number(supplied.get("page"));
if(location.search)load(Number.isInteger(initialPage)&&initialPage>0?initialPage:1);

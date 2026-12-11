#!/usr/bin/env python3
"""MANZO AI Home v2 — QUESTION > EVIDENCE > DECISION, IT/EN/ES.

Published trilingual Home. Render Cognitive Flow artwork; preserve shared Academy cards,
footer and language gateway while improving the first learning step.
Reads exact destinations and titles from existing Academy and the 7 real Home
course cards; appends a minimal, unstyled-by-default index to each Academy
so no course disappears from public navigation.

Usage:
  python3 theme/publish-home-magic-v2.py --site _site
  python3 theme/publish-home-magic-v2.py --site _site --verify-only

This script must run AFTER all existing Home card publishers and SEO polish
in the preview build. It replaces the main content inside <main id="content">
and preserves the main wrapper, sidebar, language controls, footer and root page.
"""
from __future__ import annotations

import argparse
from html import escape, unescape
from pathlib import Path
import re
import hashlib
import importlib.util
import json
import shutil
from urllib.parse import urlsplit
from academy_catalog import foundational_route, FEATURED, inventory, home_showcase_ids

ROOT=Path(__file__).resolve().parent
BASE="/manzo-ai/"
CSS=ROOT/"home-magic-v2.css"
JS=ROOT/"home-magic-v2.js"
MARKER='data-ma-home-v2="preview"'
LOCALES=("it","en","es")
ACADEMY={"it":"academy","en":"academy","es":"academia"}
ABOUT={"it":"chi-siamo","en":"about","es":"quienes-somos"}
PROF={"it":"it/formazione/costruire-in-sicurezza","en":"en/learning/build-safely","es":"es/formacion/construir-con-seguridad"}
TEACHING_IT="it/formazione/ia-per-la-didattica"
PAGES={
 "it":{
  "title":"Impara a usare l’intelligenza artificiale | MANZO AI",
  "desc":"Impara a usare l’intelligenza artificiale con lezioni gratuite, esercizi e laboratori: prompt, verifica delle risposte e skill. Parti da zero, senza account.",
  "eyebrow":"MANZO AI · ACADEMY APERTA E GRATUITA",
  "h1":"Impara a usare l’IA con metodo, un passo alla volta",
  "lead":"Dalla prima domanda ai flussi di lavoro controllati: distingui ciò che è vero da ciò che l’IA inventa, senza tecnicismi inutili.",
  "primary":"Inizia la Lezione 01 (20 min)",
  "secondary":"Esplora i 25 moduli",
  "magic_alt":"Tre tappe connesse del metodo: la domanda, il metodo e la prova.",
  "magic_note":"La magia incuriosisce, ma spesso sbaglia. Il metodo ti rende autonomo.",
  "pause":"Ferma lo scorrimento del manifesto","play":"Riprendi lo scorrimento del manifesto",
  "pause_short":"Ferma scorrimento","play_short":"Riprendi","lab_label":"Conoscenza e prompt",
  "magic_steps":["LA DOMANDA","IL METODO","LA PROVA"],
  "featured":"Scegli il tuo punto di partenza",
  "featured_lead":"Fai la domanda giusta, applica il metodo, verifica le prove. Tre ingressi, tre risultati concreti.",
  "selection":"Approfondisci con i corsi verticali",
  "academy":"Esplora tutta l’Academy",
  "kind":["Corso","Modulo","Lezione","Lezione","Lezione","Lezione"],
  "codes":["AI / 01","DEV / 02","AI / 03","LAB / 04","QA / 05","OPS / 06"],
  "hooks":[
   "Come riconosci un errore che sembra perfetto?",
   "Quel codice generato dall’IA, lo metteresti in produzione?",
   "Perché l’IA a volte si inventa le cose?",
   "Perché la stessa domanda dà risposte così diverse?",
   "Come controlli una risposta prima di usarla?",
   "Chi risponde quando l’IA sbaglia nel tuo lavoro?"
  ],
  "tags":[["Fonti","Verificabilità"],["Coding","Controllo"],["Modelli","Fondamenti"],["Prompt","Metodo"],["Qualità","Evidenze"],["Processi","Supervisione"]],
  "open":"Apri il percorso",
  "focus_title":"L’IA accelera il lavoro. La responsabilità resta tua",
  "focus_intro":"Approfondisci con percorsi pensati per chi insegna e per chi prende decisioni sul lavoro.",
  "teacher":"Porta l’IA in classe senza perdere il controllo",
  "teacher_text":"Progetta attività, verifica i materiali e mantieni centrale la responsabilità educativa.",
  "teacher_note":"Il corso completo è attualmente disponibile in italiano",
  "teacher_cta":"Scopri AI Teaching Lab",
  "professional":"Quando un errore dell’IA costa caro",
  "professional_text":"Dati, sicurezza e supervisione umana: costruisci flussi che puoi controllare.",
  "professional_cta":"Impara a costruire in sicurezza",
  "challenge_eyebrow":"IL PENSIERO CRITICO SI ALLENA",
  "challenge":"Sai distinguere un’intuizione da una prova?",
  "challenge_text":"Metti alla prova le tue certezze. Non serve conoscere tutte le risposte: serve sapere cosa controllare.",
  "challenge_cta":"Fai il test di pensiero critico",
  "closing":"Un progetto indipendente, costruito sulle fonti",
  "closing_text":"MANZO AI è curato da Marcelo Javier Fernandez Caballero, sotto il marchio MARCELUS AI LAB. Laboratorio educativo indipendente, con fonti tracciabili e accesso libero, senza certificazioni accreditate.",
  "about":"Scopri chi siamo",
  "extra":"Altri percorsi da esplorare",
  "extra_lead":"Sono già pubblicati e rimangono disponibili in questa Academy.",
  "note":"Risorse formative aperte · Nessuna certificazione accreditata",
 },
 "en":{
  "title":"Learn artificial intelligence: free AI lessons | MANZO AI",
  "desc":"Learn AI with free lessons, exercises and practical labs on prompts, source checking and reusable skills. Start with the basics, without an account.",
  "eyebrow":"MANZO AI · FREE OPEN ACADEMY",
  "h1":"Learn to use AI with method, one step at a time",
  "lead":"From your first question to controlled workflows: distinguish what is true from what AI invents, without unnecessary jargon.",
  "primary":"Start Lesson 01 (20 min)",
  "secondary":"Explore all 25 resources",
  "magic_alt":"Three connected stages of the method: the question, the method and the evidence.",
  "magic_note":"Magic sparks curiosity, but often gets things wrong. Method builds independence.",
  "pause":"Stop the manifesto animation","play":"Resume the manifesto animation",
  "pause_short":"Stop motion","play_short":"Resume","lab_label":"Knowledge & Prompt Lab",
  "magic_steps":["THE QUESTION","THE METHOD","THE EVIDENCE"],
  "featured":"Choose your starting point",
  "featured_lead":"Ask the right question, apply the method, check the evidence. Three starting points, three practical outcomes.",
  "selection":"Go deeper with specialist courses",
  "academy":"Explore the full Academy",
  "kind":["Course","Module","Lesson","Lesson","Lesson","Lesson"],
  "codes":["AI / 01","DEV / 02","AI / 03","LAB / 04","QA / 05","OPS / 06"],
  "hooks":[
   "How can an error look entirely convincing?",
   "Would you put that AI-generated code into production?",
   "Why does AI sometimes make things up?",
   "Why can one question lead to different answers?",
   "How do you check an answer before using it?",
   "Who is accountable when AI fails at work?"
  ],
  "tags":[["Sources","Evidence"],["Coding","Review"],["Models","Foundations"],["Prompts","Method"],["Quality","Verification"],["Workflows","Oversight"]],
  "open":"Open learning path",
  "focus_title":"AI speeds up work. Responsibility stays with you",
  "focus_intro":"Go deeper with learning paths for educators and working professionals.",
  "teacher":"Bring AI into your classroom without losing control",
  "teacher_text":"Design activities, verify materials and keep educational responsibility human.",
  "teacher_note":"The full AI Teaching Lab is currently available in Italian",
  "teacher_cta":"Explore AI Teaching Lab in Italian",
  "professional":"When an AI error has real consequences",
  "professional_text":"Protect data, manage operational risk and design workflows with human oversight.",
  "professional_cta":"Learn to build safely",
  "challenge_eyebrow":"CRITICAL THINKING TAKES PRACTICE",
  "challenge":"Can you tell an intuition from evidence?",
  "challenge_text":"Challenge your assumptions. You need not know every answer; you need to know what to check.",
  "challenge_cta":"Take the critical thinking test",
  "closing":"An independent project grounded in sources",
  "closing_text":"MANZO AI is curated by Marcelo Javier Fernandez Caballero under the MARCELUS AI LAB brand. An independent educational lab with traceable sources, open access and no accredited certification.",
  "about":"About this project",
  "extra":"More learning paths",
  "extra_lead":"These published courses remain available through the Academy.",
  "note":"Open learning resources · No accredited certification",
 },
 "es":{
  "title":"Aprende inteligencia artificial gratis | MANZO AI",
  "desc":"Aprende inteligencia artificial con lecciones gratuitas, ejercicios y talleres de prompts, verificación y skills. Empieza desde cero, sin cuenta.",
  "eyebrow":"MANZO AI · ACADEMIA ABIERTA Y GRATUITA",
  "h1":"Aprende a usar la IA con método, paso a paso",
  "lead":"Desde tu primera pregunta hasta los flujos de trabajo controlados: distingue lo verdadero de lo que inventa la IA, sin tecnicismos innecesarios.",
  "primary":"Inicia la Lección 01 (20 min)",
  "secondary":"Explora los 25 recursos",
  "magic_alt":"Tres etapas conectadas del método: la pregunta, el método y la prueba.",
  "magic_note":"La magia despierta curiosidad, pero a menudo se equivoca. El método te da autonomía.",
  "pause":"Detener la animación del manifiesto","play":"Reanudar la animación del manifiesto",
  "pause_short":"Detener animación","play_short":"Reanudar","lab_label":"Conocimiento y prompts",
  "magic_steps":["LA PREGUNTA","EL MÉTODO","LA PRUEBA"],
  "featured":"Elige tu punto de partida",
  "featured_lead":"Haz la pregunta adecuada, aplica el método y verifica las pruebas. Tres entradas, tres resultados concretos.",
  "selection":"Profundiza con cursos especializados",
  "academy":"Explora toda la Academia",
  "kind":["Curso","Módulo","Lección","Lección","Lección","Lección"],
  "codes":["AI / 01","DEV / 02","AI / 03","LAB / 04","QA / 05","OPS / 06"],
  "hooks":[
   "¿Cómo reconoces un error que parece perfecto?",
   "¿Publicarías ese código generado por IA?",
   "¿Por qué a veces la IA inventa cosas?",
   "¿Por qué una misma pregunta da respuestas tan distintas?",
   "¿Cómo compruebas una respuesta antes de utilizarla?",
   "¿Quién responde si la IA se equivoca en tu trabajo?"
  ],
  "tags":[["Fuentes","Evidencias"],["Código","Revisión"],["Modelos","Fundamentos"],["Prompts","Método"],["Calidad","Comprobación"],["Procesos","Supervisión"]],
  "open":"Abrir itinerario",
  "focus_title":"La IA acelera el trabajo. La responsabilidad sigue siendo tuya",
  "focus_intro":"Profundiza con itinerarios para docentes y profesionales.",
  "teacher":"Lleva la IA al aula sin perder el control",
  "teacher_text":"Diseña actividades, verifica materiales y mantén la responsabilidad educativa en manos humanas.",
  "teacher_note":"El curso completo AI Teaching Lab está disponible actualmente en italiano",
  "teacher_cta":"Descubre AI Teaching Lab en italiano",
  "professional":"Cuando un error de IA tiene consecuencias",
  "professional_text":"Datos, seguridad y control humano: diseña procesos que puedas supervisar.",
  "professional_cta":"Aprende a construir con seguridad",
  "challenge_eyebrow":"EL PENSAMIENTO CRÍTICO SE ENTRENA",
  "challenge":"¿Sabes distinguir una intuición de una prueba?",
  "challenge_text":"Pon a prueba tus certezas. No hace falta saber todas las respuestas, sino saber qué comprobar.",
  "challenge_cta":"Haz la prueba de pensamiento crítico",
  "closing":"Un proyecto independiente basado en fuentes",
  "closing_text":"MANZO AI está coordinado por Marcelo Javier Fernandez Caballero bajo la marca MARCELUS AI LAB. Laboratorio educativo independiente, con fuentes trazables, acceso libre y sin certificación acreditada.",
  "about":"Quiénes somos",
  "extra":"Más itinerarios disponibles",
  "extra_lead":"Estos cursos publicados siguen disponibles en la Academia.",
  "note":"Recursos formativos abiertos · Sin certificación acreditada",
 },
}

CARD=re.compile(r'<article\b(?=[^>]*data-ma-course-card=["\']1["\'])[^>]*>.*?</article\s*>',re.I|re.S)
ENTRY={
 "it": {
  "facts": ["20 min stimati per iniziare","Zero prerequisiti tecnici","Subito aperta, senza iscrizione"],
  "factsLabel": "La tua prima lezione",
  "demoKicker": "PROVA SUBITO · 15 SECONDI (STIMA)",
  "demoTitle": "Riesci a trovare l’errore nascosto in questa risposta IA?",
  "demoLead": "Confronta l’avviso con la sintesi proposta. Puoi provare subito, senza lasciare questa pagina.",
  "sourceLabel": "Fonte originale (avviso)",
  "source": "Il laboratorio inizia sabato alle 10. La sede verrà comunicata.",
  "responseLabel": "Riassunto dell’IA (simulato)",
  "response": "Il laboratorio si terrà sabato alle 10, nella sala A.",
  "reveal": "Verifica la tua risposta ↓",
  "feedback": "La sala A non compare nella fonte: l’IA ha aggiunto un luogo non documentato. Giorno e orario sono indicati; la sede resta da verificare.",
  "transfer": "Regola n. 1 del metodo: un tono sicuro non è una prova. Controlla sempre ciò che il testo originale non dice."
 },
 "en": {
  "facts": ["Estimated 20 min to start","No technical prerequisites","Open now, no registration"],
  "factsLabel": "Your first lesson",
  "demoKicker": "TRY NOW · 15 SECONDS (ESTIMATE)",
  "demoTitle": "Can you find the hidden error in this AI answer?",
  "demoLead": "Compare the notice with the proposed summary. Try it now without leaving this page.",
  "sourceLabel": "Original source (notice)",
  "source": "The workshop starts on Saturday at 10. The venue will be announced.",
  "responseLabel": "AI summary (simulated)",
  "response": "The workshop will take place on Saturday at 10, in room A.",
  "reveal": "Check your answer ↓",
  "feedback": "Room A does not appear in the source: the AI added an undocumented location. The day and time are given; the venue still needs checking.",
  "transfer": "Rule 1 of the method: confident wording is not evidence. Always check what the original text does not say."
 },
 "es": {
  "facts": ["20 min estimados para empezar","Sin requisitos técnicos previos","Acceso inmediato, sin inscripción"],
  "factsLabel": "Tu primera lección",
  "demoKicker": "PRUEBA AHORA · 15 SEGUNDOS (ESTIMACIÓN)",
  "demoTitle": "¿Puedes detectar el error oculto en esta respuesta de IA?",
  "demoLead": "Compara el aviso con el resumen propuesto. Puedes probarlo sin salir de esta página.",
  "sourceLabel": "Fuente original (aviso)",
  "source": "El taller empieza el sábado a las 10. El lugar se comunicará más adelante.",
  "responseLabel": "Resumen de IA (simulado)",
  "response": "El taller tendrá lugar el sábado a las 10, en la sala A.",
  "reveal": "Comprueba tu respuesta ↓",
  "feedback": "La sala A no aparece en la fuente: la IA añadió un lugar no documentado. Se indican día y hora; falta comprobar la sede.",
  "transfer": "Regla 1 del método: un tono seguro no es una prueba. Comprueba siempre lo que el texto original no dice."
 }
}

EXTENDED=re.compile(r'<article\b(?=[^>]*data-ma-home-course=["\'][^"\']+["\'])[^>]*>.*?</article\s*>',re.I|re.S)
ANCHOR=re.compile(r'<a\b[^>]*href=["\']([^"\']+)["\']',re.I)
HEADING=re.compile(r'<h3\b[^>]*>(.*?)</h3>',re.I|re.S)
MAIN=re.compile(r'<main\b[^>]*id=["\']content["\'][^>]*>',re.I|re.S)
END_MAIN=re.compile(r'</main\s*>',re.I|re.S)
END_HEAD=re.compile(r'</head\s*>',re.I)
SECTION_CHALLENGE=re.compile(r'<section\b[^>]*class=["\'][^"\']*\bchallenge-home\b[^"\']*["\'][^>]*>.*?</section\s*>',re.I|re.S)
BODY_LOCALE=re.compile(r'<html\b[^>]*lang=["\']([^"\']+)["\']',re.I)
SECTION_TAG='<section data-ma-v2-section='
COLORS=["blue","midnight","teal","amber","violet","rose"]
ICONS=[
'<path d="M12 28h17m8 0h13M31 9v12m0 14v11"/><circle cx="31" cy="28" r="9"/><circle cx="31" cy="28" r="2" fill="currentColor" stroke="none"/>',
'<path d="m23 16-11 13 11 13m17-26 11 13-11 13M36 10l-10 39"/><path d="m37 50 5 5 9-10"/>',
'<circle cx="31" cy="31" r="19"/><circle cx="31" cy="31" r="7"/><path d="M31 12v12m0 14v12M12 31h12m14 0h12"/>',
'<path d="M14 18h28M14 30h22M14 42h34"/><path d="m39 11 10 10-10 10"/>',
'<circle cx="31" cy="31" r="21"/><circle cx="31" cy="31" r="12"/><path d="m23 31 6 6 13-14"/>',
'<rect x="10" y="12" width="16" height="16" rx="3"/><rect x="38" y="34" width="16" height="16" rx="3"/><path d="M26 20h18v14m-5-6 5 6 6-6M38 42H22V28"/>'
]

def e(s):return escape(str(s),quote=True)
def strip(s):return unescape(re.sub(r'<[^>]+>','',s)).strip()
def link(loc,sub):return BASE+loc+'/'+sub.strip('/')+'/'
def file_for(site,href):
 href=urlsplit(href).path
 if not href.startswith(BASE) or not href.endswith('/'):
  raise RuntimeError("Invalid local route "+href)
 page=site/href[len(BASE):]/"index.html"
 if not page.is_file():raise RuntimeError("Unpublished target "+href)
 return page

def academy_path(loc):return link(loc,ACADEMY[loc])
def academy_card_markup(site,loc):
 """Use exactly the six approved Academy card components from the generated catalog.

 No alternate HTML, duplicated metadata, static mockups or cloned interaction CSS.
 The existing Academy stylesheet remains the single visual source of truth.
 """
 academy=file_for(site,academy_path(loc)).read_text(encoding="utf-8")
 cards=CARD.findall(academy)
 if 'data-ma-unified-catalog="v1"' in academy:
  by_id={re.search(r'data-ma-resource-id="([^"]+)"',card).group(1):card for card in cards}
  cards=[by_id[key] for key in home_showcase_ids(inventory(loc))]
 if len(cards)!=6:raise RuntimeError(f"{loc}: expected six Academy components; got {len(cards)}")
 seen=set()
 for index,raw in enumerate(cards,1):
  links=ANCHOR.findall(raw)
  titles=HEADING.findall(raw)
  if len(links)!=1 or len(titles)!=1:
   raise RuntimeError(f"{loc}: card {index} must contain one real link and heading")
  href=unescape(links[0])
  if not href.startswith(BASE+loc+"/"):
   raise RuntimeError(f"{loc}: card links to another language: {href}")
  file_for(site,href)
  if href in seen:raise RuntimeError(f"{loc}: duplicate Academy destination {href}")
  if not strip(titles[0]):raise RuntimeError(f"{loc}: blank Academy title {index}")
  seen.add(href)
 return cards

def target_cards(site,loc):
 result=[]
 for raw in academy_card_markup(site,loc):
  result.append((unescape(ANCHOR.search(raw).group(1)),
                 strip(HEADING.search(raw).group(1))))
 return result

def extra_cards(site,loc,home):
 cards=EXTENDED.findall(home)
 if len(cards)!=7:
  raise RuntimeError(f"{loc}: expected 7 previously published new course cards; got {len(cards)}")
 result=[]
 for raw in cards:
  href=ANCHOR.search(raw);heading=HEADING.search(raw)
  if not href or not heading:raise RuntimeError(f"{loc}: incomplete added course card")
  destination=unescape(href.group(1))
  file_for(site,destination)
  result.append((destination,strip(heading.group(1))))
 if len({x[0] for x in result})!=7:
  raise RuntimeError(f"{loc}: duplicates among newly published course cards")
 return result

def challenge(site,loc,home):
 # The original challenge-home section contains the actual published destination.
 m=SECTION_CHALLENGE.search(home)
 if not m:raise RuntimeError("Original challenge banner missing: "+loc)
 hrefs=[unescape(h) for h in ANCHOR.findall(m.group())]
 candidates=[h for h in hrefs if h.startswith(BASE) and h.endswith('/') and (site/h[len(BASE):]/'index.html').is_file()]
 if not candidates:raise RuntimeError("Challenge link has no published target "+loc)
 return candidates[0]

def icon(i):
 return (f'<svg aria-hidden="true" viewBox="0 0 64 64" fill="none" stroke="currentColor" '
         f'stroke-width="2.9" stroke-linecap="round" stroke-linejoin="round">{ICONS[i]}</svg>')

def magic_box(loc):
 """Cognitive Flow: one original SVG, with three localized learning stages.
 Keep the established JS hooks and pause/reduced-motion behaviour.
 """
 d=PAGES[loc]
 scene='''<svg class="ma-cf-flow-svg" data-ma-cognitive-flow="v1" viewBox="0 0 640 500" aria-hidden="true" focusable="false">
 <defs>
   <linearGradient id="ma-cf-glass" x1="0%" y1="100%" x2="95%" y2="0%">
     <stop offset="0" stop-color="#b6d2f3" stop-opacity=".24"/>
     <stop offset=".25" stop-color="#eaffff" stop-opacity=".85"/>
     <stop offset=".48" stop-color="#739ed9" stop-opacity=".65"/>
     <stop offset=".71" stop-color="#c1f3fc" stop-opacity=".84"/>
     <stop offset="1" stop-color="#315fba" stop-opacity=".30"/>
   </linearGradient>
   <linearGradient id="ma-cf-edge" x1="0%" y1="100%" x2="100%" y2="0%">
     <stop offset="0" stop-color="#3b67b0" stop-opacity=".30"/>
     <stop offset=".42" stop-color="#0a58ff" stop-opacity=".68"/>
     <stop offset=".7" stop-color="#6ce8ed" stop-opacity=".9"/>
     <stop offset="1" stop-color="#d8f6ff" stop-opacity=".24"/>
   </linearGradient>
   <radialGradient id="ma-cf-halo"><stop offset="0" stop-color="#7cdeed" stop-opacity=".45"/><stop offset="1" stop-color="#dceeff" stop-opacity="0"/></radialGradient>
 </defs>
 <ellipse cx="355" cy="248" rx="290" ry="235" fill="url(#ma-cf-halo)"/>
 <g fill="none" stroke-linecap="round" stroke-linejoin="round">
   <path d="M-25 440 C105 465 134 294 248 306 S441 400 470 250 S435 105 622 -15" stroke="#7194c6" stroke-width="76" opacity=".14"/>
   <path d="M-25 440 C105 465 134 294 248 306 S441 400 470 250 S435 105 622 -15" stroke="url(#ma-cf-glass)" stroke-width="66"/>
   <path d="M-25 440 C105 465 134 294 248 306 S441 400 470 250 S435 105 622 -15" stroke="#f6ffff" stroke-width="47" opacity=".46"/>
   <path d="M-25 440 C105 465 134 294 248 306 S441 400 470 250 S435 105 622 -15" stroke="url(#ma-cf-edge)" stroke-width="4" opacity=".65"/>
   <path d="M25 500 C-5 352 217 407 275 270 S237 70 424 125 S551 75 670 8" stroke="#89a5d7" stroke-width="70" opacity=".18"/>
   <path d="M25 500 C-5 352 217 407 275 270 S237 70 424 125 S551 75 670 8" stroke="url(#ma-cf-glass)" stroke-width="61"/>
   <path d="M25 500 C-5 352 217 407 275 270 S237 70 424 125 S551 75 670 8" stroke="#f3ffff" stroke-width="38" opacity=".55"/>
   <path d="M25 500 C-5 352 217 407 275 270 S237 70 424 125 S551 75 670 8" stroke="url(#ma-cf-edge)" stroke-width="3"/>
   <path d="M90 416 C196 472 201 235 354 225 S514 298 544 151 S507 52 570 -20" stroke="#e9fdff" stroke-width="24" opacity=".9"/>
   <path d="M90 416 C196 472 201 235 354 225 S514 298 544 151 S507 52 570 -20" stroke="url(#ma-cf-edge)" stroke-width="2.5"/>
   <path class="ma-cf-signal" d="M25 500 C-5 352 217 407 275 270 S237 70 424 125 S551 75 670 8" stroke="#fff" stroke-width="5" stroke-dasharray="14 86"/>
   <path d="M128 320 C156 250 210 230 275 270 M354 225 C400 200 440 201 470 250 M424 125 Q482 94 544 151" stroke="#458bcc" stroke-width="1.6" opacity=".65"/>
 </g>
 <g fill="#eaffff" stroke="#1473a9" stroke-width="1.6">
   <circle data-ma-cf-node="1" cx="128" cy="320" r="7"/>
   <circle data-ma-cf-node="2" cx="354" cy="225" r="7"/>
   <circle data-ma-cf-node="3" cx="544" cy="151" r="7"/>
 </g>
 </svg>'''
 return ('<figure class="ma-v2-magic ma-cf-figure" aria-label="'+e(d['magic_alt'])+'">'
         '<div class="ma-v2-magic-stage ma-cf-stage">'+scene+'</div>'
         '<ol class="ma-v2-magic-steps ma-cf-steps">'+''.join('<li><span data-ma-cf-step="'+str(i)+'">'+e(t)+'</span></li>' for i,t in enumerate(d['magic_steps'],1))+'</ol>'
         '<figcaption>'+e(d['magic_note'])+'</figcaption>'
         '<button type="button" hidden class="ma-v2-motion-toggle" data-ma-v2-motion-control '
         'aria-pressed="false" aria-label="'+e(d['pause'])+'" '
         'data-pause="'+e(d['pause'])+'" data-play="'+e(d['play'])+'" '
         'data-pause-short="'+e(d['pause_short'])+'" data-play-short="'+e(d['play_short'])+'">'
         +e(d['pause_short'])+'</button></figure>')

HOME_GOALS={
 "it": [
  [
   "Parto da zero",
   "Capire l’IA e costruire le basi",
   "Cinque lezioni in ordine: IA, modelli, prompt, verifica e workflow",
   "Parti dalla Lezione 01"
  ],
  [
   "Voglio applicarla",
   "Leggere e verificare documenti senza farsi ingannare",
   "Confronta tre documenti, trova gli errori e prepara una sintesi con le prove",
   "Apri il laboratorio documenti"
  ],
  [
   "Voglio un metodo riutilizzabile",
   "Passare dai prompt alle skill riutilizzabili",
   "Costruisci SKILL.md con procedura e test di accettazione: il metodo prima dello strumento.",
   "Costruisci la tua prima Skill"
  ]
 ],
 "en": [
  [
   "I am starting out",
   "Understand AI and build foundations",
   "Five lessons in order: AI, models, prompts, verification and workflows",
   "Start Lesson 01"
  ],
  [
   "I want to apply it",
   "Read and verify documents without being misled",
   "Compare three documents, find errors and prepare an evidence-based summary",
   "Open the document lab"
  ],
  [
   "I want a reusable method",
   "Move from prompts to reusable skills",
   "Build SKILL.md with a procedure and acceptance tests: method before tools.",
   "Build your first skill"
  ]
 ],
 "es": [
  [
   "Empiezo desde cero",
   "Comprender la IA y construir las bases",
   "Cinco lecciones en orden: IA, modelos, prompts, verificación y flujos de trabajo",
   "Empieza la Lección 01"
  ],
  [
   "Quiero aplicarla",
   "Leer y verificar documentos sin dejarte engañar",
   "Compara tres documentos, encuentra errores y prepara una síntesis con pruebas",
   "Abre el laboratorio de documentos"
  ],
  [
   "Quiero un método reutilizable",
   "Pasar de prompts a skills reutilizables",
   "Construye SKILL.md con procedimiento y pruebas de aceptación: el método antes de la herramienta.",
   "Crea tu primera skill"
  ]
 ]
}

def goal_cards(loc):
 """Render the three Home entry points with the Academy's actual component."""
 spec=importlib.util.spec_from_file_location('home_academy_cards',ROOT/'publish-academy-catalog.py')
 catalog=importlib.util.module_from_spec(spec);spec.loader.exec_module(catalog)
 rows=inventory(loc);by_id={row['id']:row for row in rows}
 t=dict(json.loads((ROOT.parent/'product/learning-experience/catalog-ui.json').read_text(encoding='utf-8'))[loc],locale=loc)
 guided={'it':('Percorso guidato','5 lezioni'),'en':('Guided path','5 lessons'),'es':('Itinerario guiado','5 lecciones')}[loc]
 cards=[]
 for i,(key,copy,tone) in enumerate(zip(('intro','document-literacy','skill-workshop'),HOME_GOALS[loc],('teal','blue','violet')),1):
  _label,title,body,action=copy
  presentation=dict(title=title,description=body,tone=tone,cta=action)
  if key=='intro':presentation.update(kind=guided[0],facts=[t['levels']['base'],guided[1]])
  card=catalog.render_card(by_id[key],rows,t,presentation=presentation)
  card=card.replace('<article',f'<article data-ma-home-goal="{i}"',1)
  if key=='intro':
   card=card.replace('href="'+BASE+by_id[key]['route']+'/"','href="'+e(foundational_route(loc))+'"',1)
  cards.append(card)
 return cards

def first_trial(loc):
 d=ENTRY[loc]
 return ('<div class="ma-v5-example" id="ma-home-example">'
  '<div class="ma-v5-example-head"><p class="ma-v5-example-kicker">'+e(d['demoKicker'])+'</p>'
  '<h3>'+e(d['demoTitle'])+'</h3><p>'+e(d['demoLead'])+'</p></div>'
  '<div class="ma-v5-example-columns"><div><h4>'+e(d['sourceLabel'])+'</h4><p>'+e(d['source'])+'</p></div>'
  '<div><h4>'+e(d['responseLabel'])+'</h4><p>'+e(d['response'])+'</p></div></div>'
  '<details class="ma-v5-reasoning"><summary>'+e(d['reveal'])+'</summary><p>'+e(d['feedback'])+'</p>'
  '<p class="ma-v5-transfer">'+e(d['transfer'])+'</p></details></div>')

def render(loc,cards,brain,academy_cards):
 d=PAGES[loc]
 # Editorial invariant: no terminal full stop in any heading.
 # Interior full stops delimit the three intended imperative clauses.
 if d["h1"].rstrip().endswith("."):
  raise RuntimeError("Terminal dot forbidden in Home H1 "+loc)
 if d["title"].split("|",1)[0].rstrip().endswith("."):
  raise RuntimeError("Terminal dot forbidden in Home SEO title "+loc)
 hero=(
 '<section data-ma-v2-section="hero" class="ma-v2-hero ma-v4-hero" aria-labelledby="ma-v2-heading">'
 '<div class="ma-v2-hero-copy"><p class="ma-v2-kicker">'+e(d["eyebrow"])+'</p>'
 '<h1 id="ma-v2-heading">'+e(d["h1"])+'</h1>'
 '<p class="ma-v2-lead">'+e(d["lead"])+'</p>'
 '<ul class="ma-v5-entry-facts" aria-label="'+e(ENTRY[loc]['factsLabel'])+'">'+''.join('<li>'+e(x)+'</li>' for x in ENTRY[loc]['facts'])+'</ul>'
 '<div class="ma-v2-actions">'
 '<a class="ma-v2-primary" href="'+e(foundational_route(loc))+'">'+e(d["primary"])+' <span aria-hidden="true">↗</span></a>'
 '<a class="ma-v2-secondary" href="'+e(academy_path(loc))+'">'+e(d["secondary"])+' <span aria-hidden="true">↗</span></a>'
 '</div></div>'+magic_box(loc)+'</section>'
 )
 # Transfer the native Academy HTML verbatim; add only a stable test marker
 # to each source <article>. The same markup and CSS power both locations.
 cards_html=[]
 for i,source in enumerate(academy_cards,1):
  if not re.match(r'<article\b',source,re.I):
   raise RuntimeError("Academy source card is not an article")
  cards_html.append(re.sub(r'<article\b',
      '<article data-ma-v2-card="'+str(i)+'"',source,count=1,flags=re.I))
 routes=''.join(goal_cards(loc))
 featured=(
 '<section data-ma-v2-section="courses" class="ma-v2-courses" aria-labelledby="ma-v2-courses-title">'
 '<div class="ma-v2-section-head"><span class="ma-v2-section-id">01 / ACADEMY</span>'
 '<h2 id="ma-v2-courses-title">'+e(d["featured"])+'</h2><p>'+e(d["featured_lead"])+'</p></div>'
 +first_trial(loc)+
 '<div class="ma-course-grid ma-v4-goal-grid">'+routes+'</div>'
 '<details class="ma-v4-selection"><summary>'+e(d['selection'])+'</summary><div class="ma-course-grid ma-v2-native-grid">'+''.join(cards_html)+'</div></details>'
 '<a class="ma-v2-academy-link" href="'+e(academy_path(loc))+'">'+e(d["academy"])+' <span aria-hidden="true">↗</span></a></section>'
 )
 teacher=link('it',TEACHING_IT.split('it/',1)[1])
 professional=BASE+PROF[loc]+'/'
 filepaths=[(teacher,"Teaching Lab"),(professional,"Professional safety")]
 focus=(
 '<section data-ma-v2-section="audiences" class="ma-v2-focus" aria-labelledby="ma-v2-focus-title">'
 '<div class="ma-v2-section-head"><span class="ma-v2-section-id">02 / MANZO AI</span>'
 '<h2 id="ma-v2-focus-title">'+e(d["focus_title"])+'</h2><p>'+e(d["focus_intro"])+'</p></div>'
 '<div class="ma-v2-focus-grid">'
 '<a class="ma-v2-focus-card ma-v2-focus-teacher" href="'+e(teacher)+'">'
 '<span class="ma-v2-focus-label">'+e({'it':'PER DOCENTI E FORMATORI','en':'FOR TEACHERS AND TRAINERS','es':'PARA DOCENTES Y FORMADORES'}[loc])+'</span><h3>'+e(d["teacher"])+'</h3>'
 '<p>'+e(d["teacher_text"])+'</p>'
 '<small>'+e(d["teacher_note"])+'</small>'
 '<strong>'+e(d["teacher_cta"])+' <span aria-hidden="true">↗</span></strong></a>'
 '<a class="ma-v2-focus-card ma-v2-focus-pro" href="'+e(professional)+'">'
 '<span class="ma-v2-focus-label">'+e({'it':'PER TEAM E DECISION MAKER','en':'FOR TEAMS AND DECISION MAKERS','es':'PARA EQUIPOS Y RESPONSABLES'}[loc])+'</span><h3>'+e(d["professional"])+'</h3>'
 '<p>'+e(d["professional_text"])+'</p>'
 '<strong>'+e(d["professional_cta"])+' <span aria-hidden="true">↗</span></strong></a>'
 '</div></section>'
 )
 challenge_section=(
 '<section data-ma-v2-section="challenge" class="ma-v2-challenge" aria-labelledby="ma-v2-challenge-title">'
 '<div><span class="ma-v2-section-id">'+e(d["challenge_eyebrow"])+'</span>'
 '<h2 id="ma-v2-challenge-title">'+e(d["challenge"])+'</h2>'
 '<p>'+e(d["challenge_text"])+'</p></div>'
 '<a href="'+e(brain)+'">'+e(d["challenge_cta"])+' <span aria-hidden="true">↗</span></a></section>'
 )
 closing=(
 '<section data-ma-v2-section="closing" class="ma-v2-closing" aria-labelledby="ma-v2-closing-title">'
 '<div><h2 id="ma-v2-closing-title">'+e(d["closing"])+'</h2>'
 '<p>'+e(d["closing_text"])+'</p></div>'
 '<div class="ma-v2-closing-links">'
 '<a href="'+e(link(loc,ABOUT[loc]))+'">'+e(d["about"])+' ↗</a>'
 '<a href="'+e(academy_path(loc))+'">'+e(d["academy"])+' ↗</a></div></section>'
 )
 return hero+featured+focus+challenge_section+closing

def add_academy_index(site,loc,extras,css_hash):
 target=file_for(site,academy_path(loc))
 html=target.read_text(encoding="utf-8")
 if 'data-ma-v2-academy="preview"' in html:
  raise RuntimeError("Repeated Academy augmentation "+loc)
 m=list(END_MAIN.finditer(html))
 if len(m)!=1:raise RuntimeError("Academy must have one main closing tag "+loc)
 d=PAGES[loc]
 markup=(
 '<section class="ma-v2-academy-index" data-ma-v2-academy="preview" '
 'aria-labelledby="ma-v2-extra-title-'+loc+'">'
 '<div class="ma-v2-academy-intro"><h2 id="ma-v2-extra-title-'+loc+'">'+e(d["extra"])+'</h2>'
 '<p>'+e(d["extra_lead"])+'</p></div>'
 '<div class="ma-v2-extra-grid">'
 +''.join('<a href="'+e(h)+'" class="ma-v2-extra-link">'
          '<span>'+e(name)+'</span><span aria-hidden="true">↗</span></a>' for h,name in extras)
 +'</div></section>'
 )
 pos=m[0].start()
 if html.count('</head>')!=1:raise RuntimeError("Academy missing unique head close "+loc)
 html=html.replace('</head>',f'<link rel="stylesheet" data-ma-v2-academy-style="preview" href="{BASE}assets/{CSS.name}?v={css_hash}"></head>',1)
 target.write_text(html.replace('</main>',markup+'</main>',1),encoding="utf-8")

def patch_meta(html,d):
 title=re.compile(r'(<title\b[^>]*>).*?(</title>)',re.I|re.S)
 if len(title.findall(html))!=1:raise RuntimeError("Page title not unique")
 html=title.sub(lambda m:m.group(1)+e(d["title"])+m.group(2),html,count=1)
 # Attribute-order independent match for named meta tags.
 for attribute,value in (("name","description"),("property","og:title"),("property","og:description"),
                         ("name","twitter:title"),("name","twitter:description")):
  pattern=re.compile(r'<meta\b(?=[^>]*\b'+attribute+r'=["\']'+re.escape(value)+r'["\'])[^>]*>',re.I)
  def change(m):
   text=m.group(0)
   replacement=d["desc"] if "description" in value else d["title"]
   if re.search(r'\bcontent=["\'][^"\']*["\']',text,re.I):
    return re.sub(r'\bcontent=["\'][^"\']*["\']','content="'+e(replacement)+'"',text,count=1,flags=re.I)
   return text[:-1]+' content="'+e(replacement)+'">'
  html=pattern.sub(change,html,count=1)
 return html

def publish(site,verify=False):
 if not CSS.is_file() or not JS.is_file():raise RuntimeError("Missing Home magic sources")
 css_hash=hashlib.sha256(CSS.read_bytes()).hexdigest()[:12]
 js_hash=hashlib.sha256(JS.read_bytes()).hexdigest()[:12]
 for locale in LOCALES:
  path=site/locale/"index.html"
  if not path.is_file():raise RuntimeError("Home absent "+locale)
  html=path.read_text(encoding="utf-8")
  if verify:
   if html.count(MARKER)!=1:raise RuntimeError("Missing preview marker "+locale)
   if html.count(SECTION_TAG)!=5:raise RuntimeError("Five-section contract changed "+locale)
   if html.count('class="ma-v5-entry-facts"')!=1 or html.count('id="ma-home-example"')!=1:raise RuntimeError('Missing Home first-step guidance '+locale)
   if not all(e(x) in html for x in ENTRY[locale]['facts']+[ENTRY[locale]['feedback']]):raise RuntimeError('Incomplete entry guidance '+locale)
   lesson=file_for(site,foundational_route(locale)).read_text(encoding='utf-8')
   metadata=re.search(r'<span class="tag">(.*?)</span>',lesson,re.S)
   if not metadata or not re.search(r'\b20\b',strip(metadata.group(1))):raise RuntimeError('Home estimate differs from first-lesson metadata '+locale)

   if len(re.findall(r'<h1\b',html,re.I))!=1:raise RuntimeError("Home H1 count changed "+locale)
   actual_h1=re.search(r'<h1\b[^>]*>(.*?)</h1>',html,re.I|re.S)
   if actual_h1 is None or strip(actual_h1.group(1))!=PAGES[locale]["h1"]:
    raise RuntimeError("Home H1 text does not match the approved headline "+locale)
   if strip(actual_h1.group(1)).rstrip().endswith("."):
    raise RuntimeError("Home heading terminates with a forbidden full stop "+locale)
   if PAGES[locale]["title"] not in unescape(html):
    raise RuntimeError("Home SEO title not synchronized with approved punctuation "+locale)
   if len(re.findall(r'data-ma-v2-card="[1-6]"',html))!=6:raise RuntimeError("Six featured cards missing "+locale)
   # Confirm the Home contains the actual Academy component, not the retired mock.
   home_articles=[card for card in CARD.findall(html) if 'data-ma-v2-card=' in card]
   original_articles=academy_card_markup(site,locale)
   if len(home_articles)!=6 or any('class="ma-v2-course' in card for card in home_articles):
    raise RuntimeError("Home did not use six native Academy components "+locale)
   for i,(home_card,academy_card) in enumerate(zip(home_articles,original_articles),1):
    expected=re.sub(r'<article\b',
     '<article data-ma-v2-card="'+str(i)+'"',academy_card,count=1,flags=re.I)
    if home_card!=expected:
     raise RuntimeError(f"{locale}: Home Academy card {i} markup diverges from source")
   if html.count('ma-course-grid ma-v2-native-grid')!=1:
    raise RuntimeError("Native Academy card grid is missing "+locale)
   actual_goals=[card for card in CARD.findall(html) if 'data-ma-home-goal=' in card]
   if actual_goals!=goal_cards(locale):
    raise RuntimeError("Home entry points must use the shared Academy card component "+locale)
   if f'{BASE}assets/learning-experience/guide.css' not in html:
    raise RuntimeError("Native Academy styling absent from Home "+locale)
   # Cognitive Flow supersedes the approved box metaphor; protect the new visual
   # and its pedagogical/accessibility contract instead of bypassing the gate.
   if html.count('data-ma-cognitive-flow="v1"')!=1:
    raise RuntimeError("Missing or duplicated Cognitive Flow artwork "+locale)
   if 'viewBox="0 0 640 500" aria-hidden="true" focusable="false"' not in html:
    raise RuntimeError("Decorative artwork accessibility contract lost "+locale)
   for step,label in enumerate(PAGES[locale]['magic_steps'],1):
    if html.count('data-ma-cf-node="'+str(step)+'"')!=1 or html.count('data-ma-cf-step="'+str(step)+'">'+e(label)+'</span>')!=1:
     raise RuntimeError("Missing localized Cognitive Flow stage "+locale)
   if html.count('data-ma-v2-motion-control')!=1 or 'aria-pressed="false"' not in html:
    raise RuntimeError("Cognitive Flow pause control missing "+locale)
   for file in (CSS.name,JS.name):
    if file not in html:raise RuntimeError("Asset not linked "+locale+" "+file)
   ai=file_for(site,academy_path(locale)).read_text(encoding="utf-8")
   if 'data-ma-unified-catalog="v1"' not in ai and (ai.count('data-ma-v2-academy="preview"')!=1 or ai.count('class="ma-v2-extra-link"')!=7):
    raise RuntimeError("Seven added courses not discoverable in Academy "+locale)
   for target in re.findall(r'<a\b[^>]*href=["\']([^"\']+)["\']',html,re.I):
    if target.startswith(BASE):
     file_for(site,unescape(target))
   continue
  if MARKER in html:raise RuntimeError("Home magic overlay already exists "+locale)
  canonical=target_cards(site,locale)
  # The Academy card CSS must be shared, not recreated with Home-only effects.
  if not (site/"assets/learning-experience/guide.css").is_file():
   raise RuntimeError("Approved Academy stylesheet not staged "+locale)
  extended=extra_cards(site,locale,html)
  if {href for href,_ in canonical}&{href for href,_ in extended}:
   raise RuntimeError("Duplicate existing Academy and extra course route "+locale)
  brain=challenge(site,locale,html)
  for href in (BASE+PROF[locale]+'/', BASE+TEACHING_IT+'/', link(locale,ABOUT[locale])):
   file_for(site,href)
  opening=MAIN.search(html)
  closings=list(END_MAIN.finditer(html))
  if not opening or len(closings)!=1 or closings[0].start()<opening.end():
   raise RuntimeError("Expected one distinct main wrapper; leave language UI safe")
  before=html[:opening.end()];after=html[closings[0].start():]
  # Topbar/sidebar are before the main tag, the footer is after it.
  if '<aside class="rail" id="rail">' not in before or '<header class="topbar">' not in before:
   raise RuntimeError("Site's sidebar/topbar layout changed; refusing to replace "+locale)
  if '<footer class="site-footer">' not in after:
   raise RuntimeError("The original footer was not preserved "+locale)
  # Preserve legacy header hooks; its redundant strip is hidden by the Home skin.
  original_label='<span class="top-label">Knowledge & Prompt Lab</span>'
  if before.count(original_label)!=1:raise RuntimeError("Unexpected topbar descriptor "+locale)
  before=before.replace(original_label,'<span class="top-label">'+e(PAGES[locale]["lab_label"])+'</span>',1)
  inner=render(locale,canonical,brain,academy_card_markup(site,locale))
  new=before+inner+after
  new=patch_meta(new,PAGES[locale])
  assets=(
   '<link rel="stylesheet" data-ma-home-v2="preview" '
   f'href="{BASE}assets/{CSS.name}?v={css_hash}">'
   '<script defer data-ma-home-v2-script="preview" '
   f'src="{BASE}assets/{JS.name}?v={js_hash}"></script>'
  )
  new,num=END_HEAD.subn(assets+'</head>',new,count=1)
  if num!=1:raise RuntimeError("Missing head close "+locale)
  # Sidebar, language controls and footer remain untouched.
  if '<aside class="rail" id="rail">' not in new or '<footer class="site-footer">' not in new:
   raise RuntimeError("Lost site chrome")
  path.write_text(new,encoding="utf-8")
  add_academy_index(site,locale,extended,css_hash)
 if not verify:
  target=site/"assets"
  target.mkdir(exist_ok=True,parents=True)
  shutil.copyfile(CSS,target/CSS.name)
  shutil.copyfile(JS,target/JS.name)
  publish(site,verify=True)
 else:
  for source in (CSS,JS):
   if (site/"assets"/source.name).read_bytes()!=source.read_bytes():
    raise RuntimeError("Staged asset does not match tested source "+source.name)
  print("PASS Home: IT/EN/ES, first-lesson facts and source-check exercise, five sections, six native Academy cards; Cognitive Flow, language controls and footer preserved.")

if __name__=="__main__":
 parser=argparse.ArgumentParser()
 parser.add_argument("--site",required=True,type=Path)
 parser.add_argument("--verify-only",action="store_true")
 args=parser.parse_args()
 publish(args.site,args.verify_only)

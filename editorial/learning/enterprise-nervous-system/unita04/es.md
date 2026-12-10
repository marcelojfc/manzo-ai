# La empresa como ecosistema inteligente

**MANZO AI · Professional Series · Unidad 4/4 · 5 horas · Edición didáctica 1.0**

La unidad retoma el caso del distribuidor de productos de restauración. El pedido O-001 de 40 cajas, la expedición S-001 de 36 cajas a 18 euros acordados y la factura errónea de 800 euros son el punto de partida. Los nuevos lotes, socios, plazos y valores económicos son simulados. Se supone facturación de cantidades entregadas al precio acordado, sin impuestos. Las rectificaciones de expedición ensayadas en la Unidad 2 son ramas alternativas, no entregas reales adicionales.

**Resultados esperados:** diseñar un contrato informativo con un socio, reconstruir una cadena de custodia, distinguir observaciones de escenarios, elegir controles de resiliencia, evaluar una inversión y defender una decisión de despliegue. Requisitos: Unidades 1–3 o competencias equivalentes. No es necesario programar.

**Recorrido:** seis lecturas de 20 minutos (120 min), laboratorio y proyecto final (150 min), evaluación y discusión (30 min). El dosier final reutiliza evidencias de las unidades anteriores; si faltan, se utiliza el caso guía declarando el límite. Los umbrales son formativos, no certificativos.

## Lectura 1 · La empresa no termina en sus fronteras

A las nueve el restaurante abre su sistema de gestión: la entrega figura como completada. El distribuidor ve un pedido cerrado. El transportista tiene una prueba de entrega de 36 cajas, aunque el restaurante solicitó 40. Cada uno puede contar un hecho verdadero, pero ninguno posee la historia completa. Incluso una organización perfectamente integrada internamente puede generar una representación incompleta cuando depende de otras empresas.

**Formalización técnica.** La cadena de suministro (supply chain) es la red de participantes y actividades que coordina materiales, información y flujos económicos para satisfacer demanda. La cadena de valor (value chain) analiza cómo contribuyen las actividades a crear valor: no equivale simplemente al transporte físico. Ambos modelos se solapan pero responden a preguntas distintas. Una discrepancia de cantidad es un problema de servicio; la falta de producto también puede comprometer el valor que ofrece el restaurante a sus clientes.

Order-to-cash sigue pedido, cumplimiento, facturación y cobro; procure-to-pay sigue solicitud de compra, pedido al proveedor, recepción, factura y pago. Son perspectivas complementarias: para el proveedor es una venta, para el cliente una compra. El identificador O-001 puede no existir en el sistema del transportista. Hay que relacionar pedido, expedición y prueba de entrega, sin suponer idénticos identificadores o ciclos de vida.

**Caso simulado.** El distribuidor reserva 40 cajas, carga 36 y entrega 36. El transportista usa «completado» para la ruta, no para el cumplimiento del pedido. Si el ERP traduce automáticamente ese estado como pedido totalmente servido, genera un error semántico. El evento logístico debe conservar significado original, cantidad y referencia de expedición. El proceso comercial debe conciliar las cuatro cajas pendientes y decidir si las sirve más adelante o las cancela con autorización.

**Método profesional.** Construye un mapa por carriles con cuatro actores: proveedor, distribuidor, transportista y restaurante. Por paso especifica quién produce el dato, quién lo recibe, qué estado cambia y quién puede corregirlo. Distingue propiedad de fuente y derecho de acceso: ser fuente autorizada de su propio escaneo no da al transportista derecho a cambiar precio comercial. Un evento puede ser impugnado; autorizado no significa infalible.

ASCM SCOR Digital Standard [F1] propone una referencia para procesos e indicadores de cadena de suministro. Utilizamos su atención a resultados como fiabilidad y capacidad de respuesta para no evaluar un departamento aisladamente. Un almacén que reduce sus tiempos enviando pedidos incompletos puede mejorar indicador local y empeorar el del cliente. No atribuimos al marco promesa de rendimiento ni presentamos nuestra ficha como benchmark SCOR certificado.

**Vuelta a la práctica.** Define «pedido servido» con criterios observables: cantidad, tiempos, sustituciones autorizadas y documentación. Indica qué evidencia distingue entrega parcial de pedido completo. Sin acuerdo de significado, no automatices transición al estado final.

## Lectura 2 · La confianza entre organizaciones

Un proveedor propone dar acceso a toda su base de datos al distribuidor para que «ya no hagan falta llamadas». Es un atajo: acceso completo puede revelar condiciones negociadas con otros clientes, datos personales e información irrelevante. La integración útil no expone más datos sino los necesarios, con reglas comprensibles para las partes.

**Formalización técnica.** Un data contract explicita esquema, semántica, productor, consumidor, identificadores, versiones, expectativas de calidad, gestión de errores y responsabilidades sobre cambios. Es un acuerdo técnico-operativo; no sustituye necesariamente un contrato jurídico. Antes de imponer esquema, verifica si existe vocabulario común. GS1 EPCIS permite representar e intercambiar eventos de visibilidad entre organizaciones: objetos, momento, posición, contexto y condiciones [F2]. No exige usar el mismo ERP ni prueba por sí solo correspondencia de escaneo y mundo físico.

**Caso simulado.** Las 36 cajas entregadas se asocian al lote L-104. El lote L-105 permanece en depósito. El transportista comunica evento con marca temporal, identidad del evento, referencia S-001, lote, cantidad y unidad de medida. La representación se inspira en dimensiones EPCIS, pero no es serialización conforme al estándar. El distribuidor verifica autorización del socio, referencia conocida y que la cantidad no se haya procesado ya. Si falta lote, no lo inventa a partir del catálogo: suspende vínculo y solicita rectificación trazable.

En actividades alimentarias, el Reglamento (CE) 178/2002, artículo 18, regula trazabilidad en la cadena; entre otras cosas, operadores deben poder identificar quién les suministró y las demás empresas a las que suministraron productos [F3]. Existen obligaciones adicionales y normas sectoriales; no simulamos toda la gestión de una retirada real. La reconstrucción informativa ayuda al responsable a delimitar alcance, pero no autoriza automáticamente retirada o comunicación pública.

**Límite jurídico.** El Data Act (Reglamento UE 2023/2854) se aplica generalmente desde el 12 de septiembre de 2025, con disposiciones y fechas específicas. Regula, entre otros aspectos, acceso y uso de datos de productos conectados y servicios relacionados, con garantías y condiciones [F4]. No es derecho indiscriminado a consultar ERP de socios. Evalúa por intercambio finalidad, base jurídica cuando proceda, secretos comerciales, seguridad, roles y obligaciones contractuales. Para datos personales sigue siendo pertinente RGPD. No deduzcas licitud de mera presencia de API.

**Aplicación profesional.** Redacta contrato mínimo de evento de entrega: event_id, shipment_id, lot_id, quantity, unit, event_time, schema_version, issuer. Indica regla de deduplicación por productor y evento, semántica, procedimiento de rectificación, versión mínima soportada y resultado de dato ausente. Si la cantidad se expresa en cajas, identifica producto y envase. Si cambia el envase de un socio, gestiona explícitamente código de producto o conversión.

**Ejercicio.** Define dos vistas del mismo evento: cliente, limitada a su pedido; operador logístico, con referencias necesarias al transporte. Identifica un campo que no deba transmitirse y justifica. La autorización se aplica antes de mostrar o entregar datos; no se deja a discreción del modelo generativo.

## Lectura 3 · El gemelo digital de la empresa

El director quiere saber qué pasaría si el proveedor principal se retrasara tres días. El cuadro de mando muestra existencias actuales, pero no responde sobre el futuro. Una hoja de cálculo ayuda a construir escenario; un modelo más avanzado puede nutrirse de observaciones de actividad. Ninguna representación es automáticamente una previsión fiable.

**Formalización técnica.** Un digital twin es una representación digital vinculada a entidad o proceso real, mantenida en relación con su estado y diseñada para un propósito. En fabricación, NIST analiza el marco ISO 23247 y las necesidades de verificación, validación y credibilidad [F5–F6]. Un cuadro descriptivo, modelo estático y simulación what-if no son automáticamente gemelos digitales sincronizados. Frecuencia y dirección del intercambio dependen del propósito. El laboratorio usa deliberadamente modelo what-if estático, sin telemetría real ni réplica operativa.

**Caso simulado.** El distribuidor dispone de 72 cajas utilizables, demanda esperada de 24 diarias y proveedor que entrega normalmente en dos días. Cobertura teórica: 72/24 = 3 días. Si el retraso eleva plazo total a cinco días, demanda estimada hasta entrega 120 cajas y faltan 48. Un proveedor alternativo puede entregar 30 tras dos días. Con las mismas hipótesis, déficit restante 18. Se supone consumo uniforme, disponibilidad efectiva, ninguna otra entrada y entrega alternativa antes del agotamiento; no es pronóstico probabilístico.

Las cifras no describen lote L-104 del caso de entrega: es nuevo escenario de abastecimiento sobre existencias agregadas. Mezclar ámbitos produciría falsa precisión. Define horizonte, unidad, granularidad temporal y población. Si demanda real se duplica, las cajas están reservadas o un lote no está disponible, cambia resultado.

**Verificación y validación.** Verificar pregunta si el modelo implementa correctamente reglas definidas. Prueba demanda cero, tiempos nulos, entrega alternativa tardía y valores negativos. Validar pregunta si el modelo es adecuado al fin: compara resultados con pedidos y consumos observados, controla errores y desviaciones y documenta cuándo no utilizarlo. Un modelo matemáticamente correcto puede tener hipótesis operativas inadecuadas. Cuantificar incertidumbre requiere distribuciones o intervalos respaldados por datos; tres escenarios arbitrarios no son intervalos de confianza.

**Vuelta a la práctica.** Calcula déficit con y sin alternativa. Varía demanda y retraso por separado. Si alternativa llega después del horizonte, no cubre demanda anterior. Si llega tras agotamiento de existencias, puede reducir déficit final pero no borrar disrupción ya ocurrida. El simulador conserva distinción mediante estimación del déficit previo a llegada. No permitas que un agente emita pedido real solo por modelo: verifica disponibilidad, coste y autoridad de compra.

## Lectura 4 · Cuando se rompe un eslabón de la cadena

El proveedor más barato recibe todos los pedidos. Mejora precio unitario, pero desaparece alternativa operativa. Una mañana su sistema no responde. El distribuidor no sabe si recibió el pedido, si mercancía está en tránsito o si debe buscar otra fuente. Repetir a ciegas podría generar segunda entrega.

**Formalización técnica.** Resiliencia es capacidad de absorber, adaptarse y recuperarse de interrupción, manteniendo o restableciendo funciones esenciales. Un plan de continuidad define procesos críticos, dependencias, responsabilidades y modos degradados. Recovery Time Objective (RTO) expresa objetivo de tiempo de recuperación; Recovery Point Objective (RPO), pérdida temporal de datos tolerable respecto a recuperación. Son objetivos que probar, no resultados garantizados. Riesgo depende de impacto, exposición, controles e incertidumbre. NIST SP 800-161 Rev. 1 Update 1 [F7] orienta sobre riesgo de ciberseguridad de cadena TIC; no es estándar general de todo riesgo logístico ni ley italiana.

**Caso simulado.** API receptora del proveedor agota tiempo tras POST. Pedido de compra PA-001 podría haberse registrado. Responsable suspende reintentos no idempotentes, comprueba identidad de operación con socio y registra decisión. Si sistema de trazabilidad de transportista no está disponible, puede utilizarse prueba manual autorizada, pero no validar automáticamente entrega no conciliada. Tras recuperación, compara evidencias manuales y digitales y resuelve diferencias sin duplicar efectos.

Continuidad considera dependencia del proveedor IA. Si modelo no disponible, regla determinista debe seguir calculando 36 × 18. Si índice documental está desactualizado, asistente se abstiene de recomendar procedimiento. Si identidad de usuario no verificable, servicio protege acceso. No todas las funciones tienen igual criticidad: consultar manual puede suspenderse mientras logística puede exigir vía alternativa aprobada.

**Decisión profesional.** Construye ficha de dependencia, riesgo, disparador, responsable, acción inmediata, recuperación y evidencia necesaria. Para proveedor alternativo verifica capacidad, calidad, condiciones contractuales, trazabilidad y tiempos; no basta otro teléfono. Para backup verifica restauración, no mensaje «copia completada». Para socio tecnológico considera gestión de accesos, notificación de incidentes, revocación de credenciales y salida del servicio.

**Ejercicio.** Tres incidentes: entrega parcial sin prueba, indisponibilidad de proveedor, alerta de lote. Indica qué bloquear, a quién avisar y qué evidencia requiere reanudación. En trazabilidad alimentaria distingue identificación de productos y clientes afectados de procedimiento jurídico y operativo de retirada/recuperación, que requiere personal competente y verificar obligaciones [F3]. El laboratorio no notifica ni determina idoneidad sanitaria.

## Lectura 5 · Cuánto vale realmente la integración

Un proyecto promete ahorrar diez horas al mes. El director multiplica horas por coste de personal y anuncia ahorro. Pero si salarios no cambian y nadie utiliza tiempo liberado productivamente, dinero no entra automáticamente en caja. Análisis profesional distingue capacidad teórica, beneficio realizado y flujo financiero.

**Formalización técnica.** TCO (Total Cost of Ownership) incluye costes iniciales, licencias, operación, mantenimiento, controles, formación, migración y salida en horizonte definido. ROI simple relaciona beneficio neto y coste total; define indicador antes de comparar. Payback simple mide cuándo flujo acumulado recupera inversión inicial. VAN descuenta flujos futuros y exige justificar tasa y horizonte. Ejercicio usa ROI y payback sin descuento, impuestos, inflación ni valor residual. No es plan financiero real.

**Caso simulado.** Inversión inicial 4.800 euros; costes operativos 200 mensuales; beneficio bruto potencial 800 mensuales, del cual se supone realizable 75%. Beneficio realizado mensual estimado 600 euros, neto operativo 400. A doce meses coste total 7.200, beneficio bruto realizado 7.200, beneficio neto cero, ROI 0% y payback 12 meses. Al realizar 50%, neto mensual 200 y payback 24 meses: ROI a doce meses −33,3%. Si neto mensual nulo o negativo, no hay payback finito en modelo. No confundas beneficio bruto realizado con beneficio neto.

Para estimar capacidad liberada observa volumen, tiempo antes y después y tiempo de control. Ejemplo: 120 operaciones × (5−2) minutos = 360 minutos, seis horas mensuales. Es estimación de capacidad, no reducción de salarios. Si esas seis horas evitan horas extra documentadas, puede atribuirse beneficio de caja medible; no sumes otra vez valor de horas como beneficio distinto. Mide costes evitados, margen incremental y riesgos por separado, sin doble conteo.

**Indicadores de cadena.** De 100 pedidos, 94 puntuales, 96 completos y 91 cumplen ambas condiciones. OTIF didáctico 91/100 = 91%, no media de porcentajes ni su producto salvo hipótesis de independencia no demostrada. Define ventana de puntualidad, cantidad solicitada, pedidos excluidos y fuente de prueba. SCOR [F1] distingue atributos de rendimiento; un indicador aislado no agota fiabilidad. No declaramos benchmark sectorial.

**Decisión.** Compara escenarios bajo, central y alto con misma definición de costes y beneficios. ROI positivo no permite saltar gate de seguridad o legalidad. ROI negativo en primer año puede justificarse por obligaciones o beneficios posteriores si razonamiento explícito. Pregunta qué evidencia permitiría revisar decisión a 30 o 90 días.

## Lectura 6 · De la arquitectura a la transformación

Proyecto digital listo sobre papel. Personal sigue utilizando hoja antigua porque nuevo sistema no maneja caso frecuente: precios acordados por temporada. Forzar adopción sin corregir proceso crea silo nuevo. Transformación triunfa cuando personas trabajan con reglas nuevas y sistemas devuelven resultados verificables.

**Formalización técnica.** Arquitectura AS-IS documenta funcionamiento efectivo, no organigrama ideal. TO-BE describe estado futuro verificable. Architecture Decision Record conserva problema, alternativas, decisión, consecuencias y criterio de revisión. Change management aborda formación, responsabilidades, adopción, excepciones y medición: instalar software es solo parte. Cutover exige criterios de entrada, salida y rollback; funcionamiento paralelo temporal reconcilia datos, no perpetúa verdades competidoras.

**Proyecto final — diseñar empresa que sabe detenerse.** Retoma O-001: identifica precio autorizado (Comercial), expedición (Almacén), entrega (evidencia de transportista) e importe por conciliar (Administración). Introduce contrato de entrega de Lectura 2. Define umbral de frescura justificado e identidad de operaciones; conecta función IA de solo consulta limitada a datos autorizados por rol, con abstención ante fuentes incompletas. Solo tras piloto documentado se valora preparar borradores. Escrituras críticas fuera del alcance del curso. Aprobación refiere versión y acción específicas, y caduca al cambiar precondiciones.

**Secuencia propuesta de adopción:** primeros 30 días, mapea y verifica fuentes y responsabilidades; hasta 60 días, prueba flujo con socio en entorno de ensayo con conciliación y regreso a modalidad anterior; hasta 90 días, evalúa piloto IA de lectura con casos positivos y negativos, sin prometer despliegue. Son horizontes de planificación, no plazos garantizados. Presupuesto, capacidad y dependencias pueden exigir otra secuencia.

**Gates decisionales:** autoridad y calidad del dato, integridad de transiciones, permisos, pruebas de abstención y parada, continuidad y responsabilidad de socios. Vulneración crítica no se compensa con media alta. Sin evidencia, gate no verificado; autodeclaración no es prueba. El simulador permite registrar decisión razonada pero no verifica infraestructura real. Incluso resultado favorable solo permite proponer piloto didáctico, no autorizar producción.

**Entrega final.** Defiende dosier ante colega que asume responsabilidad de riesgo. El colega elige incidente no anunciado, modifica hipótesis económica y solicita fuente de dato. Evalúa si reconstruyes método sin depender de aspecto del cuadro de mando. Si dosier no permite reproducir, especifica evidencias faltantes. Producto final no es lista de programas: es decisión empresarial justificada, verificable y reversible dentro de límites del proceso.

## Laboratorio y proyecto final · Ecosystem Control Room (150 minutos)

| Fase | Minutos | Entrega |
|---|---:|---|
| Mapa AS-IS y fronteras de socios | 25 | Fuentes, actores, identificadores y riesgos |
| Contrato y trazabilidad | 25 | Contrato de datos, resultado de conciliación |
| What-if y continuidad | 25 | Escenarios, déficit, plan de recuperación |
| Business case | 25 | TCO, ROI, OTIF, sensibilidad |
| TO-BE y gates | 35 | Arquitectura, controles, decisión y hoja de ruta |
| Revisión por pares y síntesis | 15 | Dosier y observaciones del revisor |

El laboratorio ofrece caso simulado y campos para registrar decisiones y evidencias. Para trasladarlo a empresa real usa identificadores ficticios o datos autorizados; no cargues secretos o datos personales. La contribución puede guardarse opcionalmente en el navegador y revisarse en el proyecto final; no hace falta exportar archivos. Sin guardado automático.

## Rúbrica del proyecto final (100 puntos)

| Criterio | Peso | Evidencia necesaria |
|---|---:|---|
| Diagnóstico AS-IS y fuentes | 20 | Mapa, propietarios, versiones, fricciones (U1) |
| Integración y contratos | 20 | Evento, permisos de socios, deduplicación, conciliación (U2/U4) |
| IA operativa y control | 20 | Scope, autorizaciones, abstención, parada, pruebas negativas (U3) |
| Resiliencia y trazabilidad | 15 | Escenario, responsables, recuperación y pruebas |
| Evaluación económica | 15 | Hipótesis, cálculos reproducibles y sensibilidad |
| Hoja de ruta y defensa | 10 | Secuencia, responsabilidades, éxito y revisión por pares |

Por criterio revisor asigna 0, 0,5, 0,75 o 1 del peso: ausente; parcial; completo con límites declarados; completo, coherente y reproducible. Umbral formativo propuesto 75/100, al menos mitad del peso en cada criterio y todos los gates críticos documentados y superados para caso didáctico. Cuestionario no sustituye rúbrica. No certificación profesional ni autorización real.

## Glosario

**EPCIS**: estándar GS1 para intercambio de eventos de visibilidad. **Data contract**: acuerdo sobre datos, semántica y responsabilidades. **OTIF**: proporción de pedidos puntuales y completos según definiciones comunes. **RTO**: objetivo de tiempo de recuperación. **RPO**: objetivo de pérdida temporal tolerable de datos. **TCO**: coste total de propiedad en horizonte elegido. **ROI**: retorno respecto a coste según fórmula explicitada. **Digital twin**: representación digital mantenida en relación con entidad real para un propósito. **Cutover**: transición operativa al sistema nuevo. **Rollback**: procedimiento de regreso controlado. **ADR**: registro razonado de decisión arquitectónica.

## Fuentes y límites

- **F1** ASCM, SCOR Digital Standard, Performance: https://scor.ascm.org/performance/introduction — marco sectorial, no benchmark del caso.
- **F2** GS1, EPCIS/CBV Linked Data Model: https://ref.gs1.org/epcis/ — fuente del estándar; ejemplo del curso no certificado conforme.
- **F3** Reglamento (CE) 178/2002, artículos 18–19: https://eur-lex.europa.eu/eli/reg/2002/178/oj/eng — texto original; verifica consolidado y normas sectoriales en una revisión especializada posterior.
- **F4** Reglamento (UE) 2023/2854: https://eur-lex.europa.eu/eli/reg/2023/2854/oj/eng ; Comisión Europea: https://digital-strategy.ec.europa.eu/en/policies/data-act — marco general, no evaluación de aplicabilidad a contrato específico.
- **F5** NIST, Manufacturing Digital Twin Standards: https://www.nist.gov/publications/manufacturing-digital-twin-standards — referencia técnica, no texto ISO completo.
- **F6** NIST, Credibility Consideration for Digital Twins in Manufacturing: https://www.nist.gov/publications/credibility-consideration-digital-twins-manufacturing — verificación/validación; modelo what-if del laboratorio no es gemelo digital real.
- **F7** NIST SP 800-161 Rev. 1 Update 1: https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final — riesgo de ciberseguridad TIC, no obligación jurídica general.

Referencias institucionales localizadas en web el 9 de diciembre de 2026; no se ha examinado íntegramente normativa ni estándares ISO de pago. Casos y cifras son hipótesis didácticas con fórmulas explícitas. Revisión bibliográfica puntual, editorial, jurídica y trilingüe todavía necesaria en una revisión especializada posterior.

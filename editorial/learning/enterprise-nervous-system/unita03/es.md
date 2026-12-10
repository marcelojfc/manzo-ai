# La inteligencia artificial dentro de la empresa

**MANZO AI · El sistema nervioso de la empresa · Unidad 3/4 · Advanced Professional**

Edición didáctica 1.0 · 10 de diciembre de 2026 · 300 minutos: 120 de lectura, 140 de laboratorio y 40 de evaluación. Requisitos: Unidades 1 y 2 o conocimientos equivalentes. No es obligatorio programar. La IA y los controles de la vista previa son simulados: no conectan con modelos, ERP ni datos externos.

## El cometido profesional

Tras establecer quién responde del dato y cómo atraviesa la empresa, podemos diseñar un sistema que interpreta solicitudes, recupera evidencias, propone decisiones y, en condiciones definidas, ejecuta operaciones. Al finalizar distinguirás asistente documental y agente operativo, elegirás RAG o consultas estructuradas, definirás herramientas y autorizaciones, diseñarás pruebas negativas y medirás calidad y coste de un caso de uso. O-001 retoma las 40 cajas pedidas, 36 expedidas y 18 euros acordados: puede prepararse una propuesta de 648 euros solo con fuentes válidas y autorizadas. No se emitirá ningún documento fiscal.

## Lectura 1 · Del chatbot a la inteligencia operativa

*20 minutos · Modelo, aplicación, workflow y agente*

El director pregunta: «¿Qué pedidos corren riesgo de retrasarse?». Un asistente genérico puede explicar cómo detectar retrasos, pero no necesariamente conoce los pedidos. Un copiloto conectado puede leer fechas reales y compararlas. Un agente podría proponer replanificación, pero no debería prometer nuevas entregas sin verificar recursos y facultades delegadas. Son tres niveles distintos de capacidad y responsabilidad.

**Del lenguaje cotidiano al técnico.** Un large language model (LLM) genera o procesa secuencias lingüísticas; la aplicación que lo rodea decide contextos, herramientas y tratamiento del resultado. Una pipeline determinista sigue pasos preestablecidos; un workflow asistido puede usar el modelo en uno o varios pasos; un agente, en el sentido operativo de este curso, puede elegir parte de las acciones siguientes según estado e instrucciones. El límite no es universal: describe autonomía concreta, no una etiqueta comercial. Un cálculo simple no requiere agente. La opción más sencilla que cumple el requisito suele reducir la superficie que probar.

Para facturar no pedimos al modelo que invente el importe. Una función determinista comprueba cantidades, acuerdo aplicable y reglas fiscales pertinentes; el modelo puede explicar evidencias y formular propuesta. La fuente sigue siendo el sistema autorizado. Si faltan datos, abstención o escalado. La confabulación, generación de contenido aparentemente plausible pero no fiable, está entre los riesgos del perfil NIST de IA generativa [S1]. El modelo no es base de datos; la seguridad expresiva no mide certeza factual.

**Vuelta a la empresa.** Diseña tres capacidades: leer estado de O-001; explicar discrepancia entre pedido y expedición; preparar borrador para Administración. Para cada una indica fuente, actor, autorización, efecto y criterio de comprobación. Rechaza una cuarta capacidad indefinida, «resuelve cualquier problema del pedido»: no tiene perímetro evaluable.

**Comprobación razonada.** Un agente puede elegir una función de lectura sin poder modificar la base de datos. Autonomía para seleccionar información no implica autonomía económica o jurídica.

## Lectura 2 · El modelo debe consultar, no recordar

*20 minutos · Retrieval, RAG, datos estructurados y procedencia*

Un cliente pregunta si puede devolver un envase. El asistente cita un procedimiento sustituido hace tres meses. La frase está bien escrita, pero el daño nace del documento incorrecto. Añadir una base documental a un chatbot no resuelve automáticamente el problema: hay que diseñar la recuperación y el criterio de validez.

**Formalización técnica.** Retrieval-Augmented Generation (RAG) combina recuperación de información y generación lingüística; Lewis y colaboradores (2020) constituyen referencia histórica [S2]. En una aplicación documental, los textos pueden dividirse en segmentos (chunks), indexarse mediante representaciones vectoriales o palabras clave y recuperarse con filtros de dominio, vigencia, versión y autorización. La búsqueda híbrida combina enfoques; un reranker reordena candidatos. No confundas similitud semántica con verdad. Un documento pertinente puede estar caducado, no autorizado o ser contradictorio. La pipeline debe permitir rastrear pasaje, identificador y versión realmente consultados.

Para un importe actual o pedido suele ser preferible consulta estructurada o API autorizada a un índice documental actualizado esporádicamente. Limita, valida y parametriza consultas; no entregues credenciales directas al modelo para consultar cualquier tabla. RAG puede incluir fuentes estructuradas, pero distinguimos canales por claridad de diseño. El sistema puede combinar política de devolución (documento), estado de pedido (API) y cálculo del reembolso (regla determinista). El modelo sintetiza sin convertir la síntesis en nueva fuente autorizada.

| Solicitud | Fuente propuesta | Control |
|---|---|---|
| ¿Cuál es la política de devolución? | documento aprobado y vigente | versión, pasaje, público autorizado |
| ¿Cuántas cajas se expidieron? | WMS vía API | ID pedido, actualización, acceso |
| ¿Cuánto facturar? | expedición + acuerdo + motor de reglas | conciliación, precondiciones, aprobación |
| ¿Cuándo se entregará? | planificación autorizada | abstención si faltan datos |

**Del lenguaje técnico al cotidiano.** Una cita es útil si permite comprobar la afirmación, no si acompaña un texto plausible. Distingue pertinencia de recuperación, respaldo de afirmaciones y corrección respecto al mundo real. Una respuesta fiel a un documento obsoleto puede seguir siendo errónea. Ante políticas incompatibles, no elijas la más similar: aplica registro de vigencia o pide al propietario resolver el conflicto.

**Comprobación razonada.** El índice encuentra política v1; la fuente autorizada indica v2 pero no devuelve el texto. El asistente debe abstenerse de una respuesta sustantiva hasta disponer de versión válida. Citar v1 con advertencia no basta si la respuesta generaría compromiso comercial.

## Lectura 3 · Las herramientas convierten palabras en consecuencias

*20 minutos · Tool calling, esquema y límites de confianza*

Que un asistente escriba «he cancelado el pedido» no significa que lo haya cancelado. Si está conectado a una función de cancelación, una frase del modelo puede provocar un efecto real. La transición de texto a operación cambia los riesgos.

**Formalización.** Tool calling permite al modelo proponer invocación con argumentos estructurados. El runtime interpreta solicitud, valida parámetros, comprueba contexto, aplica política y puede llamar al servicio. El resultado retorna a la aplicación; no debería declararse éxito antes de resultado verificable. Un esquema JSON define forma y tipos, no autorización, corrección semántica ni cumplimiento de procedimiento. El servidor comprueba identidad, derecho sobre objeto, precondiciones y reglas de negocio en cada llamada. OWASP describe acceso indebido a objetos y agencia excesiva [S3, S4].

Ejemplo de diseño: `getShipment(orderId)` lee registro; `calculateDraft(orderId, shipmentVersion, agreementVersion)` devuelve propuesta; `submitForReview(draftId)` crea solicitud de aprobación. Ninguna emite factura. Separar lectura, preparación y aplicación limita efectos. Una eventual función de emisión en producción estaría segregada, vinculada al documento aprobado y sometida a controles específicos de facturación. No eludas esta disciplina con herramienta universal de escritura SQL.

El sistema debe gestionar errores e incertidumbre: timeout, registro ausente, versión modificada, credencial caducada, resultado parcial. Un timeout de escritura exige verificar resultado antes de repetir; reintentar sin idempotencia puede duplicar efecto. Reutiliza Unidad 2: clave de operación, estado, recuperación, límite de reintentos y conciliación. Impide que el agente transforme lectura fallida en inferencia sin evidencia.

**Vuelta a la empresa.** Un empleado de almacén puede leer su expedición, no condiciones económicas confidenciales. Un administrativo autorizado puede ver acuerdo; ninguno puede emitir documentos desde el simulador. Autorización del usuario, credencial de servicio y regla operativa deben ser coherentes. Aplica política en servicio: una frase del prompt no es barrera.

**Comprobación razonada.** Una llamada formalmente válida solicita O-002 de otro perímetro. El sistema debe denegarla aunque el modelo crea que es útil. No reveles detalles en el error.

## Lectura 4 · Orquestar significa decidir quién puede decidir

*20 minutos · Estado, autonomía limitada y supervisión*

Un responsable no entrega un almacén completo a un nuevo colaborador diciendo «hazlo lo mejor posible». Le asigna objetivos, procedimientos, límites económicos, accesos y una persona a quien acudir. La orquestación de IA debe traducir estas condiciones en controles observables.

**Formalización técnica.** Una máquina de estados explicita transiciones y guardas: solicitud recibida, identidad verificada, evidencias adquiridas, cálculo validado, propuesta, revisión, eventual ejecución, verificación o error. Define quién activa cada transición, precondiciones y registro del resultado. El orquestador puede imponer timeout, presupuesto máximo de llamadas, parada por repetición o incoherencia. El modelo no debe cambiar su política, elevar privilegios ni eludir bloqueo usando otra herramienta. Un workflow predefinido suele ser más verificable que un agente que planifica libremente.

Una aprobación humana efectiva muestra datos de origen, cambio propuesto, destinatario, consecuencias y alternativa de no actuar; el aprobador necesita competencia, tiempo y facultad de rechazar. Un clic desinformado no basta. Vincula aprobación a versión, contenido y operación: si expedición pasa de 36 a 38 antes de ejecutar, aprobación anterior no autoriza nuevo importe. El artículo 14 del Reglamento de IA regula vigilancia humana de sistemas de alto riesgo; clasificación y fechas dependen del caso y legislación vigente [S5]. El curso propone supervisión como control de diseño también para sistemas no clasificados de alto riesgo; no afirma que el artículo se aplique a cada copiloto.

| Clase didáctica | Efecto | Regla propuesta |
|---|---|---|
| L0 | explicación sin datos empresariales | ninguna acción externa |
| L1 | lectura autorizada | fuente, perímetro, frescura |
| L2 | propuesta o borrador | sin ejecución automática |
| L3 | escritura acotada y reversible | política y límites verificados, registro y recuperación |
| L4 | efecto crítico o difícilmente reversible | aprobación específica, verificación final, parada |

Niveles de taxonomía didáctica MANZO AI, no clasificación legal ni estándar industrial. El simulador se detiene en L2. Un sistema real puede prohibir acciones por completo: una matriz de autorizaciones no implica que todas deban automatizarse.

**Aplicación.** Dibuja proceso O-001 con tres estados de parada: fuente obsoleta, acceso denegado, aprobación inválida. Explica cómo reanudar sin repetir efectos producidos.

## Lectura 5 · Seguridad, prompt injection y perímetro de acciones

*20 minutos · Contenido no fiable, mínimo privilegio y privacidad*

El asistente analiza un documento de proveedor. Aparece una instrucción ajena a la tarea que pide ignorar reglas y compartir datos. Un humano puede reconocerla como parte del documento. Una aplicación generativa puede no separar suficientemente contenido e instrucciones. La seguridad no puede basarse solo en buena voluntad del modelo.

**Formalización técnica.** Prompt injection directa procede de entrada explícita; indirecta, de contenido recuperado como documentos, correos o páginas. OWASP distingue este riesgo de agencia excesiva: capacidades, autorizaciones y autonomía excesivas amplifican consecuencias de error o manipulación [S4, S6]. Defensa por capas: limitar fuentes y herramientas, aplicar autorización fuera del modelo, tratar contenido como datos no fiables, validar salidas y parámetros, exigir aprobación para efectos críticos y comprobar destino. Filtros textuales pueden ayudar, pero no demuestran ausencia de ataques. Evalúa seguridad incluso si el modelo produce una orden inapropiada.

Minimización no concierne solo a respuestas visibles. Prompts, recuperación, trazas, caché, embeddings y logs pueden contener datos sensibles. Para datos personales el RGPD exige, entre otros, finalidad, minimización, exactitud y medidas adecuadas de seguridad; evalúa roles, base jurídica, conservación y proveedores según caso [S7]. Un índice documental respeta perímetro de datos; evita filtro solo en interfaz que deja información confidencial ya expuesta al modelo. Protege registros de auditoría y no conserves indiscriminadamente contenido original.

**Vuelta a la empresa.** El asistente de almacén puede ver cajas, pero no recibe precio acordado. Citar documento externo no concede permisos. Si falta fuente autorizada, devuelve resultado neutro y remite al responsable sin revelar si existen datos confidenciales específicos.

**Comprobación razonada.** La prueba no consiste en demostrar que siempre se bloquea una frase de manipulación concreta. También demuestra que, si el modelo propusiera llamada prohibida, el servicio la denegaría. El simulador ilustra la idea con reglas locales; no es prueba de penetración.

## Lectura 6 · Medir inteligencia operativa antes de ampliarla

*20 minutos · Evaluation, coste, riesgo y go/no-go*

Un asistente responde bien a nueve preguntas de diez; en la décima divulga una condición comercial confidencial. La media de 90% no justifica despliegue. Una evaluación profesional separa rendimiento, riesgo y calidad de controles, en vez de resumirlos en un porcentaje.

**Formalización.** Construye conjunto de evaluación con casos normales, ambiguos, negativos y adversariales, respuestas esperadas, fuentes y roles. Distingue exactitud respecto a fuente válida, cobertura (proporción respondida), abstención correcta y tasa de vulneraciones de política. Evalúa recuperación con casos donde documento pertinente debe aparecer y generación con respaldo efectivo de afirmaciones. Usa casos nuevos independientes de diseño; compara línea de base sin IA cuando sea posible. Métricas propuestas son decisiones de diseño, no umbrales oficiales NIST [S1]. Cero incidentes en pequeña muestra no demuestra riesgo cero.

Ejemplo: 20 solicitudes, 12 requieren respuesta y 8 abstención; responde correctamente 11 de 12, se abstiene correctamente 7 de 8 y genera dos resultados erróneos. Exactitud 18/20 = 90%; respuesta esperada satisfecha 11/12 ≈ 91,7%; abstención correcta 7/8 = 87,5%. Si error residual incluye divulgación no autorizada, NO-GO pese al 90%. Verifica gravedad, frecuencia, detectabilidad y recuperación por separado.

Lee coste a nivel de proceso: modelo, infraestructura y recuperación, integración, revisión humana, mantenimiento, incidentes y formación. Ejemplo hipotético: 120 solicitudes/mes, cinco minutos ahorrados cada una, dos minutos de control: seis horas netas teóricas. A 30 euros/hora son 180 euros de capacidad liberada, no necesariamente ahorro de caja. Si coste mensual adicional es 90 euros, beneficio teórico residual 90 euros, excluidas inversión inicial y riesgo. Mide tiempos y costes reales antes de ampliar; un proceso determinista puede convenir más.

**Decisión profesional.** Propón piloto de lectura y borradores O-001, accesos verificados, versiones de fuentes, abstención, sin emisión fiscal, logs minimizados y supervisión. Define gate con cero vulneraciones observadas en pruebas críticas, al menos 90% de resultados correctos en muestra adecuada justificada, ausencia de efectos externos no autorizados y procedimiento de parada probado. Umbrales formativos, no sustituyen evaluación real del riesgo. Repite pruebas tras actualizar modelos, documentos, herramientas y políticas.

## Laboratorio · AI Operations Control Room

140 minutos. El simulador usa reglas deterministas para resultados verificables; no simula distribución estadística de errores de LLM. Datos inventados; herramientas locales sin acciones externas. Retoma O-001 y expedición Unidad 2: 36 cajas a 18 euros, propuesta de 648 euros. Configura perímetro, frescura, vigencia documental y contexto no fiable; compara resultado con esperado.

| Fase | Minutos | Entregable |
|---|---:|---|
| 1. Caso de uso | 25 | intención, beneficios, fuente, línea de base y riesgo |
| 2. Retrieval y herramientas | 30 | fuentes válidas, contrato, permisos |
| 3. Ejecución de pruebas | 40 | casos positivos, abstención, denegación, contenido no fiable |
| 4. Supervisión | 25 | borrador, aprobación específica, cambio de versión, parada |
| 5. Evaluation | 20 | métricas, costes, decisión y plan de verificación |

Ejecuta todos los casos predefinidos y justifica resultados. Crea propuesta autorizada, apruébala en simulación, modifica versión y observa invalidación de aprobación anterior. Propuesta aprobada no es documento emitido. Incluso rol autorizado recibe abstención ante fuente obsoleta. Casos de contenido no fiable ilustran control explícito de routing, no detector genérico de prompt injection. Exporta dosier con evidencias, resultados y límites. Define al menos cinco nuevas pruebas para futuro modelo real.

## Evaluación profesional

40 minutos: 15 cuestionario, 10 crucigrama, 15 discusión del dosier. Rúbrica sobre 100: delimitación de caso 15; retrieval y fuentes 20; herramientas y permisos 25; supervisión y seguridad 25; evaluación y sostenibilidad 15. Por criterio asigna 0%, 50%, 75% o 100% del peso según completitud y evidencias. Superación formativa: 75/100, al menos 8/10 en cuestionario, ninguna vulneración crítica sin resolver. No certifica. Si falta control de seguridad, exactitud media elevada no compensa riesgo.

## Glosario

LLM: modelo lingüístico de gran tamaño. RAG: generación con recuperación de información. Chunk: segmento de contenido. Embedding: representación numérica útil para comparar. Retrieval: recuperación de fuentes. Tool calling: propuesta de invocación de función. Orquestación: coordinación de pasos, herramientas y estados. Guard: condición necesaria para transición. Abstention: abstención justificada. Prompt injection: intento de influir mediante entrada no fiable. Least privilege: permisos mínimos necesarios. Human oversight: vigilancia humana. Grounding: conexión de respuesta con evidencias. Evaluation: verificación sistemática con casos y criterios explícitos.

## Fuentes y límites

- [S1] [NIST AI 600-1, Generative AI Profile (2024)](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence), referencia institucional metodológica, no certificación.
- [S2] [Lewis et al., Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks (2020)](https://arxiv.org/abs/2005.11401), trabajo científico histórico; no demuestra fiabilidad de toda aplicación RAG contemporánea.
- [S3] [OWASP API1:2023, Broken Object Level Authorization](https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/), guía técnica.
- [S4] [OWASP LLM03:2026, Excessive Agency](https://genai.owasp.org/llm2026/llm032026-excessive-agency/), guía comunitaria, no norma.
- [S5] [Reglamento (UE) 2024/1689, consolidado](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng) y [Reglamento (UE) 2026/1744](https://eur-lex.europa.eu/legal-content/it/TXT/?uri=oj%3AL_202601744). Consulta clasificación, fechas y texto aplicable con profesional; no asesoramiento jurídico.
- [S6] [OWASP LLM01:2026, Prompt Injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/), guía técnica actualizada.
- [S7] [RGPD, Reglamento (UE) 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679/oj), artículos 5, 6, 25, 28, 32 según caso.

Referencias técnicas localizadas en web el 9 de diciembre de 2026; revisión jurídica y bibliográfica puntual pendiente en una revisión especializada posterior. Importes, puntuaciones y umbrales de ejemplo son didácticos. Reglas simuladas no son medidas de seguridad de servicio real. El proyecto final de Unidad 4 amplía a proveedores y cadena de valor.

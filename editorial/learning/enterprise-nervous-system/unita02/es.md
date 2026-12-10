# La velocidad del dato

**MANZO AI · El sistema nervioso de la empresa · Unidad 2/4 · Advanced Professional**

Edición didáctica 1.0 · 10 de diciembre de 2026 · 300 minutos: 120 de lectura, 140 de laboratorio y 40 de evaluación. Requisito: Unidad 1 o competencias equivalentes de mapeo de procesos y responsabilidad del dato. No es obligatorio programar. Diagramas, umbrales y caso del distribuidor son modelos didácticos, no prescripciones universales.

## El cometido profesional

La empresa debe saber no solo qué ha sucedido, sino cuándo puede saberlo y qué decisiones siguen siendo válidas. Al finalizar distinguirás intercambio síncrono y asíncrono, leerás un contrato de interfaz, diseñarás entrega de eventos con control de duplicados, medirás frescura de extremo a extremo, simularás un incidente y justificarás una decisión arquitectónica. El dosier de la Unidad 1 es la línea de base: pedidos, expediciones y facturas tienen fuentes autorizadas distintas. La integración no modifica arbitrariamente esas responsabilidades.

## Lectura 1 · El tiempo cambia el significado del dato

*20 minutos · Freshness, latencia y consistencia*

A las 10:00 el responsable comercial ve cuatro cajas disponibles. A las 10:01 las promete al cliente. El almacén ya las había comprometido a las 09:58, pero el programa comercial solo recibe actualizaciones cada hora. Nadie ha alterado las cifras: se ha decidido a partir de una representación del pasado. El problema de autoridad del dato de la Unidad 1 adquiere una dimensión temporal.

**Del lenguaje cotidiano al técnico.** Distingue event time (cuándo ocurre el hecho), processing time (cuándo lo trata el sistema), ingestion time (cuándo entra en el receptor) y observation time (cuándo se consulta). Una medida de latencia de propagación es la diferencia entre el instante en que el dato está disponible para el destinatario y el del evento. La antigüedad de la información consultada es el tiempo transcurrido desde el hecho o versión relevante hasta la lectura. Los indicadores no coinciden: una réplica actualizada de inmediato puede pasar horas sin nuevos eventos. Para distinguir ausencia legítima de eventos de una integración interrumpida pueden servir heartbeat, watermark o comprobaciones periódicas del estado de la fuente.

«Tiempo real» es demasiado vago para un pliego. Confirmar una reserva de existencias puede exigir una comprobación síncrona antes de prometer el producto; un informe mensual puede tolerar actualización diaria. Define una ventana de frescura por decisión, considerando las consecuencias de datos obsoletos. La consistencia eventual permite convergencia de copias y proyecciones en ausencia de nuevos cambios bajo las hipótesis del sistema; no garantiza por sí sola un retraso máximo. No uses el valor de una réplica para autorizar una operación crítica cuando no se ha demostrado su actualidad.

**Vuelta a la empresa.** El distribuidor de la Unidad 1 conserva las 40 cajas pedidas y 36 entregadas como acontecimientos distintos. Si almacén publica la expedición tras dos minutos y Administración la recibe tres minutos después, la actualización tarda cinco minutos. Si entretanto se puede emitir la factura, una buena regla no es «actualizar más a menudo», sino prohibir la emisión mientras falte expedición confirmada y conciliada. Es una precondición de negocio, no una mejora cosmética de velocidad.

**Comprobación razonada.** Un sistema responde en 50 milisegundos con existencias de hace dos horas. Es rápido, pero no necesariamente adecuado para la decisión. Indica qué marca temporal necesitas, el umbral aceptable y qué sucede al superarlo.

## Lectura 2 · Las API como contratos entre responsabilidades

*20 minutos · HTTP, contrato y autorizaciones*

Cuando Comercial telefonea al almacén para preguntar disponibilidad, no solo comunica: solicita a una función organizativa autorizada que exponga una información. Una API traslada esta relación al software. No es una tubería sin reglas; es una interfaz con operaciones y condiciones declaradas.

**Formalización.** Una API HTTP puede definir una operación de lectura `GET /orders/O-001`, una creación, parámetros, esquema de respuesta, errores y requisitos de autenticación. OpenAPI es una especificación para describir esas interfaces [S1]; el documento no garantiza que la implementación las respete. El contrato también debe describir unidades, significado, identificadores, obligatoriedad, versiones, efectos y errores. Un HTTP `200` no demuestra corrección semántica. Un timeout no demuestra que la escritura no ocurrió.

| Campo del contrato | Ejemplo de diseño |
|---|---|
| Identificador | orderId: O-001, estable entre sistemas |
| Cantidad | shippedCases, entero no negativo, cajas |
| Versión | shipmentVersion, progresiva en el dominio de expedición |
| Evento y actualización | marca UTC y semántica declarada |
| Acceso | solo operador autorizado para ese pedido |
| Error | estado inválido, registro ausente, acceso denegado, servicio indisponible |

**Del lenguaje técnico al cotidiano.** Autenticar equivale a identificar quién entra en almacén; autorizar, a determinar a qué estantes accede y qué operaciones puede realizar. El rol no basta: incluso un comercial autorizado a ver pedidos debe limitarse a su ámbito. OWASP describe riesgos de autorización a nivel de objeto [S2]. Comprueba en el servicio que controla el dato, no solo ocultando botones. Protege credenciales en servidor, minimiza campos devueltos y fija conservación de registros.

HTTP distingue la semántica de métodos idempotentes: el efecto intencionado en el servidor de repeticiones idénticas es el de una solicitud [S3]. Una creación POST no es automáticamente idempotente; una identidad de operación puede permitir repetirla de forma segura si el servicio impone unicidad y comprueba coherencia del contenido. No supongas que una cabecera inventada por el cliente garantiza la propiedad. El contrato debe declarar qué pasa cuando se reutiliza una clave con contenido diferente.

**Aplicación.** Redacta el contrato para recuperar la expedición O-001. Define tres respuestas de error y comprueba que la cantidad no se interprete como piezas. Diseña prueba negativa: un usuario autenticado sin permiso sobre O-002 no recibe sus datos.

## Lectura 3 · Cuando la empresa se comunica por eventos

*20 minutos · Sistemas síncronos, asíncronos y elección del patrón*

Una llamada solicita respuesta inmediata; una notificación comunica que algo ocurrió. Si almacén debe confirmar antes de reservar existencias, se necesita respuesta operativa coherente con la reserva. Si debe informar a Administración y Análisis de que salió una expedición, no hace falta que ambos estén disponibles en el mismo instante. La arquitectura refleja esta distinción.

**Formalización técnica.** Una solicitud síncrona vincula al emisor con disponibilidad y tiempos del receptor. Un evento describe un hecho ocurrido; un comando solicita una acción que puede triunfar o fallar. Una cola transfiere trabajo a consumidores; un broker puede distribuir eventos a varios suscriptores. Un webhook es una notificación a un endpoint, no garantía de entrega o autenticidad. No intercambies patrones sin estudiar restricciones. CloudEvents especifica un formato común de descripción de eventos e identifica cada evento mediante el par fuente e ID [S4]. No impone semántica de entrega ni sustituye el contrato de dominio.

La decisión arquitectónica debe partir de precondiciones del proceso. Para prometer cantidades, utiliza reserva atómica en el sistema responsable; un GET seguido de escritura separada puede sufrir una condición de carrera. Para comunicar expedición confirmada, utiliza evento con `source`, `id`, tipo, identificador de pedido, versión y cantidad. Evita publicar datos personales innecesarios. Puede prepararse una factura asíncronamente, pero su emisión requiere controles coherentes con el proceso.

| Elección | Ventaja | Límite que gobernar |
|---|---|---|
| Batch periódico | sencillez y coste previsible | intervalo de obsolescencia y conciliación |
| API síncrona | respuesta necesaria para decidir | dependencia de disponibilidad, timeout |
| Eventos asíncronos | desacoplamiento temporal | duplicados, orden, retraso y recuperación |

**Vuelta a la empresa.** El director exige actualización inmediata de todo. Contrapropuesta: reserva síncrona para compromiso de existencias, evento asíncrono para expedición e informes, actualización diaria para análisis histórico no crítico. Justifica el coste de cada opción, documenta riesgo residual y alternativa si el servicio no está disponible. No prometas sincronización perfecta.

**Comprobación razonada.** Un correo automático anuncia que salió la expedición, pero el programa no está disponible. El correo no es la fuente autorizada. Verifica evento registrado, conserva notificación separada y establece recuperación.

## Lectura 4 · La segunda vez no debe producir una segunda factura

*20 minutos · Idempotencia, reintentos, outbox y conciliación*

Almacén envía «36 cajas expedidas». Administración registra la notificación, pero se pierde la confirmación. Almacén reintenta. Si Administración interpreta la nueva llegada como otra expedición, puede generar factura duplicada. El reintento destinado a mejorar fiabilidad ha amplificado el problema.

**Del lenguaje cotidiano al técnico.** Con entrega al menos una vez, un mensaje puede llegar varias veces. Para neutralizar duplicados, el consumidor conserva clave única del evento, comprueba identidad del contenido y registra procesamiento y efecto de aplicación atómicamente cuando sea posible. La clave técnica no basta para evitar dos facturas del mismo pedido si eventos distintos solicitan idéntica acción: se requiere restricción de unicidad de la operación de negocio, por ejemplo expedición y tipo documental. No afirmes que el broker garantiza exactly once para todos los efectos externos. Define efecto y límite transaccional.

Otro riesgo: almacén guarda la expedición en la base de datos, pero se interrumpe en una revisión especializada posterior el evento. Transactional outbox registra dato y evento pendiente en la misma transacción local; un proceso separado reenvía eventos confirmados. El reenvío puede duplicarlos, por lo que el consumidor debe estar preparado [S5]. No es una transacción global ni elimina la conciliación. Si el mensaje llega fuera de orden, usa versión específica del dominio: un evento antiguo no debe sobrescribir una proyección más reciente. Una laguna de versión puede requerir replay o recuperación de la fuente, no actualización a ciegas.

| Incidente | Control de diseño | Evidencia esperada |
|---|---|---|
| Timeout | reintento limitado con backoff y jitter; verificar resultado | mismo ID de operación, sin doble efecto |
| Duplicado | deduplicación y restricción de negocio | registro de descarte, total sin cambios |
| Fuera de orden | versión y verificación de laguna | proyección sin regresión |
| Evento perdido/no publicado | outbox, alerta, conciliación | diferencia detectada y recuperada |
| Error permanente | cuarentena o dead-letter queue, intervención | responsable, causa y recuperación registrados |

**Vuelta a la empresa.** Para la expedición S-001 el consumidor recibe E-1 dos veces; importe esperado 36 × 18 = 648 euros. Una segunda versión confirma 38 cajas: se puede actualizar una proyección autorizada, pero si se emitió factura es necesaria rectificación gobernada, no reescribir en silencio el historial. El laboratorio utiliza proyección previa a factura, no sistema fiscal real.

**Comprobación razonada.** Antes de repetir un evento de producción, determina si el efecto existe y si el replay puede enviar comunicaciones o mover dinero. Define entorno de pruebas y procedimiento de aprobación.

## Lectura 5 · Medir el servicio, no solo el servidor

*20 minutos · SLI, SLO y observabilidad*

El servidor responde, el cuadro de mando está verde y el cliente sigue esperando confirmación. La salud de infraestructura no equivale a la de proceso. Un informe con solo CPU y memoria no revela si el pedido llegó a Administración. El responsable debe definir un indicador comprensible por el departamento que responde del resultado.

**Formalización.** Un SLI (service level indicator) mide el servicio; un SLO (service level objective) fija objetivo, población y ventana de observación. SLA es un acuerdo con condiciones y posibles consecuencias contractuales, no sinónimo de SLO. Ejemplo didáctico: al menos 99% de expediciones confirmadas disponibles para destinatario en 120 segundos durante el mes, contando las no recibidas a tiempo como fallos. No midas solo las que llegaron: introducirías sesgo de supervivencia. Contabiliza datos tardíos según política explícita [S6].

De 200 eventos, 194 dentro del umbral producen 97%: incumplen objetivo 99%, que permitiría como máximo dos fallos. El presupuesto de error se agota y supera en cuatro eventos. Un percentil resume una distribución: p95, según nearest rank, es el valor en posición redondeada al entero superior de 0,95 × n en serie ordenada. Con solo cinco muestras equivale al máximo; no estima robustamente la cola de una distribución de producción. No confundas percentiles de latencia solo sobre éxitos con indicador de completitud.

OpenTelemetry describe herramientas y convenciones para recoger trazas, métricas y logs [S7]. Un log registra un hecho observado, una métrica agrega medidas, una traza enlaza operaciones de una solicitud. Conserva correlation ID y referencias al evento en procesos distribuidos; evita registrar facturas completas o tokens por comodidad. Controla relojes, muestreo, acceso a logs y plazo de conservación. Monitorizar sirve para decidir: ¿quién recibe la alerta, en cuánto tiempo debe investigarla y quién puede detener el flujo?

**Aplicación.** Construye SLI para diez expediciones con latencia conocida y dos no recibidas en plazo. Si nueve de diez son puntuales, resultado 9/12 = 75%, no 90%. Documenta origen del denominador y ventana. Para latencia de recibidas únicamente, indica la población explícitamente. La calidad del servicio requiere ambas lecturas.

## Lectura 6 · Diseñar la continuidad del flujo

*20 minutos · Arquitectura, seguridad y migración*

El pico de Navidad no es el momento de descubrir que dos sistemas interpretan de manera distinta las devoluciones. El proyecto de integración debe prever transición y retorno a una condición operable. Una migración no triunfa solo porque los datos atraviesan la API.

**Formalización técnica.** Architecture Decision Record (ADR) conserva contexto, decisión, alternativas, restricciones y consecuencias. El contrato requiere pruebas de esquema, reglas semánticas, versionado compatible o migración para cambios incompatibles. Reduce riesgo con datos sintéticos, integración, ejecución paralela sin efectos duplicados, conciliación independiente y criterios de parada. Un canary expone una parte limitada del tráfico si lo permite la arquitectura; revertir una versión no deshace automáticamente escrituras, pagos o documentos emitidos. Las compensaciones deben seguir reglas de negocio autorizadas.

Seguridad es parte del diseño: autenticación entre servicios, autorizaciones granulares, cifrado en tránsito, gestión de credenciales, validación de entradas y dependencias. Un sistema que acepta eventos de cualquier remitente no es fiable solo por tener ID único. Comprueba los controles en el límite que ejecuta la operación [S2]. Establecer RTO (objetivo de tiempo de recuperación) y RPO (pérdida tolerable de datos expresada en tiempo) por servicio requiere decisión conjunta con negocio; una copia de seguridad no los garantiza automáticamente.

**Decisión profesional.** Selecciona un piloto para el distribuidor: adquisición de expediciones sin emisión automática de facturas. Define umbral de puntualidad, controles de duplicados/versiones, comparación diaria con WMS y procedimiento manual de emergencia. Promoción a producción requiere evidencias, aprobación y responsabilidades explícitas. Un agente de IA no deberá corregir por su cuenta una discrepancia técnica: la Unidad 3 parte de este límite.

**Comprobación razonada.** Si el piloto cumple velocidad pero produce dos efectos por evento, el resultado es NO-GO. Seguridad y corrección no se compensan con rendimiento elevado.

## Laboratorio · Integration Control Room

140 minutos. Todos los datos son simulados. Retoma pedido O-001 y expedición S-001 del dosier anterior. Parte de proyección de 36 cajas a 18 euros (648 euros), sin factura emitida. El simulador reproduce un consumidor con estado local, no una cola real.

| Fase | Minutos | Entregable |
|---|---:|---|
| 1. Contrato | 25 | esquema, semántica, identidad, errores y permisos |
| 2. Elección de flujos | 25 | matriz batch/API/eventos y ADR |
| 3. Incidentes | 40 | secuencia normal, duplicado, conflicto, tardío, laguna y recuperación |
| 4. Medición | 30 | SLI y SLO, conteos, denominador, acción |
| 5. Despliegue | 20 | parada, recuperación, responsable y decisión |

El laboratorio interactivo aplica versiones numeradas de una misma expedición. Duplicados no cambian estado; ID reutilizado con contenido distinto se rechaza; evento anterior se ignora; laguna se suspende hasta recuperación. No confundas recuperación explícita de fuente simulada con replay indiscriminado. Repite al menos dos secuencias y registra resultado, estado e importe. El módulo SLI calcula solo proporción observada de eventos en umbral, no una promesa de disponibilidad. Propón cómo demostrar completitud del denominador en una empresa real.

## Evaluación profesional

40 minutos: 15 cuestionario, 10 crucigrama, 15 discusión del dosier. Rúbrica sobre 100: contrato semántico 20; elección arquitectónica 20; incidentes y conciliación 25; medición y observabilidad 20; decisión y plan de despliegue 15. Por criterio asigna 0% (ausente), 50% (parcial), 75% (justificado), 100% (completo con pruebas) del peso. Umbral formativo 75/100, al menos 8/10 en cuestionario y ningún bloqueo crítico sin resolver (efectos duplicados, acceso indebido, conciliación imposible). No es certificación.

## Glosario

API: interfaz programable. Batch: procesamiento periódico agrupado. Event time: tiempo del hecho. Freshness: actualidad respecto al uso. Idempotencia: repetir sin multiplicar el efecto intencionado. Outbox: registro transaccional de eventos para reenviar. Retry: nuevo intento controlado. SLI: indicador medido. SLO: objetivo de servicio. Trace: ruta correlacionada de operaciones. Replay: reprocesamiento controlado de eventos. ADR: registro de decisiones arquitectónicas. RTO/RPO: objetivos de recuperación y pérdida temporal tolerada.

## Fuentes y límites

- [S1] [OpenAPI Specification](https://spec.openapis.org/oas/latest.html), fuente primaria de especificación, versión variable: fija la usada en el contrato.
- [S2] [OWASP API1:2023 Broken Object Level Authorization](https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/), guía comunitaria, no norma.
- [S3] [RFC 9110, HTTP Semantics, §9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2), estándar técnico.
- [S4] [CloudEvents specification](https://github.com/cloudevents/spec/blob/main/cloudevents/spec.md), fuente del proyecto; main evoluciona, fija una versión estable en producción.
- [S5] [AWS Prescriptive Guidance, Transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html), guía técnica de proveedor; no prueba un beneficio económico universal.
- [S6] [Google Cloud SLO API](https://developers.google.com/resources/api-libraries/documentation/monitoring/v3/python/latest/monitoring_v3.services.serviceLevelObjectives.html), documentación técnica; objetivos y cálculos son hipótesis didácticas.
- [S7] [OpenTelemetry — observability primer](https://opentelemetry.io/docs/concepts/observability-primer/), documentación del proyecto.

Referencias localizadas por búsqueda web del 9 de diciembre de 2026; revisión completa por fuente, accesibilidad y versión final pendientes en una revisión especializada posterior. No hay datos medidos de empresas reales en este laboratorio. El docente puede usar el caso NASA de la Unidad 1 para discutir compatibilidad semántica, sin convertirlo en evidencia causal a favor de un patrón de software específico.

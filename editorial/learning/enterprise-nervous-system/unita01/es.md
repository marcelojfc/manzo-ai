# De los silos al cerebro central

**El sistema nervioso de la empresa · Unidad 1/4 · Advanced Professional · MANZO AI Knowledge & Prompt Lab**

Edición didáctica 1.0 — 10 de diciembre de 2026. Duración prevista: 300 minutos (120 de lectura, 140 de laboratorio y 40 de evaluación). Requisito previo: conocer al menos un proceso empresarial. No es necesario programar.

## El cometido profesional

No se trata de elegir un programa de gestión. Se trata de determinar qué hechos puede conocer la empresa, a partir de qué evidencias, con qué rapidez y bajo la responsabilidad de quién. Al terminar podrás modelar un proceso AS-IS, elegir fuentes autorizadas por dominio, definir controles semánticos y de conciliación, diseñar una arquitectura TO-BE, evaluar un caso de uso de IA y justificar una decisión go/no-go. El dosier final es un proyecto preliminar, no una certificación de conformidad.

El caso recurrente es una simulación: un distribuidor de productos para restauración, 25 empleados, cuatro departamentos y herramientas no sincronizadas. Un restaurante pide 40 cajas, recibe 36 y se le facturan 40 al precio de tarifa en vez del precio acordado. Los importes añadidos en las actividades son ficticios. Los casos históricos tienen fuentes independientes.

## Lectura 1 · Cuando la empresa no se conoce a sí misma

*20 minutos · Diagnóstico de la fragmentación*

El lunes por la mañana, Comercial muestra cuarenta cajas vendidas. Logística muestra treinta y seis entregadas. Administración muestra cuarenta facturadas. Las tres pantallas pueden ser formalmente correctas: representan acontecimientos diferentes. El error nace cuando la empresa confunde esos acontecimientos y decide que son equivalentes. Si el responsable exige una única cifra sin aclarar la pregunta, hasta el sistema más sofisticado dará una respuesta ambigua.

Un silo de información es un conjunto de datos de difícil acceso o reutilización fuera de su perímetro organizativo. La separación puede ser tecnológica, semántica, procedimental o intencional por motivos legítimos de seguridad. No toda separación es un defecto. El aislamiento se vuelve disfuncional cuando impide un proceso autorizado o genera conciliaciones sin control. La fragmentación no se mide contando aplicaciones: se mide observando dependencias, trabajo repetido y consecuencias de los errores.

**Del lenguaje cotidiano al técnico.** Un campo llamado «cantidad» puede significar cantidad pedida, reservada, expedida, facturada o devuelta. La interoperabilidad sintáctica permite transmitir el campo; la semántica permite interpretarlo del mismo modo. La deuda informativa se utiliza aquí como metáfora de gestión: el coste futuro de compromisos no gobernados, no una partida contable estándar. Un contrato de datos (data contract) explicita esquema, unidades, significado, restricciones y responsabilidad de los cambios. Un archivo puede respetar el formato y vulnerar el significado.

**Caso documentado — NASA, 1999.** En la misión Mars Climate Orbiter, los valores de impulso intercambiados entre operaciones y navegación utilizaban libras-fuerza-segundo en lugar de newton-segundo (fuerza multiplicada por tiempo, no dividida por tiempo). El caso ilustra la necesidad de validar la semántica de la interfaz, además de los controles del proceso. No demuestra que un único control hubiera evitado el fallo. [S1]

**Caso documentado — Public Health England, 2020.** El comunicado del 4 de octubre reconoció un problema de carga en el flujo de resultados de laboratorio, con 15.841 casos no incluidos a tiempo. Las reconstrucciones periodísticas sobre el límite del archivo no deben confundirse con el comunicado oficial; no atribuimos un mecanismo exacto sin evidencia primaria. [S2]

**Caso documentado — JPMorgan, 2012.** La SEC describe deficiencias de los controles, incluidos errores de procesamiento en hojas de cálculo. No reducimos las pérdidas a Excel ni a un único error matemático. [S3] El profesional debe preguntarse qué control independiente faltaba, no solo qué herramienta se utilizaba.

**Vuelta a la empresa.** Mide las transcripciones manuales por pedido, las rectificaciones por cada 100 facturas y las horas mensuales de conciliación. Una línea de base hipotética de 120 pedidos al mes, dos transcripciones de tres minutos por pedido y ocho rectificaciones de quince minutos produce 12 horas de transcripción y dos de rectificación: 14 horas mensuales, si no se solapan las actividades. Es una estimación del trabajo, no del coste total. Observa volúmenes y tiempos reales, añade el coste de los controles y distingue actividades eliminables de las imprescindibles.

**Comprobación razonada.** Dos archivos muestran 40 y 36. Antes de corregirlos, identifica acontecimiento, unidad, periodo y fuente. Si representan pedido y expedición, mantenerlos separados es correcto.

## Lectura 2 · La verdad del dato no es una base de datos

*20 minutos · Single Source of Truth y Master Data Management*

Cuando Comercial cambia un precio, Administración no debería enterarse por una reclamación. Tampoco debería modificar facturas ya emitidas únicamente porque ha cambiado el precio vigente. Esta aparente contradicción muestra por qué una fuente única de verdad es más sofisticada que una hoja compartida.

Single Source of Truth (SSOT) es un principio de autoridad informativa contextual al dato y a su uso. System of Record (SoR) es el sistema autorizado para registrar un dominio o acontecimiento específico. Una organización puede tener varios SoR coordinados. Los datos maestros describen entidades relativamente estables, como productos o clientes; los datos transaccionales registran un acontecimiento, como la confirmación de un pedido o su expedición; los datos de referencia definen categorías o códigos. Master Data Management (MDM) gobierna identificación, deduplicación, reglas de calidad, intercambio y resolución de conflictos de datos maestros. Un golden record es una representación consolidada según reglas explícitas; no garantiza automáticamente la exactitud. DAMA constituye un marco metodológico [S4].

**Del lenguaje técnico al cotidiano.** Dos fichas de cliente con el mismo nombre pueden representar sujetos diferentes. Fusionarlas automáticamente por nombre puede comprometer la facturación y la privacidad. Comprueba identificadores autorizados, gestiona los casos ambiguos y conserva la procedencia de las fusiones. Un registro incompleto no se vuelve fiable por estar centralizado.

El precio acordado pertenece a un acuerdo con vigencia temporal. Si cambia de 18 a 20 euros, un pedido confirmado a 18 puede tener que conservar ese valor según el contrato. Una copia derivada y versionada puede ser necesaria para preservar el historial; no constituye una segunda fuente autorizada independiente. La validez del dato (cuándo el hecho es válido en el mundo) debe distinguirse del momento en que se registra. Si la rectificación llega después, hay que reconstruir qué versión se conocía entonces.

| Entidad o acontecimiento | Fuente autorizada propuesta | Responsable | Regla |
|---|---|---|---|
| Cliente | CRM o datos maestros gobernados | Comercial | Identificador único; deduplicación aprobada |
| Acuerdo de precio | Registro de condiciones | Comercial | Vigencia, aprobación y versión |
| Pedido confirmado | ERP/gestión de pedidos | Ventas | Precio acordado congelado con referencia al acuerdo |
| Expedición | WMS/registro de expediciones | Logística | Cantidad efectiva e identificador del pedido |
| Factura emitida | Sistema contable | Administración | Rectificación mediante proceso autorizado; no sobrescritura arbitraria |

**Responsabilidad.** Data Owner: responsable último de las decisiones del dominio; Data Steward: cuidado operativo de calidad y metadatos; Data Custodian: custodia técnica, conservación y seguridad. Son roles organizativos adoptados aquí como modelo, no cargos impuestos por ley. En una pyme una persona puede desempeñar varios roles, pero las autorizaciones y responsabilidades deben seguir siendo comprensibles. El propietario no es necesariamente quien introduce el dato.

**Comprobación razonada.** ¿Debe un pedido aprobado ayer usar la tarifa modificada hoy? No se puede decidir sin conocer acuerdo, vigencia y reglas del proceso. Diseña una fuente que permita reconstruir ambas versiones.

## Lectura 3 · Anatomía de un ERP

*20 minutos · Arquitectura de los sistemas empresariales*

En una empresa pequeña, un solo sistema puede abarcar ventas, compras y contabilidad. En una mayor conviven aplicaciones especializadas. La elección no depende del atractivo del producto, sino de cómo la arquitectura sustenta la actividad. La historia de SAP documenta la búsqueda de integración y datos oportunos desde principios de los setenta; RF es el sistema contable original asociado al tiempo real [S5]. Es una fuente sobre la historia de la empresa, no una medición de eficacia en el mercado.

ERP (Enterprise Resource Planning): coordinación de procesos y recursos; CRM (Customer Relationship Management): relaciones y actividad comercial; WMS (Warehouse Management System): operaciones de almacén; POS (Point of Sale): transacciones en el punto de venta; BI (Business Intelligence): análisis e indicadores. Sus límites pueden solaparse. Un ERP puede ser modular y distribuido; una base de datos física única no es un requisito universal. OLTP designa procesamiento transaccional; OLAP, procesamiento analítico multidimensional. Un informe puede consultar una réplica sin autorización para modificar el hecho original.

**Del lenguaje cotidiano al técnico.** Comercial confirma 40 cajas; el sistema reserva disponibilidad según las reglas empresariales; el almacén registra la preparación; el transportista entrega 36; Administración determina las líneas facturables conforme al contrato y las reglas aplicables. No todos los acontecimientos son simultáneos. El pedido atraviesa estados: recibido, confirmado, servido parcialmente, cerrado. No confundas existencias físicas con disponibilidad para prometer, que puede depender de reservas, compromisos y aprovisionamiento.

Una suite integrada reduce ciertas interfaces, pero puede incrementar la dependencia del proveedor y la rigidez organizativa. Un enfoque best-of-breed selecciona herramientas especializadas y requiere más integración. Davenport destaca los compromisos entre normalización y necesidades particulares de la empresa [S6]. Justifica la elección a través del TCO (coste total de propiedad: licencias, migración, integración, formación, operación y salida), criticidad de los procesos y capacidades internas. No prometas ahorros sin línea de base.

**Caso documentado — Hershey, 1999.** El informe de la sociedad depositado ante la SEC describe dificultades tras introducir la última fase del sistema integrado y otra restricción relacionada con el espacio de carga durante los picos de actividad [S7]. Una migración no es solo técnica: requiere datos iniciales verificados, pruebas de extremo a extremo con volúmenes representativos, gestión de excepciones, transición y recuperación. El caso no demuestra la inadecuación universal de los ERP. Evitamos cifras de pérdidas no validadas.

**Decisión profesional.** Si la prioridad es prevenir facturas incorrectas, puede bastar una integración controlada entre pedidos, expediciones y contabilidad. Un proyecto ERP integral es una opción que comparar, no una conclusión obligatoria. Define criterios de éxito y reversión antes de la puesta en producción.

## Lectura 4 · Seguir el dato a lo largo del proceso

*20 minutos · AS-IS, TO-BE, Data Lineage y controles*

El responsable de almacén afirma que la expedición ha salido; el cliente sostiene que faltan cuatro cajas. La pregunta útil no es quién tiene razón en abstracto, sino qué evidencia existe de cada transición. Un mapa AS-IS describe lo que sucede realmente; el TO-BE describe lo que debería ocurrir tras el cambio. El primero debe validarse con quienes realizan el trabajo; de lo contrario se dibuja un proceso imaginario.

Data Lineage describe procedencia y transformaciones del dato desde su origen hasta los usos posteriores. El mapa de procesos describe actividades, actores y decisiones. Una swimlane separa gráficamente responsabilidades por función. Un identificador de correlación permite conectar acontecimientos relativos al mismo pedido aunque atraviesen varias aplicaciones. Una pista de auditoría (audit trail) conserva evidencias de acontecimientos o modificaciones conforme a las reglas aplicables de conservación y protección.

**Un error que viaja.** Una solicitud de expedición se retransmite tras un timeout. Si el receptor interpreta la segunda solicitud como un pedido nuevo, existe riesgo de expedición doble. La idempotencia es la propiedad por la que repetir una operación con la misma clave no produce efectos indeseados adicionales. No significa que toda API sea automáticamente idempotente. El contrato debe establecer clave, ámbito, duración y gestión de conflictos; la conciliación sigue siendo necesaria. La Unidad 2 profundizará en colas, reintentos, acontecimientos y latencia.

**Controles que diseñar.** Preventivos: validación de identificador, unidad, cantidad y autorización. Detectivos: conciliación de pedidos, entregas y facturas; señalización de discrepancias. Correctivos: gestión de excepciones, rectificaciones aprobadas y reprocesamiento controlado. Un control eficaz tiene umbral, responsable, evidencia y actuación en caso de fallo.

Ejemplo didáctico: pedido de 40 cajas, 36 entregadas, precio acordado de 18 euros por caja y tarifa de 20. Suponemos facturación exclusiva de cantidades entregadas, sin impuestos, descuentos ni gastos. Factura incorrecta: 40 × 20 = 800 euros; importe esperado: 36 × 18 = 648 euros; diferencia: 152 euros. La discrepancia de cantidad equivale a 4 × 20 = 80 euros al precio facturado; la de precio, a 36 × 2 = 72 euros sobre las cajas entregadas. Total: 152. El desglose depende del orden de cálculo, pero el total debe conciliar. No se emite automáticamente una rectificación a partir de la simulación.

**Comprobación razonada.** Diseña la regla de conciliación, identifica fuente y responsable y describe qué ocurre si la entrega es parcial o falta el precio. El sistema debe distinguir una excepción autorizada de un error.

## Lectura 5 · Cuando los datos pueden utilizarse con IA

*20 minutos · AI Readiness, recuperación de información y fiabilidad*

Un director pregunta al copiloto qué pedidos corren riesgo de retrasarse. El sistema encuentra una hoja con expediciones previstas, un correo con un cambio y un documento del procedimiento. La respuesta puede parecer convincente, pero ¿qué hechos eran válidos cuando se hizo la pregunta? Un modelo generativo no puede resolver por sí solo un conflicto entre fuentes sin criterios para hacerlo.

RAG (Retrieval-Augmented Generation) recupera información contextual de una fuente y la aporta al modelo para generar una respuesta. No garantiza verdad, actualización ni autorización: la recuperación puede omitir el documento correcto, devolver una versión obsoleta o incluir contenido hostil. Para importes contables y cantidades suele ser preferible una consulta estructurada autorizada y un cálculo determinista a la generación libre de cifras. El modelo puede explicar el resultado citando fuente y fecha de extracción.

Las dimensiones de calidad del dato incluyen exactitud, completitud, coherencia, oportunidad, validez y unicidad. Mídelas respecto al uso: una fecha de entrega puede estar completa pero obsoleta. No hay un umbral válido para todas las empresas. Define, por ejemplo, la completitud de pedidos como pedidos con todos los campos obligatorios divididos por los examinados; si el denominador es cero, la medida no está disponible. Freshness mide antigüedad o retraso frente a un umbral explícito. Una marca temporal no demuestra por sí sola la exactitud.

En febrero de 2025, Gartner pronosticó el abandono, hasta 2026, del 60% de los proyectos de IA no sustentados por datos adecuadamente preparados [S8]. Es una previsión condicional, no el porcentaje observado de todos los proyectos fallidos. No contamos con una verificación independiente del resultado. Es más útil medir el caso de uso que generalizar una estadística.

**Protocolo MANZO AI, propuesta didáctica.** Define pregunta, usuario, fuente autorizada, fecha de referencia, cálculo, resultado esperado y comportamiento de abstención. Prepara pruebas con respuestas conocidas y casos negativos: fuente ausente, duplicados, precio caducado, petición no autorizada. Evalúa por separado corrección, cita, cumplimiento de permisos y abstención adecuada. Una respuesta correcta obtenida vulnerando permisos es un fallo, no un éxito. No envíes datos reales confidenciales a servicios públicos.

**Caso documentado — Moffatt v. Air Canada, 2024.** La resolución del Civil Resolution Tribunal de Columbia Británica se refiere a información tarifaria errónea proporcionada por un chatbot. El total ordenado fue 812,02 CAD, de los que 650,88 CAD corresponden a daños, más otros conceptos [S9]. El contexto es canadiense; no deduzcas directamente una regla italiana. Para nuestro curso, la lección es mantener fuentes autorizadas y verificar lo comunicado al cliente.

**Comprobación razonada.** El copiloto no encuentra la fecha prometida. La respuesta adecuada es señalar el dato ausente y el procedimiento de verificación, no estimarlo sin aviso.

## Lectura 6 · Gobernar la información y la autonomía

*20 minutos · Autorizaciones, trazabilidad y decisión go/no-go*

El director quiere saber si los pedidos son rentables; un empleado quiere saber qué cajas preparar. Ambos pueden acceder al asistente, pero eso no implica que deban ver la misma información. La comodidad de una interfaz única no autoriza accesos indiscriminados.

RBAC (Role-Based Access Control) asigna permisos a roles; ABAC (Attribute-Based Access Control) considera atributos como contexto, departamento y clasificación del dato. El mínimo privilegio exige limitar el acceso a lo necesario para la función [S10]. Un asistente con credenciales técnicas no debe eludir los permisos del usuario. Aplica autorización en el servicio de acceso al dato y en el nivel de acciones; no la delegues únicamente al prompt. Separa lectura, propuesta y escritura. Un registro debe documentar la acción y las evidencias necesarias sin almacenar datos personales innecesariamente.

OWASP aborda la agencia excesiva como riesgo derivado de herramientas, autorizaciones y autonomía superiores a las necesarias [S11]. Un asistente que prepara un borrador de nota de abono no debería poder emitirla sin el control apropiado. La supervisión humana debe ser efectiva: información suficiente, tiempo, competencia y capacidad de detener el proceso. Un botón de confirmación a ciegas no es un control eficaz.

El RGPD, artículo 5.1.c–d, establece minimización y exactitud de los datos personales [S12]. Una arquitectura con fuentes autorizadas puede facilitar rectificaciones y limitar copias, pero no garantiza conformidad. Finalidad, base jurídica, conservación, seguridad y derechos requieren una evaluación específica. El artículo 10 del Reglamento de IA regula datos y gobernanza de datos para los sistemas de alto riesgo a los que se aplica; no impone indiscriminadamente la misma obligación a cada copiloto. La clasificación requiere examinar finalidad prevista, criterios del artículo 6 y anexos. El Reglamento (UE) 2026/1744 modifica el calendario: para las secciones 1–3 del capítulo III, 2 de diciembre de 2027 para sistemas de alto riesgo del artículo 6.2 y anexo III; 2 de agosto de 2028 para los del artículo 6.1 y anexo I. Otras obligaciones tienen fechas distintas [S13]. Consulta el texto aplicable y a un profesional cualificado para el caso concreto.

**Decisión.** Un proceso con alta puntuación de madurez puede seguir sin ser autorizable. Fuente no verificada, acceso no autorizado, ausencia de control de escrituras críticas e imposibilidad de reconstruir el resultado son condiciones de bloqueo en nuestro laboratorio. La puntuación es orientativa; no certifica seguridad. Un piloto acotado y de solo lectura con datos sintéticos o adecuadamente autorizados puede ser más apropiado que un despliegue operativo.

**Comprobación razonada.** Un empleado solicita al copiloto el margen por cliente sin autorización para verlo. El sistema debe denegar acceso sin revelar valores, registrar el acontecimiento según la política e indicar el canal autorizado. La capacidad técnica de responder no constituye autorización.

## Laboratorio · Enterprise Control Room

140 minutos. Trabajo individual o en grupos de 3–4. Utiliza exclusivamente el caso sintético o datos adecuadamente autorizados y minimizados. El laboratorio interactivo usa el caso sintético; puedes guardar opcionalmente tu contribución en el navegador para revisarla en el proyecto final.

| Fase | Minutos | Entregable |
|---|---:|---|
| 0. Análisis NASA, PHE y JPMorgan | 15 | Dato, interfaz, límites de evidencias, control propuesto |
| 1. Mapa AS-IS | 25 | Actividad, departamento, entrada/salida, herramientas, tiempos |
| 2. Diagnóstico y cuantificación | 20 | Registro de riesgos R/V/L/M/P/D/S, estimación y tres prioridades |
| 3. Diseño TO-BE | 30 | Data owner, SoR, identificadores, reglas y controles |
| 4. Pruebas de preparación y permisos | 30 | Cinco pruebas, con al menos una denegación y un dato ausente |
| 5. Decisión y hoja de ruta | 20 | Go/no-go justificado, acciones a 30/60/90 días, dosier |

Códigos originales mantenidos entre idiomas: R transcripción manual; V versión; L latencia; M dato ausente; P dependencia de una persona; D definición; S límite de la herramienta. Adición didáctica: A autorización. Un dato puede tener propietario y procedencia no demostrada: registra ambos por separado.

### Dosier y evaluación

Elabora mapa, tres riesgos prioritarios con evidencias, registro de fuentes autorizadas, cinco pruebas, matriz de roles y permisos, cálculo económico conciliado, decisión y hoja de ruta. Rúbrica propuesta (0–4 por criterio; puntuación = nivel/4 × peso): diagnóstico y mapa 20; cuantificación 15; arquitectura y responsabilidades 25; calidad de pruebas 15; gobernanza 15; hoja de ruta y justificación 10. Total 100. Superación didáctica: ≥75/100, al menos nivel 2 en todos los criterios y ninguna condición de bloqueo ignorada. Nivel 0: ausente; 1: genérico; 2: aplicado pero incompleto; 3: coherente y respaldado por evidencias; 4: completo con límites, excepciones y verificación. La evaluación final incluye diez escenarios con respuestas explicadas, crucigrama y devolución razonada (40 minutos). El cuestionario no sustituye la evaluación del dosier.

## Glosario profesional

| Término | Definición operativa |
|---|---|
| Silo | Perímetro informativo que obstaculiza una reutilización legítima |
| SSOT | Autoridad contextual de la versión válida |
| SoR | Sistema autorizado de registro de un dominio |
| MDM | Gobernanza de datos maestros e identidades |
| ERP / CRM / WMS / POS | Gestión de recursos / relaciones con clientes / almacén / punto de venta |
| OLTP / OLAP | Procesamiento transaccional / analítico |
| Lineage | Procedencia y transformaciones de los datos |
| Data contract | Acuerdo sobre esquema, semántica, restricciones y cambios |
| Data Owner / Steward / Custodian | Responsabilidad del dominio / cuidado operativo / custodia técnica |
| AS-IS / TO-BE | Proceso actual / proceso objetivo |
| Idempotencia | Repetición sin efectos indeseados adicionales |
| RAG | Generación aumentada mediante recuperación de información |
| RBAC / ABAC | Control de acceso basado en roles / atributos |
| Audit trail | Pista de acontecimientos y modificaciones |
| Readiness | Adecuación al caso de uso, no certificación |

## Fuentes y límites

Las fuentes sustentan los hechos específicos atribuidos. Arquitecturas, umbrales, cálculos, ejercicios y rúbricas son propuestas MANZO AI, no resultados de los estudios. Verificación web del 9 de diciembre de 2026; no se han examinado íntegramente todos los textos.

- **S1** NASA, Software Engineering Handbook, SWE-002: [unidades de impulso e intercambio de información](https://swehb.nasa.gov/spaces/7150/pages/16449822/SWE-002%2B-%2BSoftware%2BEngineering%2BInitiative). Fuente institucional.
- **S2** Public Health England, [comunicado sobre retrasos en la notificación, 4 de octubre de 2020](https://www.gov.uk/government/news/phe-statement-on-delayed-reporting-of-covid-19-cases). Fuente primaria; no demuestra el mecanismo de Excel.
- **S3** SEC, [News Digest, 19 de septiembre de 2013](https://www.sec.gov/news/digest/2013/dig091913.htm). Fuente institucional; no atribuye toda la pérdida a las hojas de cálculo. Informe original del grupo de trabajo localizado, no analizado íntegramente.
- **S4** DAMA International, [DMBOK](https://dama.org/learning-resources/dama-data-management-body-of-knowledge-dmbok/). Marco profesional; volumen completo no consultado.
- **S5** SAP, [historia 1972–1980](https://www.sap.com/about/company/history/1972-1980.html). Fuente de la empresa sobre su historia.
- **S6** T. H. Davenport, [Putting the Enterprise into the Enterprise System](https://hbr.org/1998/07/putting-the-enterprise-into-the-enterprise-system), HBR 1998. Artículo profesional; lectura integral pendiente.
- **S7** Hershey Foods, [Annual Report 2000, SEC](https://www.sec.gov/Archives/edgar/data/47111/000105394901500005/d70393.htm). Fuente societaria primaria.
- **S8** Gartner, [Lack of AI-Ready Data Puts AI Projects at Risk](https://www.gartner.com/en/newsroom/press-releases/2025-02-26-lack-of-ai-ready-data-puts-ai-projects-at-risk), 26 de febrero de 2025. Previsión comercial, no resultado medido.
- **S9** Moffatt v. Air Canada, 2024 BCCRT 149; [CanLII Blog, noviembre de 2026](https://blog.canlii.org/2026/11/) para importes; [resolución indicada en el material original](https://www.thesedonaconference.org/sites/default/files/meeting_paper/Moffet%20v%20AirCanada.pdf), pendiente de revisión integral. Verificación indirecta de importes.
- **S10** NIST, [mínimo privilegio](https://csrc.nist.gov/glossary/term/least_privilege); [SP 800-53 Rev. 5](https://doi.org/10.6028/NIST.SP.800-53r5). Referencia técnica, no obligación general de la UE.
- **S11** OWASP, [LLM03:2026 Excessive Agency](https://genai.owasp.org/llm2026/llm032026-excessive-agency/). Guía técnica comunitaria.
- **S12** [RGPD, Reglamento (UE) 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679), artículo 5. Fuente normativa.
- **S13** [Reglamento de IA, Reglamento (UE) 2024/1689 consolidado](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng) y [Reglamento (UE) 2026/1744](https://eur-lex.europa.eu/eli/reg/2026/1744/oj). Fuente normativa; aplicabilidad caso por caso.

### Registro de decisiones editoriales

Los dos adjuntos originales permanecen intactos. Se mantienen el caso del distribuidor y la variante de restauración (comanda → cocina/bar → almacén → caja) como transferencia del aprendizaje. Las cifras de Gartner sobre calidad, de Panko sobre hojas de cálculo y de SAP sobre mercado quedan excluidas del texto principal porque muestras, metodologías o formulaciones no están suficientemente estudiadas para este nivel. Las fuentes secundarias originales de Hershey y JPMorgan se sustituyen, para las afirmaciones utilizadas, por documentos institucionales o societarios. La localización e integración nativa se han probado automáticamente; quedan pendientes la revisión jurídica integral, revisión lingüística independiente, accesibilidad manual y pruebas con usuarios.

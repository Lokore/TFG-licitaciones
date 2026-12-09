<!--
BORRADOR DE TRABAJO - Pasada 1 (reestructuración según comentarios GB11-GB18 de la profesora).
Secciones reestructuradas en esta pasada: 7.2 (GB11, GB12), 8 "Tipo de investigación" y "Enfoque" (GB13-GB15),
8.1 fusionado con la antigua 8.2 por fases (GB16), figuras renumeradas (GB17), tareas y cronograma (GB18), cita del PTI en 8.1.2 (actualmente [42], tras retirar la referencia de Dean en la pasada de citas GB9/GB10).
El resto del contenido se copió sin cambios del PDF original. Los comentarios GB pendientes se dejan como
comentarios HTML "GBx (pendiente)" para las siguientes pasadas (redacción, citas y formato).
-->

**Universidad Nacional del Este**
**Facultad Politécnica**

**Anteproyecto de Trabajo Final de Grado**

**Carrera Análisis de Sistemas**
**Cátedra Trabajo Final de Grado I**

**Implementación de métodos multicriterio para la evaluación de licitaciones**

Por: ***Alex Rafael Benítez Patiño***
y ***Roger Iván Domínguez Agüero***

Profesor Orientador: **Ing. Mag. Jorge Luis Arrúa Ginés**

Profesor de la Cátedra: **Ing. MSc. Gabriela Matilde Bobadilla de Almada**

0973152159
alexrafaelbenitez@gmail.com

0973720964
indzrs2015@gmail.com

**Ciudad del Este, Alto Paraná - Paraguay**
2 de noviembre de 2026

---

# Índice

<!-- Índice regenerado a partir de los encabezados del borrador; los números de página deben regenerarse automáticamente en el procesador de textos. -->

1. Definición del problema
2. Delimitación del trabajo
3. Objetivos
   - 3.1 Objetivo general
   - 3.2 Objetivos específicos
4. Hipótesis
5. Fundamentación
6. Impacto de la Investigación
7. Marco teórico
   - 7.1. Conceptos e ideas fundamentales
     - 7.1.1. Análisis de decisiones multicriterio
       - 7.1.1.1. Evolución histórica
       - 7.1.1.2. Conceptos y fundamentos
       - 7.1.1.3. Características y tipos de métodos
         - 7.1.1.3.1. Teoría del valor multiatributo y modelo aditivo MAVT
         - 7.1.1.3.2. Proceso analítico jerárquico AHP
         - 7.1.1.3.3. Técnica de preferencia por semejanza con la solución ideal TOPSIS
         - 7.1.1.3.4. Método de compromiso VIKOR
         - 7.1.1.3.5. Métodos ELECTRE
         - 7.1.1.3.6. Métodos PROMETHEE
         - 7.1.1.3.7. Optimización multiobjetivo basada en el análisis de razones MOORA
     - 7.1.2. Conceptos relacionados con la problemática
       - 7.1.2.1. Contratación pública y licitación pública
       - 7.1.2.2. Pliego de bases y condiciones, oferta, evaluación y adjudicación
       - 7.1.2.3. Evaluación de ofertas y valor por dinero
       - 7.1.2.4. Escalas de valor y significado de las ponderaciones
       - 7.1.2.5. Inferencia de preferencias a partir de decisiones históricas
       - 7.1.2.6. Robustez y capacidad de representar preferencias
       - 7.1.2.7. Propiedades verificables del procedimiento de decisión
       - 7.1.2.8. Fundamentos para comparar la adecuación de los métodos
     - 7.1.3. Otros conceptos relevantes para el proyecto
       - 7.1.3.1. Marco normativo de la evaluación y adjudicación en Paraguay
         - 7.1.3.1.1. Ley N.º 2051/2003, de Contrataciones Públicas
         - 7.1.3.1.2. Ley N.º 7021/2022, de Suministro y Contrataciones Públicas
         - 7.1.3.1.3. Decreto N.º 2264/2024 y reglamentación de la evaluación
         - 7.1.3.1.4. Aplicación normativa a las adjudicaciones de 2023 a 2026
         - 7.1.3.1.5. Contrataciones del Parque Tecnológico Itaipu
       - 7.1.3.2. Información digital y registros de adjudicación
   - 7.2. Antecedentes
8. Método
   - 8.1. Especificaciones de diseño
     - 8.1.1. Diseño de la investigación
     - 8.1.2. Fase 1: Recopilación y preselección de los casos de estudio
     - 8.1.3. Fase 2: Extracción y verificación de los datos y las reglas
     - 8.1.4. Fase 3: Comparación y selección de los métodos multicriterio
     - 8.1.5. Fase 4: Especificación y diseño del prototipo web
     - 8.1.6. Fase 5: Desarrollo y verificación del prototipo web
     - 8.1.7. Fase 6: Preparación de la evaluación comparativa
     - 8.1.8. Fase 7: Ejecución de las pruebas
     - 8.1.9. Fase 8: Análisis y documentación de los resultados
   - 8.2. Cronograma de tareas
   - 8.3. Operacionalización de variables

Referencias bibliográficas

---

**Implementación de métodos multicriterio para la evaluación de licitaciones**

# 1. Definición del problema

La contratación pública constituye un mecanismo mediante el cual las instituciones del Estado adquieren bienes, servicios, consultorías y obras necesarios para el cumplimiento de sus funciones. Debido a que estos procedimientos involucran recursos públicos, la evaluación de las ofertas debe realizarse con criterios previamente establecidos, objetivos, verificables y transparentes. En Paraguay, la Ley N.º 7021/2022 regula el Sistema Nacional de Contrataciones Públicas y establece principios vinculados con la eficiencia, la imparcialidad, la transparencia y el valor por dinero [1]. El Decreto N.º 2264/2024 reglamenta dicha ley y establece disposiciones aplicables a los procedimientos de contratación [2].

En las contrataciones de bienes y servicios la evaluación puede considerar aspectos como el precio, la garantía, el soporte técnico y el plazo de entrega según lo establecido en el pliego. Es necesario distinguir los requisitos obligatorios que una oferta debe cumplir de los atributos que reciben una puntuación para comparar las ofertas admitidas. Cuando la evaluación combina varios criterios con distintas escalas y ponderaciones, puede abordarse como un problema de decisión multicriterio. Estudios sobre evaluación de licitaciones destacan la necesidad de definir con anticipación los criterios, sus ponderaciones y las reglas de puntuación, y muestran que los enfoques multicriterio pueden representar de forma estructurada las preferencias de la entidad compradora [3].

La elección del método también puede afectar el resultado de la evaluación. Determinados métodos relativos pueden producir cambios en el orden de las ofertas al agregarse o retirarse alternativas que no resultaban ganadoras, fenómeno conocido como inversión de orden [4]. Esta situación plantea la necesidad de comparar los métodos disponibles y establecer qué propiedades debe cumplir el procedimiento de evaluación. La selección de un método requiere, por tanto, examinar sus supuestos y limitaciones, explicar el significado de sus ponderaciones y verificar cómo se comporta ante cambios en las ofertas consideradas.

A partir de esta problemática se plantean las siguientes preguntas de investigación:

**Pregunta principal**

¿De qué manera la implementación de un prototipo web de soporte a la decisión basado en análisis multicriterio optimiza la decisión comparativa de ofertas en procesos de licitación pública en Paraguay?

**Preguntas secundarias**

1. ¿Cómo se estructuran los procedimientos de evaluación en los casos de estudio seleccionados y qué requisitos obligatorios, criterios, escalas de puntuación y ponderaciones deben representarse a partir de la información pública disponible?
2. ¿Cuáles son los métodos de decisión multicriterio más apropiados para ser utilizados como herramienta de apoyo a la toma de decisión en licitaciones públicas según los criterios de comparación establecidos?
3. ¿Cómo debe diseñarse e implementarse los métodos seleccionados en un prototipo web que garantice la correcta aplicación, reproducibilidad y trazabilidad de los resultados?
4. ¿Qué diferencias significativas en términos de tiempo de ejecución y porcentaje de errores de cálculo presenta la evaluación automatizada mediante prototipo web en comparación con la evaluación manual de las mismas reglas?

<!-- Párrafo de cierre exigido por la plantilla (ptfg_ieee.pdf). Redactado en la verificación final sintetizando solo contenido ya presente en las secciones 1, 2, 5 y 7.2; sin citas para no alterar el orden IEEE de primera aparición. Revisar redacción (tfg-writer-formal) y confirmar por los autores. -->
*Definición del problema: la evaluación de ofertas en licitaciones públicas del Paraguay que combinan varios criterios, escalas y ponderaciones depende del método utilizado para agregarlos, que puede alterar el orden de las ofertas, y su aplicación manual puede demandar tiempo, presentar errores de cálculo y dificultar la verificación de las puntuaciones asignadas. No se dispone de una comparación fundamentada de métodos multicriterio aplicada a casos documentados de estas contrataciones, ni de un prototipo web que aplique las reglas de los pliegos de forma reproducible y trazable, cuyo efecto sobre el tiempo de evaluación y los errores de cálculo, respecto de la aplicación manual de las mismas reglas, haya sido evaluado.*

# 2. Delimitación del trabajo

El estudio se centrará en la evaluación de ofertas de licitaciones realizadas en Paraguay, correspondientes a distintos sectores y objetos de contratación, con adjudicaciones fechadas entre 2023 y 2026. Se utilizará información disponible en el portal de la Dirección Nacional de Contrataciones Públicas (DNCP) y documentación de acceso público disponible en la página web de licitaciones del Parque Tecnológico Itaipu (PTI), cuyas contrataciones se rigen por un régimen propio, distinto del previsto en la Ley N.º 7021/2022. La cobertura de 2026 quedará determinada por la fecha de cierre de la recopilación documental.

Los casos de estudio se seleccionarán según la disponibilidad de pliegos, datos de las ofertas e informes que permitan reconstruir las condiciones de evaluación. Se considerarán casos con al menos dos ofertas admisibles y comparables, e información suficiente para aplicar los métodos multicriterio. En cada caso, la comparación se realizará entre ofertas que compitan por una misma unidad de adjudicación, de acuerdo con el ítem, lote o totalidad del llamado correspondiente. Se distinguirán los requisitos obligatorios de los criterios utilizados para valorar las ofertas.

La comparación se limitará a métodos de decisión multicriterio, que se elegirán según las características del problema y la información disponible. Se establecerán criterios de comparación para justificar la selección de los métodos que serán implementados en el prototipo web. Para los procedimientos elegidos se analizarán propiedades verificables y se determinarán las condiciones bajo las cuales se cumplen.

El desarrollo se limitará a un prototipo web que permita registrar ofertas, criterios y parámetros de evaluación, realizar los cálculos y consultar los datos y las reglas utilizados para obtener los resultados. Su evaluación se realizará con los casos que puedan reconstruirse y con escenarios controlados, identificados como tales. El prototipo web no abarcará la gestión completa de las contrataciones ni realizará adjudicaciones automáticas.

<!-- GB4 (pendiente, formato): Debe estar alineado justificado. -->

# 3. Objetivos

## 3.1 Objetivo general

Desarrollar un prototipo web de soporte a la decisión basado en métodos de análisis multicriterio para la evaluación comparativa de ofertas en procesos de licitación pública en Paraguay.

## 3.2 Objetivos específicos

1. Identificar las licitaciones a ser abarcadas para el estudio.
2. Identificar los requisitos obligatorios, criterios de evaluación, escalas, reglas de puntuación o ponderaciones, a partir de los documentos de los casos seleccionados.
3. Comparar métodos de decisión multicriterio mediante su aplicación a los casos seleccionados, para justificar la elección de los más adecuados según los criterios de comparación establecidos.
4. Definir la arquitectura y las herramientas tecnológicas necesarias para el desarrollo del prototipo web de soporte a la decisión.
5. Implementar un prototipo web para el apoyo a la toma de decisión en las licitaciones.
6. Evaluar el prototipo web mediante escenarios controlados, comprobando la correcta aplicación de los métodos, la reproducibilidad de los cálculos, la trazabilidad de los resultados y validación de expertos.

# 4. Hipótesis

La implementación de un prototipo web basado en métodos de decisión multicriterio, seleccionados mediante la comparación de métodos para la evaluación de ofertas, reduce el tiempo de evaluación y apoya la decisión humana en la elección de la mejor oferta con transparencia, trazabilidad y objetividad, en comparación con los métodos tradicionales manuales en contrataciones públicas del Paraguay con adjudicaciones publicadas durante el periodo 2023–2026.

# 5. Fundamentación

La contratación pública representa una parte significativa del gasto estatal: en los países de la Organización para la Cooperación y el Desarrollo Económicos (OCDE), su peso pasó del 11,8 % del producto interno bruto en 2007 al 12,9 % en 2021 [5]. En Paraguay, la Ley N.º 7021/2022 vincula la evaluación de las ofertas con los criterios previstos en los pliegos de bases y condiciones y con el valor por dinero [1], y su reglamentación exige criterios relacionados con el objeto contractual y ponderaciones relativas, salvo cuando la evaluación es exclusivamente por precio [2]. Cuando se combinan varios criterios con escalas y ponderaciones distintas, la selección de la oferta económicamente más ventajosa constituye un problema de decisión multicriterio [3], [6]. La aplicación manual de estas reglas puede demandar tiempo y presentar riesgos de errores de cálculo; las revisiones sobre la calidad de las hojas de cálculo señalan que la mayoría de las planillas utilizadas en aplicaciones empresariales importantes contienen errores que pueden afectar la toma de decisiones [7]. Por ello, resulta pertinente investigar la utilización de métodos de decisión multicriterio y su implementación mediante herramientas informáticas que contribuyan a mejorar la eficiencia, la precisión y la trazabilidad de los resultados.

**Justificación del problema:** La evaluación de ofertas mediante procedimientos manuales puede presentar dificultades relacionadas con el tiempo requerido para realizar los cálculos, la posibilidad de cometer errores [7] y la verificación de las puntuaciones asignadas, ya que conocer solo los porcentajes asignados a los criterios no describe el modelo completo de evaluación [8]. Estas dificultades adquieren relevancia cuando intervienen múltiples criterios con diferentes escalas y ponderaciones, porque la fórmula de puntuación elegida puede modificar la oferta seleccionada [9] y la incorporación o el retiro de una oferta no ganadora modifica las puntuaciones de las demás y puede invertir su orden [4]. Además, los métodos de decisión multicriterio presentan características y propiedades distintas, por lo que su selección requiere una comparación fundamentada que permita determinar su adecuación al problema [10], [11]. La presente investigación responde a este problema de la siguiente manera: comparará métodos multicriterio aplicados a casos documentados, seleccionará los más adecuados para representar las reglas de los pliegos e implementará un prototipo web que automatice los cálculos y vincule cada resultado con sus datos de origen y evidencias documentales. La digitalización de los procedimientos de contratación se asocia con procedimientos más ágiles y con un mejor seguimiento, porque el proceso queda registrado digitalmente [12]. Con ello, se busca reducir el tiempo de evaluación y los errores de cálculo respecto de la aplicación manual de las mismas reglas, considerando contrataciones de distintos sectores del Paraguay, registradas en el portal de la DNCP y en la página web de licitaciones del PTI, con adjudicaciones publicadas durante el periodo 2023–2026.

**Revisión de literatura:** Diversas investigaciones han abordado la aplicación de métodos multicriterio en la evaluación de ofertas. En una revisión de estudios sobre la selección de la oferta económicamente más ventajosa en la contratación pública de obras, el proceso analítico jerárquico se identificó como una de las técnicas más empleadas en ese ámbito [6]. Un modelo de función de valor aditiva construido con el personal de compras capta las preferencias de la entidad compradora de manera más confiable y transparente que los modelos basados en fórmulas de puntuación [3]. Determinadas reglas de evaluación pueden generar inversiones en el orden de las ofertas [4]. Por su parte, se han desarrollado fundamentos para seleccionar métodos multicriterio considerando las características y necesidades del problema de decisión [10], [13]. Asimismo, la divulgación de los modelos de evaluación es importante para favorecer la transparencia [8]. Estos antecedentes proporcionan fundamentos para comparar métodos y justificar su selección; sin embargo, no determinan directamente su adecuación a las contrataciones públicas del Paraguay ni comprueban las mejoras que podría proporcionar su implementación informática respecto de la aplicación manual de las mismas reglas.

<!-- GB9/GB10 aplicados: todas las citas narrativas "Autor [n]" del cuerpo se reformularon a formato IEEE numérico, con la cita al final de la oración. -->

**Pertinencia social, científica y tecnológica:** En el ámbito social, la investigación busca contribuir a la transparencia de la evaluación de ofertas mediante resultados verificables y respaldados por evidencias documentales, en línea con la importancia de divulgar el modelo completo de evaluación [8]. En el ámbito científico, aportará una comparación de métodos de decisión multicriterio, considerando sus características, propiedades y adecuación al problema de evaluación de ofertas, con el propósito de justificar la selección de los métodos que serán implementados, siguiendo las orientaciones que vinculan la elección del método con las características del problema [10], [13]. En el ámbito tecnológico, se desarrollará un prototipo web que permita automatizar los cálculos y la clasificación de las ofertas, respetando los requisitos obligatorios, las escalas de puntuación y las ponderaciones establecidos en los pliegos de bases y condiciones, y aprovechando la eficiencia y el seguimiento asociados a la digitalización de las contrataciones [12]. La evaluación del prototipo web permitirá determinar si su utilización reduce el tiempo de evaluación y los errores de cálculo respecto del procedimiento manual, así como verificar si la vinculación de los resultados con sus datos de origen y evidencias documentales mejora la trazabilidad de las puntuaciones asignadas a cada oferta.

# 6. Impacto de la Investigación

**Impacto individual.** Los beneficiarios potenciales serán los profesionales que participan en la evaluación de ofertas en las instituciones públicas del Paraguay y en el PTI. Antes del proyecto, cuando las reglas de puntuación se aplican de forma manual, los evaluadores realizan operaciones repetitivas expuestas a errores de cálculo, como ocurre con las planillas utilizadas en decisiones importantes [7]. Después del proyecto, el prototipo web permitirá registrar los datos de las propuestas, aplicar las reglas de puntuación y consultar los resultados de manera organizada; se espera que la automatización reduzca el tiempo dedicado a operaciones repetitivas y disminuya los errores de cálculo respecto de la aplicación manual de las mismas reglas. Asimismo, la posibilidad de consultar el origen de cada puntuación facilitará la revisión del trabajo realizado y la identificación de discrepancias, lo que permitiría dedicar mayor atención al análisis técnico y documental de las ofertas, manteniendo la responsabilidad y el juicio de los evaluadores.

**Impacto institucional.** Antes del proyecto, reconstruir una evaluación puede requerir reunir documentos de distintas fuentes y repetir cálculos cuyos parámetros no siempre quedan registrados junto con los resultados. Después del proyecto, las dependencias responsables de las contrataciones podrán contar con una referencia tecnológica para organizar y revisar la información utilizada en la evaluación: el registro de criterios, ponderaciones, evidencias y resultados intermedios facilitará la reconstrucción del procedimiento y la comprobación de los cálculos. Los procesos de contratación registrados digitalmente favorecen el seguimiento bajo estándares de auditoría [12], y especificar el modelo completo de evaluación, incluidas sus reglas de puntuación, hace comprensible la valoración de las ofertas [8].

La investigación también proporcionará evidencia sobre las posibilidades y limitaciones de automatizar las reglas de los pliegos en los casos seleccionados. La correcta aplicación de los métodos, la reproducibilidad de los cálculos y la trazabilidad de los resultados constituirán elementos para valorar una futura adaptación del prototipo web a procedimientos institucionales. Su contribución se concentrará en apoyar la evaluación de ofertas; la decisión administrativa de adjudicación continuará correspondiendo a las autoridades competentes.

**Impacto social.** Antes del proyecto, los oferentes y la ciudadanía pueden conocer el resultado de la adjudicación y los porcentajes asignados a los criterios, información que por sí sola no describe el modelo completo de evaluación [8]. Después del proyecto, la vinculación entre la información presentada, los criterios del pliego y las puntuaciones obtenidas podrá contribuir a explicar cómo se construye la clasificación de las ofertas, de modo que sus fundamentos puedan identificarse y verificarse con mayor facilidad. En una eventual aplicación institucional, esta capacidad podría facilitar la rendición de cuentas y la revisión de las decisiones, dentro de las condiciones de acceso a la información correspondientes, sin atribuir al prototipo web una eliminación automática de la discrecionalidad o de las irregularidades.

**Impacto en la comunidad de investigación.** Antes del proyecto, los antecedentes revisados ofrecen orientaciones generales para seleccionar métodos según las necesidades de la decisión [10], [13], pero no una comparación documentada de métodos multicriterio aplicada a las contrataciones paraguayas (véase el apartado 7.2). Después del proyecto, los estudiantes, docentes e investigadores interesados en análisis de decisiones y sistemas de información dispondrán de esa comparación documentada, y la justificación de la elección permitirá reconocer qué características del problema, datos y supuestos respaldan la utilización de los métodos seleccionados.

Además, el estudio aportará casos reconstruidos a partir de documentación pública, escenarios controlados y comprobaciones de las propiedades de los procedimientos elegidos. Estos materiales, junto con el prototipo web y los resultados de su evaluación, podrán servir como referencia para futuras investigaciones sobre automatización, reproducibilidad y trazabilidad. Su utilidad consistirá en ofrecer un procedimiento documentado que otros investigadores puedan examinar, reproducir o adaptar.

El impacto se evaluará dentro del alcance académico del proyecto, utilizando casos con adjudicaciones publicadas durante el periodo 2023–2026. Los beneficios institucionales y sociales más amplios dependerán de una posterior adaptación y validación del prototipo web en condiciones reales de uso.

# 7. Marco teórico

## 7.1. Conceptos e ideas fundamentales

### 7.1.1. Análisis de decisiones multicriterio

#### 7.1.1.1. Evolución histórica

El desarrollo del análisis multicriterio comprende distintas formas de representar preferencias cuando una decisión involucra varios atributos. En 1979 se estudiaron las funciones de valor multiatributo bajo certeza y las condiciones que permiten determinadas formas de representación [14]. En 1982 se propuso el método UTA para estimar funciones aditivas a partir de un orden de referencia [15].

En 1985 se desarrolló PROMETHEE mediante comparaciones entre alternativas y funciones de preferencia [16]. Posteriormente, en 1990, se sistematizó el proceso analítico jerárquico mediante la descomposición del problema y las comparaciones por pares [17]. Estas propuestas muestran la coexistencia de distintas formas de comparar alternativas y representar preferencias.

En 1991 se expusieron los fundamentos de la relación de sobreclasificación y de los métodos ELECTRE [18]. Esta línea admite que la información disponible no siempre permite establecer una preferencia completa entre todas las alternativas. Por tanto, la evolución del campo no puede describirse como el reemplazo de un método antiguo por otro necesariamente superior; las distintas propuestas responden a formas diferentes de expresar y combinar preferencias.

En 2006 se propuso MOORA, basado en el análisis de razones entre los desempeños de las alternativas [19]. En 2008 se amplió la perspectiva de la inferencia de funciones aditivas al considerar el conjunto de funciones compatibles con la información de preferencia [20]. Posteriormente, en 2018, se incorporaron funciones marginales polinómicas y splines [21]. Estas contribuciones muestran que las preferencias también pueden estudiarse a partir de decisiones observadas; sin embargo, como se expone en el apartado 7.1.2.5, su aplicación a adjudicaciones históricas presenta limitaciones.

En 2020 se organizaron las características de los métodos mediante una taxonomía orientada a su selección [10]. Para el presente trabajo, esta evolución fundamenta una comparación que considere el tipo de información exigida, la representación de preferencias y las propiedades del resultado. La antigüedad, la frecuencia de uso o la complejidad de un método no constituyen, por sí solas, razones suficientes para adoptarlo.

#### 7.1.1.2. Conceptos y fundamentos

La perspectiva de las funciones de valor analiza la representación numérica de preferencias y diferencias de valor entre alternativas descritas por varios atributos [14]. La perspectiva de la sobreclasificación, en cambio, plantea relaciones que permiten valorar si existen argumentos suficientes para considerar que una alternativa es al menos tan buena como otra, admitiendo limitaciones de la información [18]. La diferencia conceptual consiste en que una representación numérica global y una relación de sobreclasificación no expresan necesariamente la misma estructura de preferencias.

La elección de un método se vincula con las características del problema, la información disponible y las preferencias que se busca representar [13]. Esta relación puede desarrollarse mediante una clasificación más detallada de los problemas y de las capacidades de los métodos [10]. A partir de estas perspectivas, en este trabajo se entiende el análisis de decisiones multicriterio como un conjunto de enfoques para estructurar alternativas, criterios y preferencias, y obtener resultados cuya interpretación depende de los supuestos de cada modelo.

Una alternativa es una opción sometida a comparación; un criterio expresa una dimensión relevante para evaluarla, y su desempeño es el valor observado en esa dimensión. En el contexto del estudio, las ofertas constituyen alternativas únicamente dentro del ámbito en que efectivamente compiten. Dos adjudicaciones distintas no convierten automáticamente a sus ofertas en opciones intercambiables. La comparación exige correspondencia entre el objeto solicitado, las condiciones de evaluación y la unidad a la que se refiere la decisión.

Asimismo, debe distinguirse entre el resultado matemático y la decisión administrativa. Una clasificación multicriterio expresa una preferencia bajo criterios y parámetros definidos. La adjudicación incorpora el procedimiento aplicable, la admisibilidad de las ofertas y la decisión documentada de la autoridad. En consecuencia, la coincidencia entre una clasificación y el adjudicatario constituye información sobre compatibilidad con el resultado observado, pero no demuestra por sí misma que se haya reconstruido todo el procedimiento de decisión.

#### 7.1.1.3. Características y tipos de métodos

La distinción entre selección, ordenamiento y clasificación en categorías es relevante para interpretar los resultados. Escoger una alternativa, ordenar varias ofertas y asignarlas a categorías son problemas diferentes. Las taxonomías y orientaciones disponibles para la selección de métodos muestran que la adecuación de un método depende, entre otros elementos, de esta correspondencia entre problema y resultado [10], [13]. Por ello, la comparación de métodos para adjudicaciones debe concentrarse en su capacidad para sustentar la evaluación y el ordenamiento de ofertas.

<!-- Referencia cruzada actualizada por la reestructuración de 8.1 en 8 fases (antes: "apartados 8.1.4 y 8.1.5"; la comparación y la selección quedaron en 8.1.4, Fase 3). -->
Los métodos que se presentan en los apartados siguientes no constituyen la totalidad de los métodos multicriterio existentes: un solo sistema de recomendación permite elegir entre más de 200 métodos [11]. Se trata de una introducción a algunos de los métodos que podrían ser estudiados, elegidos por su difusión en la literatura y por representar enfoques distintos de agregación. Esta selección no restringe la comparación prevista en el apartado 8.1.4, que podrá incorporar otros métodos si las características de los casos lo justifican.

En este marco se desarrollan MAVT, AHP, TOPSIS, VIKOR, ELECTRE, PROMETHEE y MOORA. Su inclusión permite contrastar funciones de valor, prioridades jerárquicas, proximidad a referencias ideales, relaciones de sobreclasificación y análisis de razones. UTA y UTA-splines se estudian posteriormente como procedimientos para inferir funciones aditivas. Esta separación evita presentar una familia de modelos y un procedimiento de estimación de sus parámetros como si necesariamente fueran competidores independientes.

##### 7.1.1.3.1. Teoría del valor multiatributo y modelo aditivo MAVT

La teoría del valor multiatributo, denominada MAVT por su expresión inglesa Multi-Attribute Value Theory, proporciona un marco para representar preferencias sobre alternativas caracterizadas por varios atributos. Sus fundamentos bajo certeza comprenden las condiciones que permiten determinadas formas de representación de esas preferencias [14]. Un enfoque de análisis multicriterio basado en valor se ha aplicado, además, a la selección de la oferta económicamente más ventajosa [3]. La pertinencia de este último antecedente reside en vincular la construcción del modelo con el significado de la evaluación de ofertas, y no solamente con una operación aritmética sobre datos.

En una representación aditiva, cada desempeño se transforma mediante una función de valor marginal y las contribuciones se agregan con ponderaciones. Su expresión habitual puede escribirse como sigue:

V(a) = Σⱼ₌₁ᵐ wⱼ · vⱼ(xⱼ(a)),   wⱼ ≥ 0,   Σⱼ₌₁ᵐ wⱼ = 1.

En esta expresión, V(a) es el valor global de la alternativa a; m, el número de criterios; xⱼ(a), su desempeño en el criterio j; vⱼ, la función de valor correspondiente; y wⱼ, su ponderación. Con funciones marginales normalizadas entre cero y uno, el peso representa la contribución del cambio entre los niveles de referencia definidos. La interpretación de las ponderaciones depende de su función dentro de la regla de agregación [22]. La suma ponderada de desempeños transformados linealmente constituye un caso particular de esta representación aditiva.

La agregación aditiva permite compensaciones: una pérdida de valor en un criterio puede equilibrarse con una ganancia en otro. Esta propiedad requiere justificación sustantiva. Una condición obligatoria de admisibilidad no puede transformarse, sin fundamento, en una desventaja compensable. Tampoco basta afirmar que los criterios son distintos para justificar la aditividad; deben examinarse las condiciones de representación y las interacciones entre atributos [14].

Para esta investigación, su principal interés reside en que las contribuciones de cada criterio pueden hacerse explícitas y sus propiedades pueden analizarse algebraicamente. Su principal dificultad es la fundamentación de las funciones de valor y de los pesos. Un cálculo transparente con parámetros arbitrarios continúa siendo una evaluación débilmente sustentada. La conveniencia de MAVT depende, por tanto, de que las compensaciones sean defendibles y de que la información documental permita justificar o acotar sus parámetros.

##### 7.1.1.3.2. Proceso analítico jerárquico AHP

El proceso analítico jerárquico, AHP, estructura el problema en niveles y utiliza comparaciones por pares para obtener prioridades. Su formulación comprende la descomposición jerárquica del problema y la síntesis de prioridades [17]. Desarrollos posteriores precisan el papel de los juicios y de su consistencia [23]. Su aportación conceptual consiste en hacer explícitas comparaciones que pueden resultar difíciles de expresar directamente como ponderaciones de un conjunto completo de criterios.

En el ámbito de la contratación pública, se han estudiado modelos AHP para seleccionar la oferta económicamente más ventajosa y se los ha contrastado con una suma ponderada [24]. El antecedente demuestra una aplicación del enfoque, pero no permite concluir que las prioridades obtenidas en un caso puedan trasladarse a otras instituciones o adquisiciones. La interpretación de las comparaciones depende de los criterios, las alternativas y los juicios que originaron las matrices.

La consistencia de una matriz expresa coherencia interna entre comparaciones; no acredita que los juicios correspondan a las preferencias de quienes realizaron una adjudicación histórica. Para el ámbito de este trabajo, la dificultad central de AHP es disponer de esas comparaciones cuando no resulta viable consultar a los evaluadores. Construir una matriz a partir de pesos previamente supuestos reproduciría dichos supuestos, sin aportar evidencia independiente. Su consideración comparativa resulta útil para examinar la estructuración del problema, pero su aplicación requiere justificar documentalmente el origen de los juicios.

##### 7.1.1.3.3. Técnica de preferencia por semejanza con la solución ideal TOPSIS

TOPSIS ordena alternativas mediante su proximidad relativa a una solución ideal positiva y su alejamiento de una solución ideal negativa. El procedimiento de TOPSIS incluye la normalización de la matriz de decisión, su ponderación y el cálculo de distancias a las soluciones ideales [25]. Aunque TOPSIS y VIKOR comparten el uso de referencias ideales, su comparación muestra que ello no implica emplear el mismo criterio de compromiso [26].

Su ventaja operativa es que, una vez especificados los parámetros, permite trabajar directamente con una matriz de desempeños. Sin embargo, una distancia geométrica no constituye automáticamente una medida de valor económico. En la formulación que pondera coordenadas y después calcula distancias euclidianas, los pesos intervienen dentro de términos elevados al cuadrado. En consecuencia, asignar a TOPSIS los mismos números utilizados como pesos de una suma aditiva no garantiza que las compensaciones entre criterios tengan el mismo significado, dado que la interpretación de los pesos depende de la regla de agregación en que intervienen [22].

Para las licitaciones, TOPSIS ofrece un contraste pertinente frente a la agregación de valor. Su utilización exige precisar la variante y la forma de obtener los puntos de referencia. Cuando estos se calculan a partir de las ofertas participantes, la incorporación o eliminación de una oferta puede cambiar la geometría del problema. La sencillez del cálculo no elimina la necesidad de justificar la normalización, los pesos ni la interpretación de las distancias.

##### 7.1.1.3.4. Método de compromiso VIKOR

VIKOR busca una solución de compromiso considerando simultáneamente la utilidad de grupo (una medida agregada de separación respecto del ideal) y el arrepentimiento individual (la mayor desventaja ponderada en un criterio) [26]. Su relación con los métodos de sobreclasificación se examinó en un desarrollo posterior [27]. El enfoque introduce un parámetro que regula el equilibrio entre el comportamiento global y la atención a la desventaja individual más significativa.

La presencia de ambas medidas puede ser relevante cuando se pretende evitar que un desempeño global favorable oculte una desventaja pronunciada. No obstante, esa desventaja no equivale a una causa jurídica de exclusión. Además, VIKOR establece condiciones para aceptar una solución de compromiso, de modo que el primer lugar de un indicador no siempre representa una recomendación única [27]. La interpretación del resultado exige conservar estas condiciones y explicar el significado del parámetro de compromiso.

Dentro de la delimitación del estudio, VIKOR permite examinar una forma de equilibrio diferente de la suma de valor y de la cercanía relativa utilizada por TOPSIS. Su limitación práctica consiste en que exige justificar una preferencia adicional sobre cómo equilibrar las medidas. Si los expedientes históricos no permiten fundamentar esa preferencia, fijarla de manera convencional incorporaría una decisión del investigador que debe distinguirse de la información efectivamente observada.

##### 7.1.1.3.5. Métodos ELECTRE

ELECTRE designa una familia de métodos basados en relaciones de sobreclasificación, cuyas principales características y extensiones se han sistematizado en la literatura [28]. En términos generales, una alternativa sobreclasifica a otra cuando existen argumentos suficientes para considerar que es al menos tan buena como ella y no existe ninguna razón de peso que refute esa afirmación [18]. Los métodos ELECTRE concretan esta idea mediante una condición de concordancia, referida a los criterios que respaldan la afirmación, y una condición de no discordancia, referida a la ausencia de una oposición demasiado fuerte en los criterios restantes [18], [28]. Esta lógica permite representar situaciones en las que una ventaja en algunos criterios no compensa sistemáticamente una desventaja en otros.

Las variantes responden a problemas distintos. ELECTRE III se orienta al ordenamiento e incorpora umbrales para representar diferencias de desempeño, mientras que los métodos ELECTRE TRI se dirigen a la asignación de alternativas a categorías [28]. En consecuencia, una evaluación comparativa debe identificar la variante concreta. Hablar de ELECTRE como un procedimiento único impide establecer con precisión sus entradas, salidas y propiedades.

Su pertinencia para las licitaciones depende de que existan razones para representar límites a la compensación y diferencias que no puedan interpretarse únicamente mediante una suma. La dificultad es fundamentar umbrales y reglas de discordancia con información histórica. Además, la incomparabilidad entre ofertas puede ser un resultado legítimo del modelo, aunque el procedimiento administrativo finalmente registre un adjudicatario. Un veto matemático requiere una interpretación propia y no sustituye la verificación de los requisitos de admisibilidad del pliego.

##### 7.1.1.3.6. Métodos PROMETHEE

PROMETHEE emplea funciones que traducen las diferencias de desempeño entre dos alternativas en grados de preferencia [16]. La comparación agregada se resume mediante flujos: PROMETHEE I permite un orden parcial, mientras que PROMETHEE II utiliza el flujo neto para producir un preorden completo; estas metodologías cuentan, además, con numerosos desarrollos y aplicaciones [29]. Esta amplitud impide suponer una única configuración válida para todos los problemas.

Su ventaja es la posibilidad de modelar cómo cambia la preferencia ante diferencias pequeñas o grandes en un criterio. Esta flexibilidad también supone una exigencia: deben justificarse las funciones de preferencia, sus parámetros y las ponderaciones. La elección de una función por conveniencia computacional no explica por qué representa adecuadamente las comparaciones de ofertas. El orden completo que proporciona PROMETHEE II facilita la lectura, pero no elimina las decisiones de modelación que lo originan.

Para este estudio, PROMETHEE representa una alternativa intermedia entre la valoración agregada y las comparaciones de sobreclasificación que admiten resultados parciales. Su dificultad, al igual que en ELECTRE, reside en recuperar parámetros significativos desde los registros. Asimismo, los flujos se calculan con relación a las demás alternativas del conjunto; por tanto, la estabilidad frente a cambios en los participantes debe examinarse y no atribuirse al método de manera automática.

##### 7.1.1.3.7. Optimización multiobjetivo basada en el análisis de razones MOORA

El método MOORA, por su expresión inglesa Multi-Objective Optimization on the basis of Ratio Analysis, fue propuesto para la optimización multiobjetivo con alternativas discretas [19]. En su sistema de razones, cada desempeño se divide por la raíz cuadrada de la suma de los cuadrados de los desempeños de todas las alternativas en ese criterio, de modo que los valores normalizados quedan entre cero y uno; luego, las razones normalizadas se suman en los criterios que se busca maximizar y se restan en los que se busca minimizar [19]. El enfoque se complementa con un punto de referencia, que toma el mejor valor de cada criterio y ordena las alternativas mediante la métrica min-max de Tchebycheff [19].

La extensión MULTIMOORA combina el sistema de razones, el punto de referencia y una forma multiplicativa completa [30]. La ventaja operativa del método es la sencillez del cálculo y la posibilidad de trabajar directamente con la matriz de desempeños, sin exigir juicios de comparación por pares.

Para las licitaciones, MOORA ofrece un contraste frente a la agregación de valor. Sin embargo, al igual que en TOPSIS, la normalización depende del conjunto de ofertas participantes: la incorporación o el retiro de una oferta modifica los denominadores y puede alterar el orden de las restantes, por lo que la estabilidad frente a cambios en las alternativas debe examinarse. Además, la formulación original agrega las razones normalizadas sin ponderaciones explícitas [19]; por ello, aplicar los pesos establecidos en un pliego requiere especificar una variante ponderada y justificar el significado de esos pesos.

### 7.1.2. Conceptos relacionados con la problemática

#### 7.1.2.1. Contratación pública y licitación pública

La contratación pública comprende las actuaciones mediante las cuales las instituciones estatales adquieren bienes o contratan servicios y obras para atender sus necesidades. Puede estudiarse como un sistema que articula políticas, regulación, autorización de recursos, operaciones y retroalimentación [31]. Esta perspectiva permite distinguir la función pública de abastecimiento de una operación aislada de compra: las decisiones se desarrollan dentro de reglas institucionales y presupuestarias.

La licitación pública es un procedimiento competitivo de selección de ofertas. La Ley N.º 7021/2022, en su artículo 34, distingue la licitación pública de la licitación de menor cuantía según el monto estimado [1]. Por tanto, contratación pública designa un ámbito más amplio que licitación pública; ambos términos no deben emplearse como sinónimos al interpretar los registros administrativos.

Para el estudio de licitaciones de distintos sectores, esta distinción permite separar el objeto contratado del procedimiento utilizado para seleccionarlo. La pertenencia a un sector describe el contenido de la contratación, mientras que su modalidad identifica las reglas procedimentales aplicables. El análisis multicriterio se sitúa dentro de este contexto: representa la comparación entre ofertas, pero no define por sí mismo qué procedimiento administrativo corresponde.

#### 7.1.2.2. Pliego de bases y condiciones, oferta, evaluación y adjudicación

El pliego de bases y condiciones reúne los requisitos del llamado y las reglas para presentar y evaluar las propuestas. La Ley N.º 2051/2003, en su artículo 20, contemplaba la descripción del objeto, las exigencias de participación y los criterios de evaluación [32]. En el régimen de la Ley N.º 7021/2022, el artículo 45 exige bases claras, objetivas e imparciales [1]. Conceptualmente, el pliego constituye la referencia documental para conocer qué características se requieren y cómo intervienen en la decisión.

La oferta es la propuesta técnica y económica presentada por un participante, componentes reconocidos en el artículo 24 de la Ley N.º 2051/2003 [32]. La evaluación examina su cumplimiento y determina su posición conforme a las reglas del procedimiento. El Decreto N.º 2264/2024, en su artículo 75, diferencia la evaluación por múltiples criterios de la basada en precio y contempla la verificación de requisitos antes de proponer una adjudicación [2]. Para la representación multicriterio, se distinguen así las condiciones de admisibilidad de los atributos utilizados para comparar ofertas admisibles.

La adjudicación es el acto administrativo que selecciona al oferente con quien se formalizará el contrato, según la definición del artículo 3 de la Ley N.º 7021/2022 [1]. En el presente trabajo, las adjudicaciones registradas durante 2023 a 2026 constituyen el resultado decisorio de interés. Su registro permite identificar una selección administrativa, pero no acredita por sí solo la ejecución satisfactoria de lo ofrecido. Esta precisión delimita el significado del resultado histórico utilizado en la comparación de métodos.

#### 7.1.2.3. Evaluación de ofertas y valor por dinero

Los métodos de evaluación de ofertas se han estudiado desde la relación entre precio y calidad [33], y la selección de la oferta económicamente más ventajosa se ha abordado mediante análisis multicriterio [3]. Ambas perspectivas permiten comprender que el precio ofrecido y el valor atribuido a las características de una oferta son conceptos relacionados, pero distintos. El valor por dinero no queda determinado por sumar una variable monetaria y otras variables sin una regla de interpretación.

La fórmula de puntuación elegida puede modificar el resultado de la selección [9], y la transparencia de la evaluación se ha relacionado con la divulgación del modelo completo [8]. Para el presente trabajo, estos aportes sustentan una definición de la evaluación como un procedimiento compuesto por requisitos, criterios, escalas, parámetros y reglas de agregación. Publicar o reconstruir solo los porcentajes asignados a los criterios no describe el modelo completo.

En cada sector, la pertinencia de un atributo depende del objeto de la licitación y del contenido del expediente. No corresponde presuponer un conjunto universal de criterios ni limitar el campo a un tipo de bien o servicio. Una característica ofrecida y documentada puede integrar la evaluación hasta la adjudicación; su cumplimiento efectivo posterior pertenece a otra etapa. Esta distinción conserva el alcance temporal y evita atribuir a los datos de adjudicación evidencia sobre resultados de ejecución.

#### 7.1.2.4. Escalas de valor y significado de las ponderaciones

La transformación de los desempeños merece atención porque vincula las unidades originales con el resultado agregado. Una función de valor expresa cómo se valora una variación del atributo; una normalización modifica su escala numérica. Ambas operaciones pueden coincidir en una formulación particular, pero no son equivalentes por definición. El análisis comparativo de fórmulas de puntuación [9] y el enfoque basado en funciones de valor [3] permiten advertir que diferentes transformaciones pueden producir distintas relaciones entre precio y calidad.

De la expresión aditiva se deduce que un peso aislado es insuficiente para interpretar la contribución de un criterio. Si se modifica el intervalo de referencia o la función marginal, cambia la contribución asociada a una diferencia física, aun cuando se conserve el mismo peso. Por consiguiente, comparar porcentajes entre licitaciones solo resulta significativo cuando también se conocen las escalas y sus referencias. La interpretación económica exige relacionar variaciones de desempeño con cambios de valor, no atribuir importancia absoluta a un número separado del modelo.

Esta observación también afecta la comparación entre métodos. Las reglas de agregación determinan distintas interpretaciones de los pesos [22]. Un coeficiente utilizado en una suma de valor, una distancia ponderada o un índice de concordancia cumple funciones diferentes. La igualdad numérica de los coeficientes no asegura igualdad de preferencias. En el presente estudio, el análisis de los pesos debe abarcar su origen y significado, además de sus valores. Cuando el pliego ya define parámetros, estos constituyen evidencia documental distinta de los parámetros inferidos por el investigador.

#### 7.1.2.5. Inferencia de preferencias a partir de decisiones históricas

La desagregación de preferencias parte de comparaciones globales conocidas y busca parámetros que las representen. El método UTA recurre a programación lineal para obtener funciones marginales aditivas compatibles con un orden de referencia [15]. Su relevancia consiste en que la información de entrada puede expresarse como comparaciones entre alternativas, sin exigir que el decisor proporcione directamente todas las ponderaciones y funciones de valor.

El traslado de esta idea a adjudicaciones históricas requiere una distinción. Un orden de referencia expresado por un decisor no es idéntico a un registro administrativo de adjudicación. Para interpretar que el adjudicatario fue preferido a otra oferta, debe existir evidencia de que ambas pertenecían al mismo conjunto de comparación y que la alternativa no adjudicada era admisible. La exclusión por incumplimiento no informa, por sí sola, sobre una compensación entre precio y calidad. Tampoco puede inferirse el orden completo de los no adjudicatarios a partir de conocer únicamente al ganador.

Si las funciones de valor estuvieran fijadas, una preferencia observada por la oferta a sobre la oferta b impondría una desigualdad entre sus valores agregados. Esa desigualdad restringe los pesos, pero normalmente no determina una solución única. Si también se desconocen las funciones marginales, aumenta el conjunto de explicaciones posibles. Por ello, el resultado de la inferencia debe interpretarse como parámetros compatibles con la evidencia y con los supuestos del modelo, no como la recuperación automática de los pesos verdaderos utilizados por los evaluadores.

UTA-splines amplía la representación de las funciones marginales mediante tramos polinómicos con restricciones de monotonía, formulados mediante programación semidefinida, y se ha comparado con aproximaciones lineales por tramos [21]. Para esta investigación, la flexibilidad adicional es pertinente si la información sustenta relaciones no lineales. No constituye una razón suficiente para adoptar una formulación más compleja cuando pocas comparaciones documentadas dejan numerosas funciones igualmente compatibles.

La inferencia conjunta de varias adjudicaciones presupone, además, que tenga sentido compartir una estructura de preferencias. El hecho de que las contrataciones pertenezcan a un mismo sector o a los años 2023 a 2026 no demuestra esa homogeneidad. La interpretación de los parámetros debe conservar su relación con el objeto contractual, los criterios y las reglas documentadas. Esta condición es conceptual y no implica establecer aquí una nueva delimitación material del trabajo.

<!-- Referencia cruzada actualizada por la reestructuración de 8.1 en 8 fases (antes: "apartado 8.1.5"; el contenido correspondiente pasó a 8.1.4, Fase 3). -->
Por estas razones, en el presente trabajo las ponderaciones no se estimarán a partir del adjudicatario, sino que se tomarán de las reglas documentadas en los pliegos, conforme se establece en el apartado 8.1.4.

#### 7.1.2.6. Robustez y capacidad de representar preferencias

La regresión ordinal robusta distingue entre la preferencia necesaria, sostenida por todas las funciones compatibles, y la preferencia posible, sostenida por al menos una de ellas [20]. Para evaluar funciones aditivas en procedimientos de desagregación se han estudiado, además, medidas de expresividad y de robustez [34]. Estos enfoques permiten separar la capacidad de ajustar comparaciones conocidas de la fuerza con que la información disponible respalda una conclusión.

Una función flexible puede reproducir más comparaciones sin que ello garantice una interpretación estable fuera de las observaciones utilizadas. Inversamente, varias funciones compatibles pueden sostener la misma preferencia entre dos ofertas, aunque sus parámetros sean distintos. Para el presente trabajo, la robustez se entiende como la persistencia de una conclusión dentro de un conjunto explícito de parámetros o funciones admisibles. No debe confundirse con afirmar que una decisión es correcta en todos los sentidos.

Esta distinción condiciona la interpretación de las adjudicaciones históricas. Una coincidencia elevada con los resultados registrados puede obedecer a un ajuste específico y no demostrar una explicación única. La comparación teórica debe considerar tanto la capacidad de representar la evidencia como la amplitud de las conclusiones que permanecen justificadas. La falta de identificación de un peso preciso puede ser un resultado informativo si se conocen los intervalos o relaciones que la evidencia sí permite sostener.

#### 7.1.2.7. Propiedades verificables del procedimiento de decisión

La pertinencia de un modelo también depende de propiedades expresadas con precisión. La monotonía exige que una mejora en un criterio favorable, manteniendo lo demás constante, no perjudique la evaluación. La dominancia implica que una alternativa que no es peor que otra en ningún criterio, y es mejor en al menos uno, no quede por debajo de ella bajo la representación adoptada. En el modelo aditivo, funciones marginales monótonas en el sentido de preferencia y pesos no negativos garantizan que cada mejora produzca una variación no negativa en la suma. La preferencia estricta requiere, además, una mejora estricta de valor en algún criterio con peso positivo. Esta conclusión se deduce directamente de la expresión de V(a).

La invariancia procedimental debe definirse según la transformación examinada. Reordenar filas o cambiar identificadores no debería alterar las preferencias; esta propiedad exige también una regla de tratamiento de empates que no dependa del orden de lectura. Otra propiedad distinta es conservar la preferencia entre dos ofertas cuando se agrega o elimina una tercera. La relevancia de analizar el efecto de las alternativas participantes se refleja en el estudio específico de las inversiones de orden en licitaciones [4].

En una función aditiva con pesos, funciones marginales y referencias fijas, la diferencia V(a) − V(b) depende únicamente de los desempeños de a y b. Agregar una tercera alternativa no modifica esa diferencia. Esta demostración deja de ser aplicable si se recalculan las escalas con los nuevos extremos observados o si se vuelven a estimar los parámetros. Por tanto, la propiedad corresponde a una configuración completa del procedimiento; no puede atribuirse indiscriminadamente a cualquier cálculo denominado MAVT.

La interpretabilidad económica exige explicar cómo una mejora en un criterio puede compensar una pérdida en otro y qué papel cumplen las unidades y las referencias. La reproducibilidad requiere que los mismos datos y reglas conduzcan al mismo resultado. La trazabilidad vincula cada desempeño y parámetro con su origen documental. Estos conceptos se relacionan con la divulgación completa de los modelos de evaluación [8], pero su verificación exige especificar las transformaciones y reglas efectivamente utilizadas.

Finalmente, una propiedad puede demostrarse algebraicamente bajo supuestos, mientras que su cumplimiento por una implementación requiere comprobaciones sobre esa implementación. Observar que el ganador no cambia en algunos casos no demuestra invariancia general. Esta distinción proporciona una base para comparar métodos sin confundir resultados de una aplicación con propiedades universales. Las afirmaciones deben referirse a la variante, los parámetros y las condiciones bajo las que fueron establecidas.

#### 7.1.2.8. Fundamentos para comparar la adecuación de los métodos

La selección de un método puede orientarse relacionando las características del problema con las de los métodos disponibles [13], y puede apoyarse en un sistema de recomendación basado en las características de los métodos y las necesidades de aplicación [11]. A partir de estos aportes, la comparación para este trabajo puede fundamentarse en la correspondencia entre el resultado requerido, los datos disponibles, la información de preferencias, la interpretación de los parámetros y las propiedades exigidas. Estos aspectos permiten razonar sobre la selección sin asignar puntuaciones arbitrarias a los propios métodos.

La disponibilidad documental constituye una condición previa. Un método que exige juicios no registrados, umbrales sin fundamento o características ausentes de las ofertas no adquiere viabilidad porque su cálculo sea sencillo. Esta dificultad afecta de formas distintas a todos los enfoques: AHP necesita justificar comparaciones; ELECTRE y PROMETHEE, umbrales o funciones de preferencia; VIKOR, su compromiso; TOPSIS, la ponderación y la geometría; MOORA, la normalización y el tratamiento de los pesos; y MAVT, las funciones de valor y las compensaciones. Ninguno elimina la necesidad de información preferencial.

<!-- Referencia cruzada actualizada por la reestructuración de 8.1 en 8 fases (antes: "apartados 8.1.4 y 8.1.5"). -->
Desde la finalidad de interpretar compensaciones y formular propiedades demostrables, MAVT aditivo se perfila como el candidato con la correspondencia teórica más directa entre los modelos examinados; esta apreciación constituye una hipótesis de trabajo que deberá contrastarse en la comparación prevista en el apartado 8.1.4. Los desarrollos sobre UTA [15] y sobre regresión ordinal robusta [20] fortalecen esa correspondencia. Esta valoración es condicional: pierde fuerza si la evidencia exige interacciones que la suma no representa, si la compensación resulta improcedente o si los registros no contienen alternativas y atributos suficientes. No equivale a demostrar superioridad empírica ni a fijar todavía los métodos que se implementarán.

TOPSIS y VIKOR aportan un contraste relevante sobre el significado de aproximarse a una solución ideal; MOORA, sobre el efecto de normalizar los desempeños respecto del conjunto de ofertas. ELECTRE y PROMETHEE permiten examinar si las diferencias entre ofertas requieren relaciones de preferencia y límites a la compensación. AHP resulta especialmente pertinente para estudiar la estructuración y obtención explícita de juicios. Así, el valor de la comparación reside en identificar qué supuestos explican las diferencias de resultado y cuáles pueden sostenerse documentalmente, antes de considerar la coincidencia con el adjudicatario como criterio de adecuación.

### 7.1.3. Otros conceptos relevantes para el proyecto

#### 7.1.3.1. Marco normativo de la evaluación y adjudicación en Paraguay

El marco normativo permite interpretar qué reglas sustentan la evaluación de ofertas y la adjudicación. Su exposición resulta necesaria para relacionar los modelos multicriterio con el procedimiento administrativo que se pretende representar. A continuación se describen las leyes centrales y la reglamentación directamente vinculada con esta problemática; su aplicación a un expediente depende del régimen bajo el cual fue convocado. Asimismo, se describe la situación de las contrataciones del PTI, que no se rigen por esta normativa.

##### 7.1.3.1.1. Ley N.º 2051/2003, de Contrataciones Públicas

Esta ley organizó el sistema de contrataciones del sector público y reguló la adquisición y locación de bienes, los servicios y las obras [32]. Su artículo 16 distinguía la licitación pública, el concurso de ofertas, la contratación directa y el fondo fijo. En materia de evaluación, el artículo 26 restringía el uso de puntos o porcentajes, con una excepción para determinados servicios; para bienes, preveía factores combinados traducidos, en lo posible, a términos monetarios. El artículo 28 establecía la adjudicación al menor precio entre las ofertas solventes.

Su importancia para la investigación es histórica y, cuando corresponda, transitoria. Las disposiciones anteriores muestran que considerar varios factores no equivale necesariamente a aplicar una suma de puntuaciones. Por ello, reconstruir una adjudicación requiere identificar la regla jurídica y documental utilizada, antes de interpretar el resultado como expresión de ponderaciones compensatorias.

##### 7.1.3.1.2. Ley N.º 7021/2022, de Suministro y Contrataciones Públicas

Esta ley crea el Sistema Nacional de Suministro Público e integra en él las contrataciones [1]. Su artículo 4 incorpora principios de eficiencia, competencia, imparcialidad y predictibilidad. El artículo 52 vincula la evaluación con los criterios previstos en los pliegos y el valor por dinero; el artículo 55 relaciona la adjudicación con el informe de evaluación y el cumplimiento de las condiciones exigidas.

Para este marco teórico, dichos principios proporcionan una referencia para discutir la transparencia de las escalas, la interpretación de los criterios y la justificación de los resultados. Su relación con la reproducibilidad o la invariancia procedimental constituye una vinculación analítica del estudio, no una afirmación de que la ley formule esas propiedades matemáticas. Tampoco se desprende de estas disposiciones que deba adoptarse un método multicriterio particular.

##### 7.1.3.1.3. Decreto N.º 2264/2024 y reglamentación de la evaluación

El Decreto N.º 2264/2024 reglamenta la Ley N.º 7021/2022 [2]. Su artículo 59 exige criterios vinculados con el objeto contractual y ponderaciones relativas, salvo evaluación exclusivamente por precio. El artículo 75 desarrolla las modalidades de evaluación y la propuesta de adjudicación. El artículo 235 abroga los Decretos N.º 9537/2023 y N.º 9823/2023. Se trata de una norma reglamentaria que concreta la aplicación de la ley, no de una ley independiente.

La relevancia de esta reglamentación consiste en que reconoce procedimientos de evaluación diferentes. En consecuencia, la existencia de una adjudicación no prueba que se hayan utilizado pesos para combinar criterios: esa interpretación requiere respaldo en las reglas del expediente. La comparación entre MAVT y los demás métodos debe distinguir la representación del procedimiento documentado de una evaluación alternativa formulada con fines académicos.

##### 7.1.3.1.4. Aplicación normativa a las adjudicaciones de 2023 a 2026

La Ley N.º 7021/2022, en sus artículos 158 y 159, abroga la Ley N.º 2051/2003 y preserva el régimen de convocatoria para procedimientos iniciados antes de su vigencia [1]. Por ello, el año de registro de la adjudicación no basta para determinar la normativa aplicable. También deben considerarse las reglas reglamentarias y documentales correspondientes al procedimiento concreto. Esta precisión mantiene el estudio dentro de las adjudicaciones registradas en 2023 a 2026, sin extenderlo a la ejecución contractual.

Desde esta perspectiva, una clasificación alternativa de ofertas no demuestra automáticamente un error o una irregularidad en la adjudicación. Primero debe establecerse qué decisión se representa, cuáles eran las alternativas admisibles y bajo qué reglas se seleccionó la oferta. La descripción jurídica aporta, por tanto, el contexto necesario para interpretar los resultados de la comparación multicriterio.

##### 7.1.3.1.5. Contrataciones del Parque Tecnológico Itaipu

Las contrataciones del Parque Tecnológico Itaipu (PTI), entidad vinculada a la Itaipu Binacional, no se rigen por el marco normativo descrito en los apartados anteriores. Según información periodística, los llamados de esta entidad no están sujetos a las normativas nacionales de contrataciones [35], y la Dirección Nacional de Contrataciones Públicas ha señalado que carece de competencia sobre las licitaciones de las entidades binacionales [36]. En consecuencia, la evaluación de las ofertas del PTI deberá interpretarse según las reglas propias de la entidad y los documentos de cada llamado.

#### 7.1.3.2. Información digital y registros de adjudicación

El portal de datos abiertos de la Dirección Nacional de Contrataciones Públicas ofrece conjuntos de adjudicaciones por año, incluidos 2024 y 2025 [37]. Esta disponibilidad permite afirmar que existen registros estructurados de adjudicaciones. Sin embargo, la existencia de esos archivos no demuestra que todas las ofertas participantes, sus atributos técnicos y las razones de exclusión estén reunidos en una misma tabla o tengan igual nivel de completitud.

La digitalización y la disponibilidad analítica representan condiciones distintas. Un documento puede estar disponible electrónicamente sin que su contenido pueda extraerse de forma automática y fiable. Para la representación multicriterio, la información relevante comprende tanto los desempeños comparables de las alternativas como las reglas que explican su evaluación. Por consiguiente, la suficiencia de los datos debe valorarse respecto de las entradas que exige el modelo y no únicamente por la presencia de una descarga electrónica.

En la presente delimitación, el registro de adjudicación constituye el punto final de observación. Los documentos anteriores o asociados a ese acto permiten contextualizar la decisión; no justifican incorporar resultados posteriores de ejecución. La disponibilidad y legibilidad de actas e informes en cada expediente sigue siendo una cuestión empírica. Este marco conceptual no presupone que se haya verificado exhaustivamente su cobertura ni establece una selección anticipada de tipos de licitaciones.

## 7.2. Antecedentes

<!-- GB11 aplicado: se eliminaron los subtítulos 7.2.1, 7.2.2 y 7.2.3; los antecedentes quedan como texto continuo (contratación pública -> software -> funciones de valor), con frases de transición al inicio de cada bloque. -->
<!-- GB12 aplicado: se eliminó el párrafo de síntesis general que cerraba los antecedentes. -->

En el ámbito de la evaluación multicriterio y de las fórmulas de puntuación en contratación pública, el artículo “Full disclosure of tender evaluation models: background and application in Portuguese public procurement” analiza la divulgación de modelos de evaluación en contratación pública portuguesa [8]. Su contribución relaciona la transparencia con la especificación del modelo completo. Para esta investigación, el antecedente permite fundamentar la necesidad de describir transformaciones y reglas, además de ponderaciones. La aplicación al contexto paraguayo requiere atender a sus propias normas y a los documentos de cada procedimiento; el antecedente no sustituye esa interpretación jurídica y documental.

El artículo “Determining ‘the most economically advantageous tender’ based on capability and fee-percentage criteria” estudia la determinación de la oferta económicamente más ventajosa mediante criterios de capacidad y porcentajes de honorarios [38]. El trabajo examina formulaciones para combinar ambos componentes en un contexto de contratación relacionado con la construcción. Aporta una discusión sobre la relación entre escalas, preferencias y elección de la oferta. Su pertinencia para este proyecto reside en el razonamiento sobre las compensaciones; los criterios y parámetros propios de ese sector no pueden trasladarse directamente a contrataciones de otros sectores.

El artículo “Tender evaluation and supplier selection methods in public procurement” examina métodos de contratación pública desde una perspectiva económica centrada en precio y calidad [33]. Su aporte consiste en relacionar la fórmula de evaluación con las preferencias que expresa. Para este trabajo, constituye un fundamento para analizar las consecuencias económicas de las reglas de puntuación. Su diferencia con la investigación planteada radica en que no establece, por sí mismo, un procedimiento validado para reconstruir y automatizar la evaluación de las adjudicaciones paraguayas de 2023 a 2026.

El artículo “Modelo de decisión multicriterio difuso para la selección de contratistas en proyectos de infraestructura: caso Colombia” propone un modelo de selección de contratistas para proyectos de infraestructura de iniciativa pública en Colombia [39]. El procedimiento integra la precalificación y la selección final; utiliza AHP para ponderar los criterios y TOPSIS difuso para evaluar las alternativas. Los criterios y sus ponderaciones se obtienen mediante consultas a expertos. La propuesta se examina mediante la simulación de un proceso de contratación pública y un análisis de sensibilidad que muestra cambios en la clasificación al modificar los pesos.

Este antecedente aporta una referencia regional para estudiar la combinación de métodos y la influencia de las ponderaciones en la selección. Su relación con el presente trabajo se encuentra en la evaluación multicriterio de ofertas, aunque difiere en la información utilizada: recurre a expertos, mientras que esta investigación se basa en documentación de licitaciones de distintos sectores en Paraguay, con adjudicaciones registradas en 2023 a 2026. Por ello, sus resultados no demuestran la superioridad de AHP o TOPSIS en esta delimitación.

El artículo “A comparative study of formulas for choosing the economically most advantageous tender” compara 38 fórmulas para seleccionar la oferta económicamente más ventajosa y muestra que la fórmula elegida puede modificar el resultado [9]. Este antecedente aporta una base directa para estudiar la puntuación del precio y sus efectos sobre la comparación de ofertas. La diferencia con el presente trabajo consiste en que una comparación de fórmulas no resuelve la implementación de las reglas documentadas ni determina qué configuración satisface las exigencias documentales y normativas de los procedimientos paraguayos.

El artículo “Multicriteria approach to select the most economically advantageous tender: the application of AHP in Italian public procurement” presenta una aplicación de AHP en contratación pública italiana y compara formulaciones para integrar calidad y costo [24]. El trabajo aporta evidencia de uso del método en evaluación de ofertas y una referencia para contrastar la jerarquización con una suma ponderada. Su diferencia principal con el presente estudio es el problema de disponibilidad de información: una aplicación que dispone de juicios de comparación no demuestra que estos puedan recuperarse únicamente del registro del adjudicatario. La transferencia pertinente es conceptual, no una adopción directa de sus prioridades.

El artículo “Decision making framework for tender evaluation and contractor selection in public organizations with risk considerations” desarrolla un marco para evaluar ofertas y seleccionar contratistas incorporando riesgo [40]. La propuesta combina preselección mediante análisis envolvente de datos, valoración del riesgo y un modelo de decisión orientado a costo y riesgo. Su aporte es mostrar que distintas fases de evaluación pueden requerir tratamientos diferenciados. Sin embargo, su contexto y exigencias de información difieren del análisis retrospectivo planteado. Por ello, su relevancia se concentra en la separación de etapas y en la justificación del modelo, sin introducir en este trabajo una evaluación adicional de riesgos de ejecución.

El artículo “Choosing the most economically advantageous tender using a multi-criteria decision analysis approach” estudia la selección de la oferta económicamente más ventajosa con un enfoque de análisis multicriterio y construcción de una función de valor [3]. Este antecedente es especialmente cercano a la comparación propuesta por conectar la valoración con el procedimiento de contratación. Su diferencia relevante es la participación del personal de compras en la construcción del modelo, mientras que aquí se plantea la limitación de consultar a quienes realizaron las adjudicaciones. El antecedente respalda la pertinencia de MAVT, pero no resuelve automáticamente su aplicación a las reglas documentadas de los pliegos paraguayos.

El artículo “Supplier selection with rank reversal in public tenders” analiza inversiones de orden en licitaciones públicas mediante cambios en el conjunto de ofertas [4]. El trabajo aporta evidencia sobre la influencia que puede ejercer una oferta no ganadora en el resultado de ciertas reglas de puntuación. Para la presente investigación, fundamenta la relevancia de la invariancia frente a cambios en las alternativas. Sus resultados no permiten atribuir la misma frecuencia de inversión a los registros paraguayos; el aporte consiste en identificar el fenómeno y distinguir las condiciones que lo producen.

Fuera del ámbito de la contratación pública, el análisis multicriterio también se ha aplicado a decisiones informáticas. El artículo “Software selection: a case study of the application of the analytical hierarchical process to the selection of a multimedia authoring system” presenta una aplicación de AHP para seleccionar un sistema de autoría multimedia [41]. El estudio estructura una decisión de software y recoge evaluaciones de un grupo de ingenieros sobre alternativas. Su aporte es mostrar la utilidad de descomponer una decisión informática en criterios y comparaciones explícitas. La diferencia con este trabajo reside en que se trata de una selección de software con participación directa de evaluadores, y no de la reconstrucción de adjudicaciones públicas registradas. En consecuencia, constituye un antecedente sectorial, pero no autoriza a asumir sus criterios como universales para toda licitación vinculada con informática.

Por último, en relación con la inferencia y la robustez de las funciones de valor, el artículo “UTA-poly and UTA-splines: additive value functions with polynomial marginals” desarrolla UTA-poly y UTA-splines para representar funciones marginales mediante polinomios y splines [21]. Su trabajo aporta alternativas a la linealidad por tramos y una formulación que conserva restricciones sobre la forma de las funciones. Para el presente estudio, fundamenta la posibilidad de explorar relaciones no lineales dentro de una representación aditiva. Su utilización exige reconocer que los experimentos del artículo no acreditan por sí mismos suficiencia de datos ni desempeño en adjudicaciones paraguayas.

El artículo “Expressiveness and robustness measures for the evaluation of an additive value function in multiple criteria preference disaggregation methods: an experimental analysis” estudia experimentalmente medidas de expresividad y robustez de funciones aditivas en desagregación de preferencias [34]. El aporte relevante consiste en proporcionar criterios para analizar la relación entre ajuste a preferencias y fortaleza de las conclusiones. En este proyecto, esa distinción permite evitar que la reproducción de adjudicatarios se interprete como demostración de un modelo único. El trabajo no convierte los registros administrativos en comparaciones válidas automáticamente; esa interpretación depende de la evidencia sobre alternativas, admisibilidad y criterios.

# 8. Método

### Tipo de investigación

La investigación será de carácter aplicada, ya que buscará dar respuesta a un problema concreto de la evaluación de ofertas en contrataciones de distintos sectores realizadas en Paraguay. Para ello, se examinarán métodos de decisión multicriterio existentes, se seleccionarán los que resulten más adecuados a los requisitos y reglas identificados y se implementarán en un prototipo web. El propósito no será formular una nueva teoría de decisión, sino aplicar y contrastar conocimientos disponibles para desarrollar una herramienta de apoyo a la evaluación.

El trabajo incorporará un componente de investigación y desarrollo tecnológico (I+D), puesto que comprenderá la definición de requerimientos, el diseño, la implementación y la verificación del prototipo web. Este permitirá registrar ofertas, criterios, ponderaciones y evidencias documentales, aplicar las reglas de puntuación correspondientes y consultar los fundamentos de cada resultado, sin realizar adjudicaciones automáticas.

<!-- GB13/GB14 aplicados: se eliminó el párrafo basado en la antigua referencia de R. Dean (retirada de la lista; la referencia del PTI pasó de [43] a [42]); su contenido se reformuló como diseño propio en 8.1.1. Del párrafo de alcance se retiraron "retrospectivo y no experimental" y "pruebas controladas", que corresponden al diseño (8.1.1). -->
Por su alcance, el estudio será descriptivo y comparativo: describirá los procedimientos de evaluación reconstruidos a partir de documentos de contrataciones con adjudicaciones publicadas entre 2023 y 2026, y comparará métodos multicriterio y, posteriormente, la evaluación manual con la automatizada (véase el apartado 8.1.1).

### Enfoque de la investigación

<!-- GB15 aplicado: texto sintetizado acordado por el equipo. -->
Se adoptará un enfoque cuantitativo, dado que la comparación de los métodos y la evaluación del prototipo web se basarán en indicadores numéricos definidos antes de las mediciones: tiempo de evaluación, errores de cálculo, trazabilidad, correcta aplicación de los métodos, reproducibilidad de los resultados y valoración de evaluadores expertos en escala ordinal (véase el apartado 8.3). La revisión de pliegos, informes y resoluciones se realizará mediante categorías fijadas de antemano, por lo que no altera el carácter cuantitativo del enfoque. Las conclusiones se limitarán a los casos seleccionados y a las condiciones de las pruebas.

## 8.1. Especificaciones de diseño

<!-- GB16 aplicado: se fusionaron la antigua 8.1 (Especificaciones de diseño) y la antigua 8.2 (Lista de tareas). Cada fase se presenta en un único apartado con su descripción seguida de sus tareas (GB18). Reestructuración aprobada: de 10 a 8 fases y 45 tareas (F1: 5, F2: 5, F3: 8, F4: 6, F5: 8, F6: 5, F7: 5, F8: 3); fusión de las antiguas Fases 3 y 4 con las tareas de propiedades y sensibilidad; las antiguas Fases 5 y 6 pasan a la Fase 4; tarea nueva 5.2 (escenarios controlados). Cada indicador se define una sola vez en 8.3. -->

### 8.1.1. Diseño de la investigación

El estudio integrará un componente documental retrospectivo, de carácter no experimental, y un componente de desarrollo y evaluación tecnológica. En el primero se examinarán documentos de procedimientos con adjudicaciones publicadas durante el periodo 2023–2026, sin modificar sus datos ni las condiciones bajo las cuales se realizaron.

En el componente de evaluación se establecerá una comparación controlada de medidas repetidas: cada investigador realizará las mismas tareas mediante el procedimiento manual y mediante el prototipo web, utilizando iguales datos y reglas. La modalidad de evaluación constituirá el factor de comparación, mientras que el tiempo, los errores de cálculo y la trazabilidad serán los resultados observados.

La consulta de registros correspondientes a varios años no implicará un seguimiento longitudinal de instituciones u oferentes. El periodo delimitará la procedencia de los casos, y las pruebas del prototipo web se realizarán durante una etapa específica del proyecto. Se registrará la fecha de cierre de la recopilación para precisar la cobertura efectiva de 2026.

El trabajo se organizará en ocho fases secuenciales, definidas a partir de los objetivos específicos y representadas en la Figura 1. Las Fases 1 y 2 corresponden al componente documental: preselección de los casos, y extracción y verificación de sus datos y reglas de evaluación. La Fase 3 comprende la comparación de los métodos multicriterio candidatos y la selección de los que se implementarán. Las Fases 4 y 5 abarcan la especificación y el diseño del prototipo web, y su desarrollo y verificación. Las Fases 6, 7 y 8 corresponden a la preparación y la ejecución de la evaluación del prototipo web y al análisis de sus resultados. La convocatoria de los evaluadores expertos (tarea 6.1) se iniciará durante la Fase 5 para asegurar su disponibilidad. Las correcciones detectadas durante la ejecución de las pruebas podrán requerir el retorno a la Fase 5, una nueva fijación de la versión del prototipo web y la repetición de las pruebas afectadas. Cada fase se describe, junto con sus tareas, en los apartados 8.1.2 a 8.1.9, y su relación con los objetivos específicos se presenta en la Tabla 2.

<!-- FIGURA 1: ARCHIVO = trabajo/img/figura2.png (NO figura_fases.png, de una versión anterior). PENDIENTE (imagen): rehacer el diagrama con 8 cajas: Inicio -> 1. Recopilación y preselección de los casos de estudio -> 2. Extracción y verificación de los datos y las reglas -> 3. Comparación y selección de los métodos multicriterio -> 4. Especificación y diseño del prototipo web -> 5. Desarrollo y verificación del prototipo web -> 6. Preparación de la evaluación comparativa -> 7. Ejecución de las pruebas -> 8. Análisis y documentación de los resultados -> Fin; con un lazo de retorno desde 7 hacia 5 rotulado "correcciones: nueva fijación y repetición de las pruebas afectadas". La imagen actual (10 cajas, lazo 9 -> 7) queda obsoleta. GB17 aplicado. -->

Figura 1: Diagrama de flujo de las fases del trabajo.

### 8.1.2. Fase 1: Recopilación y preselección de los casos de estudio

Los casos se seleccionarán mediante un muestreo no probabilístico intencional, a partir de la documentación pública disponible en el portal de la Dirección Nacional de Contrataciones Públicas y de la documentación de acceso público disponible en la página web de licitaciones del PTI [42]. En el caso del PTI, se incorporará también su reglamento de contrataciones, si estuviera disponible. Se considerarán procedimientos de distintos sectores y objetos de contratación, conforme a la delimitación del trabajo.

La unidad de análisis será el procedimiento de evaluación de un conjunto de ofertas que compitan por una misma unidad de adjudicación: ítem, lote o totalidad del llamado, según lo establecido en el pliego.

La selección considerará los siguientes requisitos:

- Correspondencia con el objeto y el periodo delimitados.
- Disponibilidad de los pliegos y sus modificaciones aplicables.
- Existencia de al menos dos ofertas admisibles y comparables.
- Presencia de varios criterios que intervengan efectivamente en la valoración de las ofertas.
- Información suficiente sobre los valores ofertados y las reglas necesarias para reconstruir la evaluación.

La existencia de varios requisitos técnicos obligatorios no se interpretará, por sí sola, como una evaluación multicriterio puntuable. Se distinguirán las condiciones de admisibilidad de los atributos que intervengan en la valoración y el ordenamiento.

Se utilizarán pliegos de bases y condiciones, adendas, actas de apertura, información pública de las ofertas, informes de evaluación y resoluciones de adjudicación. Los documentos se organizarán por procedimiento y se conservará su identificación, procedencia y fecha de consulta. La recopilación se realizará mediante una ficha documental, que registrará la institución, el identificador del llamado, el objeto de contratación, las fechas y los documentos disponibles.

En esta fase se realizará una preselección documental: se comprobará que cada procedimiento disponga de los documentos necesarios para satisfacer los requisitos anteriores y se identificarán la unidad de adjudicación y las ofertas que compiten por ella. Se elaborará un registro de los casos examinados, preseleccionados y descartados, con sus respectivos motivos y la fecha de cierre de la recopilación. La suficiencia de la información se confirmará después de la extracción y la verificación de los datos, en la Fase 2.

**Tareas:**

- **1.1.** Definición de los parámetros de búsqueda: sectores, objetos, instituciones y adjudicaciones de 2023 a 2026.
- **1.2.** Descarga y organización por procedimiento de la documentación de la DNCP y del PTI.
- **1.3.** Elaboración de la ficha documental de cada procedimiento.
- **1.4.** Revisión documental de los requisitos de selección e identificación de la unidad de adjudicación.
- **1.5.** Registro de los casos examinados, preseleccionados y descartados, con sus motivos y fecha de cierre.

### 8.1.3. Fase 2: Extracción y verificación de los datos y las reglas

La extracción se realizará mediante una matriz que relacionará cada oferta con sus datos, requisitos obligatorios, criterios de evaluación, escalas, reglas de puntuación, ponderaciones y condiciones de desempate, cuando correspondan.

Cada dato deberá vincularse con el documento y la ubicación que permitan comprobarlo. Uno de los investigadores realizará la extracción y el otro contrastará los registros con las fuentes originales. Las diferencias se resolverán antes de utilizar los casos en la evaluación.

La preparación comprenderá la revisión de valores faltantes, unidades de medida, formatos numéricos y duplicados. Las conversiones necesarias se documentarán y conservarán los valores originales. No se completará información ausente mediante suposiciones ni se utilizarán los requisitos mínimos solicitados como si fueran las características efectivamente ofertadas.

La fase concluirá con la inclusión definitiva de los casos que cuenten con información suficiente y datos verificados, y con el cierre del registro de casos. Si no se obtuvieran casos suficientes, se informará esta limitación.

**Tareas:**

- **2.1.** Diseño de la matriz de extracción.
- **2.2.** Extracción de los datos y las reglas, distinguiendo admisibilidad de puntuación y registrando la fuente.
- **2.3.** Verificación cruzada con las fuentes originales y resolución de las diferencias.
- **2.4.** Depuración de los datos: valores faltantes, unidades, formatos y duplicados.
- **2.5.** Inclusión definitiva de los casos con información suficiente y cierre del registro de casos.

### 8.1.4. Fase 3: Comparación y selección de los métodos multicriterio

Se elegirán los métodos candidatos entre los desarrollados en el marco teórico u otros que resulten pertinentes para los casos. Su inclusión se justificará a partir de las características de los casos y de las diferencias entre sus procedimientos, especificando la variante concreta de cada método.

Antes de efectuar la comparación, se establecerá una matriz que examine:

- Capacidad para representar los criterios, escalas y reglas de los pliegos.
- Datos y parámetros requeridos.
- Supuestos sobre las preferencias y la compensación entre criterios.
- Interpretación de las ponderaciones.
- Propiedades del ordenamiento.
- Posibilidad de explicar y reproducir los resultados.
- Viabilidad de implementación en el prototipo web.

Cada valoración se respaldará mediante documentación de los casos, bibliografía metodológica o análisis matemático. La compatibilidad con las reglas y la disponibilidad de los datos necesarios constituirán condiciones de admisibilidad metodológica; una mayor facilidad de programación no compensará su incumplimiento. Por ello, los análisis siguientes se aplicarán únicamente a los candidatos que no resulten clasificados como incompatibles.

Cuando exista información suficiente, se realizarán aplicaciones numéricas para examinar el comportamiento de los candidatos. Estas aplicaciones permitirán comprobar situaciones particulares, pero no bastarán para establecer propiedades generales. Las propiedades del ordenamiento descritas en el apartado 7.1.2.7 (monotonía ante mejoras en los criterios, tratamiento de ofertas dominadas, invariancia frente al orden de ingreso y comportamiento al incorporar o retirar alternativas no ganadoras) se formularán con sus supuestos, se sustentarán mediante demostraciones o se refutarán mediante contraejemplos. Cada propiedad se registrará como demostrada bajo condiciones explícitas, refutada o pendiente de justificación, y este registro constituirá la valoración del criterio "Propiedades del ordenamiento" de la matriz. Asimismo, se analizará la sensibilidad de las clasificaciones ante variaciones de las ponderaciones y de los parámetros. Los valores que no puedan justificarse con la documentación se identificarán como supuestos de escenarios controlados y no como reglas de la contratación estudiada.

La selección de los métodos constituirá la última tarea de la fase y se fundamentará en la matriz completa, es decir, en la adecuación al problema y en las propiedades verificadas. La coincidencia con un adjudicatario histórico se utilizará como información de contraste, sin considerarla una demostración suficiente de superioridad. Tampoco se estimarán ponderaciones a partir del ganador para sustituir las reglas documentadas del pliego.

**Tareas:**

- **3.1.** Revisión de los métodos frente a los casos y elección de los candidatos, con su variante.
- **3.2.** Elaboración de la matriz de comparación con los criterios establecidos.
- **3.3.** Clasificación de la compatibilidad de cada candidato con las reglas y los datos.
- **3.4.** Aplicaciones numéricas de los candidatos compatibles con los casos de información suficiente.
- **3.5.** Formulación y demostración o refutación de las propiedades del ordenamiento de cada candidato.
- **3.6.** Análisis de sensibilidad de las clasificaciones ante variaciones de ponderaciones y parámetros.
- **3.7.** Completado de la matriz con la fuente de cada valoración.
- **3.8.** Selección de los métodos y justificación de cada uno según la matriz.

### 8.1.5. Fase 4: Especificación y diseño del prototipo web

Para cada método seleccionado se definirán las entradas, las transformaciones, las funciones de puntuación, la agregación de resultados y las condiciones de desempate, así como la precisión numérica y las reglas de redondeo. La especificación respetará los supuestos bajo los cuales se establecieron las propiedades en la tarea 3.5; si una decisión de especificación los afectara, como una regla de desempate o una normalización, se revisará el estado de la propiedad correspondiente.

El prototipo web permitirá registrar los casos y las ofertas, distinguir requisitos obligatorios de criterios puntuables, configurar las reglas documentadas, ejecutar los métodos seleccionados y consultar la clasificación resultante. También permitirá examinar los valores intermedios y las evidencias asociadas a cada resultado.

Se utilizará una arquitectura cliente-servidor con separación entre presentación, lógica de evaluación y almacenamiento. La interfaz gestionará la interacción con el usuario; la lógica de evaluación aplicará las reglas y los cálculos; y la capa de almacenamiento conservará los datos y las ejecuciones. Esta separación permitirá verificar el motor de cálculo de forma independiente de la interfaz. La Figura 2 presenta el diagrama funcional del prototipo web.

<!-- FIGURA 2: Diagrama funcional del prototipo web. Reutilizar el diagrama que en el original figuraba como "Figura 1" (p. 28 del PDF): Evaluador <-> Capa de presentación (interfaz) [Registro del caso -> Configuración de reglas -> Incorporación de ofertas -> Revisión de datos -> Consulta de resultados y trazabilidad]; flecha "datos y reglas configuradas" hacia Lógica de evaluación (motor de cálculo) [Verificación de requisitos obligatorios (exclusión) -> Puntuación por criterio -> Agregación -> Ordenamiento y desempate]; flecha de retorno "puntuaciones parciales, resultado global y ordenamiento" hacia la interfaz; flecha "lectura y almacenamiento" hacia Almacenamiento (base de datos) [Procedimientos, unidades de adjudicación, ofertas, criterios, reglas, evidencias y resultados | Registro de cada ejecución: datos, parámetros, fecha y versión]. GB17 aplicado: renumerada de Figura 1 a Figura 2. -->

Figura 2: Diagrama funcional del prototipo web.

La base de datos relacionará procedimientos, unidades de adjudicación, ofertas, criterios, reglas, evidencias y resultados. Cada ejecución conservará una copia identificable de los datos y parámetros utilizados, junto con la fecha y la versión del prototipo web, de manera que las modificaciones posteriores no alteren el registro de evaluaciones anteriores.

La navegación seguirá la secuencia de registro del caso, configuración de reglas, incorporación de ofertas, revisión de datos y consulta de resultados. Los formularios incluirán etiquetas claras, unidades de medida, indicaciones sobre campos obligatorios y mensajes que permitan localizar y corregir errores.

La pantalla de resultados mostrará las puntuaciones parciales, el resultado global y el ordenamiento. Desde cada puntuación se podrá consultar el dato de entrada, la regla aplicada y la evidencia correspondiente. Los empates o las situaciones no resueltas por las reglas registradas se mostrarán expresamente.

Las herramientas de desarrollo (lenguajes de programación, frameworks, gestor de base de datos y herramientas de prueba) se definirán después de establecer los requerimientos y la arquitectura. Su selección considerará la compatibilidad con la arquitectura cliente-servidor y con los requerimientos del prototipo web, la posibilidad de probar el motor de cálculo de forma independiente de la interfaz, el soporte para conservar el registro de las ejecuciones y la disponibilidad de documentación y de licencias de uso. Cada elección se justificará frente a las alternativas revisadas.

**Tareas:**

- **4.1.** Especificación del procedimiento de cada método: entradas, puntuación, agregación, desempate, precisión y redondeo.
- **4.2.** Definición de los requerimientos del prototipo web.
- **4.3.** Diseño de la arquitectura cliente-servidor en tres capas.
- **4.4.** Diseño de la base de datos y del registro de ejecuciones.
- **4.5.** Diseño de la interfaz: navegación, formularios y pantalla de resultados.
- **4.6.** Revisión de alternativas tecnológicas y selección justificada de las herramientas.

### 8.1.6. Fase 5: Desarrollo y verificación del prototipo web

Antes de iniciar la programación se elaborarán y revisarán los cálculos de referencia de los casos, de forma independiente del código del prototipo web, y se diseñarán los escenarios controlados junto con sus resultados de referencia. Los escenarios controlados son situaciones construidas e identificadas como tales para examinar condiciones que los casos reconstruidos no presenten, como empates, valores límite, datos faltantes, incumplimientos de requisitos obligatorios, la incorporación y el retiro de ofertas no ganadoras y distintas cantidades de ofertas y criterios. Estos escenarios no se presentarán como evidencia de contrataciones reales. Los escenarios y sus referencias quedarán fijados en la tarea 6.5; las correcciones posteriores obligarán a repetir las pruebas afectadas.

El desarrollo será incremental. Primero se implementará el registro de casos, ofertas, criterios, reglas y evidencias; luego, el motor de evaluación (exclusión por requisitos obligatorios, puntuación, agregación, ordenamiento y desempate); y finalmente, la consulta de resultados y su trazabilidad. Cada incremento incluirá sus pruebas unitarias y se verificará antes de integrarse con los restantes componentes. Una vez integrados, se realizarán pruebas de integración entre los componentes y pruebas funcionales de los requerimientos previstos. Los resultados se contrastarán con los cálculos de referencia, y las discrepancias se analizarán considerando las reglas de puntuación y la precisión establecida.

La comprobación de las propiedades mediante los escenarios controlados no repetirá su demostración en la tarea 3.5: la demostración establece su validez bajo supuestos explícitos, mientras que los escenarios comprueban que la implementación las respeta en situaciones particulares.

La interacción se revisará mediante tareas de registro, corrección y consulta, documentando errores de navegación y dificultades observadas. Si esta revisión se realiza únicamente con los investigadores, sus resultados se limitarán a una comprobación interna de uso.

**Tareas:**

- **5.1.** Elaboración y revisión de los cálculos de referencia de los casos, independientes del código.
- **5.2.** Diseño de los escenarios controlados y cálculo de sus resultados de referencia.
- **5.3.** Configuración del entorno de desarrollo y del control de versiones.
- **5.4.** Desarrollo del registro de datos, con sus pruebas unitarias.
- **5.5.** Desarrollo del motor de evaluación, separado de la interfaz, con sus pruebas unitarias.
- **5.6.** Desarrollo de la consulta de resultados y la trazabilidad, con sus pruebas unitarias.
- **5.7.** Pruebas de integración y funcionales, y análisis de discrepancias con la referencia.
- **5.8.** Revisión de la interacción mediante tareas de registro, corrección y consulta.

### 8.1.7. Fase 6: Preparación de la evaluación comparativa

El conjunto de prueba comprenderá los casos incluidos en la Fase 2 y los escenarios controlados de la tarea 5.2. La comparación entre la modalidad manual y la automatizada, en tiempo de evaluación y errores de cálculo, se realizará con los casos reconstruidos; la correcta aplicación de los métodos implementados y la reproducibilidad de los cálculos se verificarán con ambos tipos de prueba. En las pruebas comparativas, cada observación corresponderá a la evaluación de un caso por un investigador en una modalidad determinada.

Se propone que los dos investigadores ejecuten ambas modalidades. La modalidad manual utilizará una ficha de evaluación y una calculadora básica; la automatizada empleará el prototipo web. Ambas exigirán los mismos resultados y el mismo nivel de documentación. En la comparación manual–automatizada, cada caso se evaluará con un único método, el que, según la comparación de la Fase 3, mejor represente las reglas de su pliego, y ambas modalidades aplicarán ese mismo método con las mismas reglas; esta asignación se registrará antes de las pruebas. Las comprobaciones de correcta aplicación y de reproducibilidad, en cambio, se realizarán con cada uno de los métodos seleccionados.

Antes de iniciar las pruebas se establecerán el número de casos y escenarios controlados, las sesiones, las repeticiones y su distribución, considerando la disponibilidad de información y los recursos del proyecto. Las repeticiones se identificarán como observaciones de un mismo caso e investigador, evitando tratarlas como casos independientes. El orden de las modalidades se alternará entre investigadores y casos, procurando equilibrar las secuencias manual–automatizada y automatizada–manual. Durante la segunda ejecución no se consultarán las respuestas de la primera. La planificación incluirá también las reejecuciones necesarias para la reproducibilidad, conforme a la variable 7 del apartado 8.3, y la medición del tiempo se ajustará a la variable 9, que excluye la búsqueda documental y la preparación previa de los casos.

La convocatoria de evaluadores con experiencia en licitaciones públicas, externos al equipo de desarrollo, se iniciará durante la Fase 5. El cuestionario de validación se elaborará junto con los demás instrumentos de medición, conforme a la variable 11 del apartado 8.3, y las respuestas se registrarán sin datos que permitan identificar a los evaluadores.

Se realizará una práctica previa con un caso ajeno al conjunto de medición. Como última tarea de la preparación, se fijarán la versión del prototipo web, los casos, los escenarios controlados, los resultados de referencia y los instrumentos de medición. Las correcciones posteriores se documentarán y requerirán repetir las pruebas afectadas.

**Tareas:**

- **6.1.** Convocatoria y selección de evaluadores expertos externos al equipo.
- **6.2.** Planificación de las pruebas: casos y escenarios, sesiones, repeticiones, orden, método por caso y reejecuciones.
- **6.3.** Elaboración de los instrumentos: ficha manual, registros, lista de trazabilidad y cuestionario.
- **6.4.** Práctica previa con un caso ajeno al conjunto de medición.
- **6.5.** Fijación de la versión del prototipo, los casos, los escenarios, las referencias y los instrumentos.

### 8.1.8. Fase 7: Ejecución de las pruebas

Las pruebas se ejecutarán conforme a la planificación de la tarea 6.2 y con la versión fijada en la tarea 6.5. Cada caso reconstruido se evaluará en ambas modalidades con el método asignado, registrando el tiempo de evaluación y la trazabilidad de cada ejecución. Se registrará también el tiempo de procesamiento del prototipo web, diferenciándolo del tiempo total que necesita una persona para completar la evaluación. Los resultados numéricos se contrastarán con los valores de referencia para determinar los errores de cálculo, y la trazabilidad se examinará con la lista de comprobación común a ambas modalidades.

Para comprobar la correcta aplicación de los métodos, cada investigador ejecutará los casos reconstruidos y los escenarios controlados con cada método seleccionado; estas ejecuciones constituirán las ejecuciones originales. La reproducibilidad se comprobará mediante la reejecución de esas mismas ejecuciones originales a cargo del otro investigador. Finalmente, se realizará una sesión de uso del prototipo web con uno o dos casos reconstruidos junto a los evaluadores expertos, quienes responderán el cuestionario. Los indicadores se calcularán según las definiciones del apartado 8.3.

**Tareas:**

- **7.1.** Evaluación de cada caso en ambas modalidades, con registro de tiempos y trazabilidad.
- **7.2.** Contraste con los valores de referencia y recuento de los errores de cálculo por tipo.
- **7.3.** Correcta aplicación: cada investigador ejecuta casos y escenarios con cada método.
- **7.4.** Reproducibilidad: reejecución de las ejecuciones de la tarea 7.3 por el otro investigador.
- **7.5.** Sesión de uso con los evaluadores expertos y aplicación del cuestionario.

### 8.1.9. Fase 8: Análisis y documentación de los resultados

El análisis será descriptivo y comparativo. Se presentarán conteos, porcentajes, medianas, rangos y diferencias por pares correspondientes al mismo caso e investigador. Las reducciones relativas se calcularán únicamente cuando el valor de la modalidad manual sea mayor que cero. Las diferencias de trazabilidad se expresarán en puntos porcentuales. La correcta aplicación y la reproducibilidad se informarán por método, y la valoración de los evaluadores expertos se resumirá conforme a la variable 11 del apartado 8.3, junto con sus observaciones cualitativas.

Los componentes de la hipótesis se examinarán por separado. Una disminución del tiempo no se interpretará como evidencia de reducción de errores, y la ausencia de errores en ambas modalidades indicará igualdad en esa medición. Los casos reconstruidos y los escenarios controlados se analizarán separadamente. Asimismo, los casos procedentes de la DNCP y del PTI se presentarán por separado, debido a que responden a regímenes normativos distintos.

Las conclusiones considerarán el número de casos, su selección intencional, el aprendizaje y la participación de los propios desarrolladores. Los resultados permitirán valorar el prototipo web en las condiciones estudiadas, sin extrapolar directamente su desempeño al de los comités evaluadores de las instituciones públicas.

**Tareas:**

- **8.1.** Cálculo de las medidas descriptivas, las diferencias por pares y los indicadores por método.
- **8.2.** Contraste de cada componente de la hipótesis con los resultados.
- **8.3.** Descripción de las limitaciones y redacción de los resultados, los alcances y las conclusiones.

## 8.2. Cronograma de tareas

<!-- GB18 aplicado: el cronograma contiene las 45 tareas de los apartados 8.1.2 a 8.1.9, agrupadas por fase, con columnas por mes (no por quincenas). Carga por mes: Ene 7, Feb 6, Mar 4, Abr 7, May 7, Jun 7, Jul 6, Ago 4. La convocatoria de expertos (6.1) comienza en mayo y la sesión con expertos (7.5) se realiza en agosto. La asignación debe ser confirmada por los autores. -->

Las tareas descritas en los apartados 8.1.2 a 8.1.9, cuya secuencia por fases se representa en la Figura 1, se distribuyen en el cronograma de la Tabla 1.

Tabla 1: Cronograma de tareas.

| Fase / tarea (Inicio: 01/01/2027 – Cierre: 31/08/2027) | Ene | Feb | Mar | Abr | May | Jun | Jul | Ago |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **1. Recopilación y preselección de los casos de estudio** | **X** | | | | | | | |
| 1.1. Parámetros de búsqueda | X | | | | | | | |
| 1.2. Descarga y organización (DNCP y PTI) | X | | | | | | | |
| 1.3. Ficha documental | X | | | | | | | |
| 1.4. Revisión de requisitos y unidad de adjudicación | X | | | | | | | |
| 1.5. Registro de casos preseleccionados y descartados | X | | | | | | | |
| **2. Extracción y verificación de los datos y las reglas** | **X** | **X** | | | | | | |
| 2.1. Matriz de extracción | X | | | | | | | |
| 2.2. Extracción de datos y reglas | X | X | | | | | | |
| 2.3. Verificación cruzada | | X | | | | | | |
| 2.4. Depuración de los datos | | X | | | | | | |
| 2.5. Inclusión definitiva de los casos | | X | | | | | | |
| **3. Comparación y selección de los métodos multicriterio** | | **X** | **X** | **X** | | | | |
| 3.1. Métodos candidatos y variantes | | X | | | | | | |
| 3.2. Matriz de comparación | | X | | | | | | |
| 3.3. Compatibilidad con reglas y datos | | | X | | | | | |
| 3.4. Aplicaciones numéricas | | | X | | | | | |
| 3.5. Propiedades del ordenamiento | | | X | | | | | |
| 3.6. Análisis de sensibilidad | | | X | | | | | |
| 3.7. Completado de la matriz | | | | X | | | | |
| 3.8. Selección y justificación de los métodos | | | | X | | | | |
| **4. Especificación y diseño del prototipo web** | | | | **X** | **X** | | | |
| 4.1. Especificación del procedimiento | | | | X | | | | |
| 4.2. Requerimientos | | | | X | | | | |
| 4.3. Arquitectura | | | | X | | | | |
| 4.4. Base de datos y registro de ejecuciones | | | | X | | | | |
| 4.5. Interfaz | | | | X | | | | |
| 4.6. Herramientas | | | | | X | | | |
| **5. Desarrollo y verificación del prototipo web** | | | | | **X** | **X** | | |
| 5.1. Cálculos de referencia de los casos | | | | | X | | | |
| 5.2. Escenarios controlados y sus referencias | | | | | X | | | |
| 5.3. Entorno y control de versiones | | | | | X | | | |
| 5.4. Registro de datos (con pruebas unitarias) | | | | | X | | | |
| 5.5. Motor de evaluación (con pruebas unitarias) | | | | | X | X | | |
| 5.6. Consulta y trazabilidad (con pruebas unitarias) | | | | | | X | | |
| 5.7. Pruebas de integración y funcionales | | | | | | X | | |
| 5.8. Revisión de la interacción | | | | | | X | | |
| **6. Preparación de la evaluación comparativa** | | | | | **X** | **X** | **X** | |
| 6.1. Convocatoria de evaluadores expertos | | | | | X | X | | |
| 6.2. Planificación de las pruebas | | | | | | X | | |
| 6.3. Instrumentos y cuestionario | | | | | | X | | |
| 6.4. Práctica previa | | | | | | | X | |
| 6.5. Fijación de versión, casos, referencias e instrumentos | | | | | | | X | |
| **7. Ejecución de las pruebas** | | | | | | | **X** | **X** |
| 7.1. Evaluación en ambas modalidades | | | | | | | X | |
| 7.2. Recuento de errores | | | | | | | X | |
| 7.3. Correcta aplicación por método | | | | | | | X | |
| 7.4. Reproducibilidad por método | | | | | | | X | |
| 7.5. Sesión con los expertos | | | | | | | | X |
| **8. Análisis y documentación de los resultados** | | | | | | | | **X** |
| 8.1. Medidas descriptivas e indicadores | | | | | | | | X |
| 8.2. Contraste de la hipótesis | | | | | | | | X |
| 8.3. Limitaciones, resultados y conclusiones | | | | | | | | X |

## 8.3. Operacionalización de variables

1. **Completitud documental de las licitaciones:** Grado en que los documentos de cada caso permiten reconstruir su evaluación. Indicador: cantidad y porcentaje de casos revisados con información suficiente (pliego, datos de las ofertas, informe de evaluación y adjudicación).
2. **Parámetros y reglas de evaluación:** Requisitos obligatorios, criterios, escalas, reglas de puntuación y ponderaciones documentados en cada caso. Indicador: tipo y cantidad de requisitos y criterios, escalas y reglas registradas, con la fuente documental de cada elemento.
3. **Compatibilidad y comportamiento de los métodos multicriterio:** Correspondencia de cada método con las reglas de los pliegos, los datos disponibles y las propiedades exigidas. Indicador: compatibilidad con los datos (compatible, incompatible o no determinable), estado de cada propiedad (demostrada bajo supuestos, refutada o pendiente) y variación de las clasificaciones ante cambios en las ponderaciones y los parámetros (análisis de sensibilidad).
4. **Cobertura técnica de las herramientas:** Conjunto de lenguajes de programación, frameworks, gestor de base de datos y herramientas de prueba definidos para el desarrollo del prototipo web. Indicador: herramientas seleccionadas y documentadas con su justificación, y porcentaje de requisitos técnicos cubiertos por ellas.
5. **Operatividad funcional del prototipo:** Grado en que el prototipo web realiza las funciones previstas de registro, cálculo y consulta. Indicador: porcentaje de funciones verificadas satisfactoriamente respecto de las previstas.
6. **Correcta aplicación de los métodos:** Concordancia de los resultados del prototipo web, para cada método implementado, con cálculos de referencia elaborados de forma independiente, en casos reconstruidos y escenarios controlados. Indicador: porcentaje de pruebas concordantes con la referencia, por método.
7. **Reproducibilidad de los resultados:** Obtención de resultados equivalentes al reejecutar cada ejecución original desde su registro guardado (datos, parámetros y versión del prototipo web), en otra sesión y a cargo del otro investigador, sin volver a ingresar los datos. Cada investigador realiza una ejecución original de cada caso o escenario con cada método seleccionado, y el otro la reejecuta una vez; se obtienen así dos pares por caso o escenario y por método. Se consideran equivalentes dos ejecuciones con el mismo ordenamiento y las mismas puntuaciones parciales y globales, con la precisión numérica y las reglas de redondeo de la tarea 4.1. Indicador: porcentaje de pares equivalentes, por método.
8. **Nivel de trazabilidad:** Posibilidad de identificar, para cada resultado, la oferta, el dato de entrada, la fuente, la regla, los parámetros y las operaciones utilizadas. Indicador: porcentaje de resultados con trazabilidad completa según la lista de comprobación común a ambas modalidades.
9. **Duración de la evaluación:** Duración desde la entrega del conjunto de datos verificados hasta la obtención de la clasificación y el registro de sus fundamentos. Incluye la carga o transcripción de datos y las correcciones realizadas durante la tarea; la búsqueda documental y la preparación previa de los casos quedan fuera de ambas mediciones. Indicador: minutos por caso y modalidad.
10. **Frecuencia de errores:** Discrepancias entre un conjunto previamente definido de resultados numéricos y los valores de referencia. Indicador: cantidad y proporción de errores respecto del total revisado, por tipo (aritméticos, de transcripción y de configuración).
11. **Validación de expertos:** Valoración del prototipo web por evaluadores con experiencia en licitaciones públicas, externos al equipo de desarrollo, mediante un cuestionario con escala Likert de 1 a 5 sobre la fidelidad de las reglas implementadas, la comprensión de la trazabilidad y la utilidad percibida. Indicador: mediana de valoración por dimensión (escala 1-5) y porcentaje de ítems con valoración ≥4, más observaciones cualitativas registradas.

La Tabla 2 relaciona cada objetivo específico con sus tareas, variables e indicadores.

Tabla 2: Operacionalización de variables.

| Objetivo específico | Tarea | Variable | Indicador / estimador / definición operacional |
|---|---|---|---|
| 1. Identificar las licitaciones a ser abarcadas para el estudio. | Recopilación y preselección de los casos de estudio (Fase 1, tareas 1.1 a 1.5). | Completitud documental de las licitaciones. | Cantidad y porcentaje de casos revisados con información suficiente: pliego, datos de las ofertas, informe de evaluación y adjudicación. |
| 2. Identificar los requisitos obligatorios, criterios de evaluación, escalas, reglas de puntuación o ponderaciones, a partir de los documentos de los casos seleccionados. | Extracción y verificación de los datos y las reglas (Fase 2, tareas 2.1 a 2.5). | Parámetros y reglas de evaluación. | Tipo y cantidad de requisitos y criterios. Escalas y reglas de puntuación documentadas. Ponderaciones registradas, cuando correspondan. Fuente documental de cada elemento. |
| 3. Comparar métodos de decisión multicriterio mediante su aplicación a los casos seleccionados, para justificar la elección de los más adecuados según los criterios de comparación establecidos. | Comparación y selección de los métodos multicriterio (Fase 3, tareas 3.1 a 3.8). | Compatibilidad y comportamiento de los métodos multicriterio. | Compatibilidad con los datos disponibles: compatible, incompatible o no determinable. Propiedades examinadas: demostradas bajo supuestos, refutadas o pendientes. Métodos seleccionados y justificación. Análisis de sensibilidad: variación de las clasificaciones ante cambios en las ponderaciones y los parámetros. |
| 4. Definir la arquitectura y las herramientas tecnológicas necesarias para el desarrollo del prototipo web de soporte a la decisión. | Especificación y diseño del prototipo web (Fase 4, tareas 4.1 a 4.6). | Cobertura técnica de las herramientas. | Herramientas seleccionadas y documentadas con su justificación. Porcentaje de requisitos técnicos cubiertos por las herramientas seleccionadas. |
| 5. Implementar un prototipo web para el apoyo a la toma de decisión en las licitaciones. | Desarrollo y verificación del prototipo web (Fase 5, tareas 5.1 a 5.8). | Operatividad funcional del prototipo. | Porcentaje de funciones verificadas satisfactoriamente respecto de las previstas: registro de ofertas, criterios, parámetros y evidencias; cálculo y consulta de resultados. |
| 6. Evaluar el prototipo web mediante escenarios controlados, comprobando la correcta aplicación de los métodos, la reproducibilidad de los cálculos, la trazabilidad de los resultados y validación de expertos. | Preparación de la evaluación comparativa; ejecución de las pruebas; análisis y documentación de los resultados (Fases 6 a 8, tareas 6.1 a 8.3). | Correcta aplicación de los métodos. Reproducibilidad de los resultados. Nivel de trazabilidad. Duración de la evaluación. Frecuencia de errores. Validación de expertos. | Correcta aplicación: porcentaje de pruebas concordantes, por método. Reproducibilidad: porcentaje de pares equivalentes, por método. Trazabilidad: porcentaje de resultados con trazabilidad completa. Duración: minutos por caso y modalidad. Frecuencia de errores: cantidad y proporción por tipo. Validación de expertos: mediana por dimensión y porcentaje de ítems con valoración ≥4. |

# Referencias bibliográficas

[1] República del Paraguay, “Ley N.º 7021/2022, de Suministro y Contrataciones Públicas,” 9 dic. 2022. Accedido: 24 de agosto de 2026. [En línea]. Disponible en: https://www.contrataciones.gov.py/buscador/marco-legal.html?nro_nombre=7021

[2] Presidencia de la República del Paraguay, “Decreto N.º 2264/2024, Reglamentación de la Ley N.º 7021/22 del 9 de diciembre de 2022, ‘De Suministro y Contrataciones Públicas,’” 1 ag. 2024. Accedido: 24 de agosto de 2026. [En línea]. Disponible en: https://www.contrataciones.gov.py/buscador/marco-legal.html?nro_nombre=2264

[3] J.-M. Lehtonen y K. Virtanen, “Choosing the most economically advantageous tender using a multi-criteria decision analysis approach,” J. Public Procure., vol. 22, no. 2, pp. 164-179, mzo. 2022. [En línea]. Disponible en: https://doi.org/10.1108/JOPP-06-2021-0040

[4] F. Schotanus, G. van den Engh, Y. Nijenhuis y J. Telgen, “Supplier selection with rank reversal in public tenders,” J. Purch. Supply Manag., vol. 28, no. 2, art. no. 100744, mzo. 2022. [En línea]. Disponible en: https://doi.org/10.1016/j.pursup.2021.100744

[5] OECD, “Size of public procurement,” Government at a Glance 2023, oecd.org. Accedido: 3 de noviembre de 2026. [En línea]. Disponible en: https://www.oecd.org/en/publications/government-at-a-glance-2023_3d5c5d31-en/full-report/component-36.html

[6] D. Anelli, P. Morano, T. Acquafredda y F. Tajani, “Structuring multi-criteria decision approaches for public procurement: methods, standards and applications,” Systems, vol. 13, no. 9, art. no. 777, sept. 2025. [En línea]. Disponible en: https://doi.org/10.3390/systems13090777

[7] P.-L. Poon, M. F. Lau, Y. T. Yu y S.-F. Tang, “Spreadsheet quality assurance: a literature review,” Front. Comput. Sci., vol. 18, no. 2, art. no. 182203, abr. 2024. [En línea]. Disponible en: https://doi.org/10.1007/s11704-023-2384-6

[8] R. Mateus, J. A. Ferreira y J. Carreira, “Full disclosure of tender evaluation models: background and application in Portuguese public procurement,” J. Purch. Supply Manag., vol. 16, no. 3, pp. 206-215, sept. 2010. [En línea]. Disponible en: https://doi.org/10.1016/j.pursup.2010.04.001

[9] P. S. Stilger, J. Siderius y E. M. van Raaij, “A comparative study of formulas for choosing the economically most advantageous tender,” J. Public Procure., vol. 17, no. 1, pp. 89-125, mzo. 2017. [En línea]. Disponible en: https://doi.org/10.1108/JOPP-17-01-2017-B004

[10] M. Cinelli, M. Kadziński, M. Gonzalez y R. Słowiński, “How to support the application of multiple criteria decision analysis? Let us start with a comprehensive taxonomy,” Omega, vol. 96, art. no. 102261, oct. 2020. [En línea]. Disponible en: https://doi.org/10.1016/j.omega.2020.102261

[11] M. Cinelli, M. Kadziński, G. Miebs, M. Gonzalez y R. Słowiński, “Recommending multiple criteria decision analysis methods with a new taxonomy-based decision support system,” Eur. J. Oper. Res., vol. 302, no. 2, pp. 633-651, oct. 2022. [En línea]. Disponible en: https://doi.org/10.1016/j.ejor.2022.01.011

[12] A. Mavidis y D. Folinas, “From public e-procurement 3.0 to e-procurement 4.0; a critical literature review,” Sustainability, vol. 14, no. 18, art. no. 11252, sept. 2022. [En línea]. Disponible en: https://doi.org/10.3390/su141811252

[13] A. Guitouni y J. M. Martel, “Tentative guidelines to help choosing an appropriate MCDA method,” Eur. J. Oper. Res., vol. 109, no. 2, pp. 501-521, sept. 1998. [En línea]. Disponible en: https://doi.org/10.1016/S0377-2217(98)00073-3

[14] J. S. Dyer y R. K. Sarin, “Measurable multiattribute value functions,” Oper. Res., vol. 27, no. 4, pp. 810-822, jul.-ag. 1979. [En línea]. Disponible en: https://doi.org/10.1287/opre.27.4.810

[15] E. Jacquet-Lagrèze y J. Siskos, “Assessing a set of additive utility functions for multicriteria decision-making, the UTA method,” Eur. J. Oper. Res., vol. 10, no. 2, pp. 151-164, jun. 1982. [En línea]. Disponible en: https://doi.org/10.1016/0377-2217(82)90155-2

[16] J. P. Brans y Ph. Vincke, “Note—A preference ranking organisation method (the PROMETHEE method for multiple criteria decision-making),” Manag. Sci., vol. 31, no. 6, pp. 647-656, jun. 1985. [En línea]. Disponible en: https://doi.org/10.1287/mnsc.31.6.647

[17] T. L. Saaty, “How to make a decision: the analytic hierarchy process,” Eur. J. Oper. Res., vol. 48, no. 1, pp. 9-26, sept. 1990. [En línea]. Disponible en: https://doi.org/10.1016/0377-2217(90)90057-I

[18] B. Roy, “The outranking approach and the foundations of ELECTRE methods,” Theory Decis., vol. 31, pp. 49-73, jul. 1991. [En línea]. Disponible en: https://doi.org/10.1007/BF00134132

[19] W. K. M. Brauers y E. K. Zavadskas, “The MOORA method and its application to privatization in a transition economy,” Control Cybern., vol. 35, no. 2, pp. 445-469, 2006. Accedido: 3 de noviembre de 2026. [En línea]. Disponible en: https://eudml.org/doc/209425

[20] S. Greco, V. Mousseau y R. Słowiński, “Ordinal regression revisited: multiple criteria ranking using a set of additive value functions,” Eur. J. Oper. Res., vol. 191, no. 2, pp. 416-436, dic. 2008. [En línea]. Disponible en: https://doi.org/10.1016/j.ejor.2007.08.013

[21] O. Sobrie, N. Gillis, V. Mousseau y M. Pirlot, “UTA-poly and UTA-splines: additive value functions with polynomial marginals,” Eur. J. Oper. Res., vol. 264, no. 2, pp. 405-418, en. 2018. [En línea]. Disponible en: https://doi.org/10.1016/j.ejor.2017.03.021

[22] E. U. Choo, B. Schoner y W. C. Wedley, “Interpretation of criteria weights in multicriteria decision making,” Comput. Ind. Eng., vol. 37, no. 3, pp. 527-541, nov. 1999. [En línea]. Disponible en: https://doi.org/10.1016/S0360-8352(00)00019-X

[23] T. L. Saaty, “Decision making with the analytic hierarchy process,” Int. J. Serv. Sci., vol. 1, no. 1, pp. 83-98, mzo. 2008. [En línea]. Disponible en: https://doi.org/10.1504/IJSSCI.2008.017590

[24] G. Marcarelli y A. Nappi, “Multicriteria approach to select the most economically advantageous tender: the application of AHP in Italian public procurement,” J. Public Procure., vol. 19, no. 3, pp. 201-223, ag. 2019. [En línea]. Disponible en: https://doi.org/10.1108/JOPP-05-2018-0020

[25] M. Behzadian, S. Khanmohammadi Otaghsara, M. Yazdani y J. Ignatius, “A state-of the-art survey of TOPSIS applications,” Expert Syst. Appl., vol. 39, no. 17, pp. 13051-13069, dic. 2012. [En línea]. Disponible en: https://doi.org/10.1016/j.eswa.2012.05.056

[26] S. Opricovic y G. H. Tzeng, “Compromise solution by MCDM methods: a comparative analysis of VIKOR and TOPSIS,” Eur. J. Oper. Res., vol. 156, no. 2, pp. 445-455, jul. 2004. [En línea]. Disponible en: https://doi.org/10.1016/S0377-2217(03)00020-1

[27] S. Opricovic y G. H. Tzeng, “Extended VIKOR method in comparison with outranking methods,” Eur. J. Oper. Res., vol. 178, no. 2, pp. 514-529, abr. 2007. [En línea]. Disponible en: https://doi.org/10.1016/j.ejor.2006.01.020

[28] J. R. Figueira, S. Greco, B. Roy y R. Słowiński, “An overview of ELECTRE methods and their recent extensions,” J. Multi-Crit. Decis. Anal., vol. 20, no. 1-2, pp. 61-85, en.-abr. 2013. [En línea]. Disponible en: https://doi.org/10.1002/mcda.1482

[29] M. Behzadian, R. B. Kazemzadeh, A. Albadvi y M. Aghdasi, “PROMETHEE: a comprehensive literature review on methodologies and applications,” Eur. J. Oper. Res., vol. 200, no. 1, pp. 198-215, en. 2010. [En línea]. Disponible en: https://doi.org/10.1016/j.ejor.2009.01.021

[30] A. Hafezalkotob, A. Hafezalkotob, H. Liao y F. Herrera, “An overview of MULTIMOORA for multi-criteria decision-making: theory, developments, applications, and challenges,” Inf. Fusion, vol. 51, pp. 145-177, nov. 2019. [En línea]. Disponible en: https://doi.org/10.1016/j.inffus.2018.12.002

[31] K. V. Thai, “Public procurement re-examined,” J. Public Procure., vol. 1, no. 1, pp. 9-50, abr. 2001. [En línea]. Disponible en: https://doi.org/10.1108/JOPP-01-01-2001-B001

[32] República del Paraguay, “Ley N.º 2051/2003, de Contrataciones Públicas,” 2003. Biblioteca y Archivo Central del Congreso Nacional. Accedido: 23 de octubre de 2026. [En línea]. Disponible en: https://www.bacn.gov.py/leyes-paraguayas/159/ley-
<!-- PENDIENTE (pasada de citas GB9/GB10): la URL de [32] sigue truncada ("ley-"). No se pudo acceder a bacn.gov.py desde el entorno de verificación ni confirmar por búsqueda que el identificador 159 corresponda a la Ley N.º 2051/2003. Los autores deben copiar la URL completa desde el navegador; no se inventó una URL. -->

[33] M. A. Bergman y S. Lundberg, “Tender evaluation and supplier selection methods in public procurement,” J. Purch. Supply Manag., vol. 19, no. 2, pp. 73-83, jun. 2013. [En línea]. Disponible en: https://doi.org/10.1016/j.pursup.2013.02.003

[34] M. Kadziński, M. Ghaderi, J. Wąsikowski y N. Agell, “Expressiveness and robustness measures for the evaluation of an additive value function in multiple criteria preference disaggregation methods: an experimental analysis,” Comput. Oper. Res., vol. 87, pp. 146-164, nov. 2017. [En línea]. Disponible en: https://doi.org/10.1016/j.cor.2017.05.011

[35] ABC Color, “Fundación de Itaipú también licitó cargadores para buses eléctricos: datos siguen ocultos,” abc.com.py, 23 abr. 2025. Accedido: 3 de noviembre de 2026. [En línea]. Disponible en: https://www.abc.com.py/economia/2025/04/23/fundacion-de-itaipu-tambien-licito-cargadores-para-buses-electricos-datos-siguen-ocultos/

[36] ABC Color, “Pupitres chinos: DNCP recuerda que ninguna institución puede parar licitaciones de Itaipú,” abc.com.py, 20 mzo. 2025. Accedido: 3 de noviembre de 2026. [En línea]. Disponible en: https://www.abc.com.py/nacionales/2025/03/20/pupitres-chinos-dncp-recuerda-que-ninguna-institucion-puede-parar-licitaciones-de-itaipu/

[37] Dirección Nacional de Contrataciones Públicas, “Datos abiertos: adjudicaciones (conjuntos correspondientes a 2024 y 2025),” contrataciones.gov.py. Accedido: 19 de octubre de 2026. [En línea]. Disponible en: https://www.contrataciones.gov.py/datos/adjudicaciones

[38] P. Lahdenperä, “Determining ‘the most economically advantageous tender’ based on capability and fee-percentage criteria,” J. Public Procure., vol. 13, no. 4, pp. 409-446, mzo. 2013. [En línea]. Disponible en: https://doi.org/10.1108/JOPP-13-04-2013-B001

[39] J. Mayor, S. Botero y J. D. González-Ruiz, “Modelo de decisión multicriterio difuso para la selección de contratistas en proyectos de infraestructura: caso Colombia,” Obras y Proyectos, no. 20, pp. 56-74, dic. 2016. [En línea]. Disponible en: https://doi.org/10.4067/S0718-28132016000200005

[40] A. Cheaitou, R. Larbi y B. Al Housani, “Decision making framework for tender evaluation and contractor selection in public organizations with risk considerations,” Socio-Econ. Plan. Sci., vol. 68, art. no. 100620, dic. 2019. [En línea]. Disponible en: https://doi.org/10.1016/j.seps.2018.02.007

[41] V. S. Lai, R. P. Trueblood y B. K. Wong, “Software selection: a case study of the application of the analytical hierarchical process to the selection of a multimedia authoring system,” Inf. Manag., vol. 36, no. 4, pp. 221-232, oct. 1999. [En línea]. Disponible en: https://doi.org/10.1016/S0378-7206(99)00021-X

<!-- Pasada de citas GB9/GB10: se eliminó la antigua [42] (R. Dean, 2000), que dejó de citarse en el cuerpo tras GB13; la antigua [43] (PTI) pasa a ser [42]. No hay referencias posteriores. -->
[42] Fundación Parque Tecnológico Itaipu – Paraguay (FPTI-PY), “PTI,” pp.pti.org.py. Accedido: 3 de noviembre de 2026. [En línea]. Disponible en: https://pp.pti.org.py/process
<!-- Pendiente: el título "PTI" no describe el contenido de la página; confirmar el título real visible en https://pp.pti.org.py/process (no se pudo acceder desde el entorno de verificación). -->

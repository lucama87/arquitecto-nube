"""
Catálogo fijo del Arquitecto en la nube: todo lo de este archivo está escrito a mano y no gasta cuota.

- CATEGORIAS: 32 tipos de servicio con su nombre en Google Cloud, AWS y Azure, la capa a la que
  pertenecen, cómo cobran (sin precios: cambian con frecuencia) y otros nombres conocidos.
- PRACTICAS: las 8 buenas prácticas que revisa la app (inspiradas en los marcos Well-Architected).
- PLANTILLAS: 6 arquitecturas de referencia para proyectos de datos e IA.
- CASOS: descripciones de proyectos para probar la pestaña Diseñar.
Nombres vigentes a diciembre de 2026; conviene verificarlos en docs.cloud.google.com,
docs.aws.amazon.com y learn.microsoft.com.
"""

NUBES = ["Google Cloud", "AWS", "Azure"]

# Capas de una arquitectura y su color en el diagrama
CAPAS = {
    "Externo": "#6B7A89",
    "Cómputo": "#4F5FB8",
    "Datos": "#17877B",
    "Integración": "#0E7490",
    "IA": "#A23B72",
    "Operación": "#C77B12",
    "Seguridad y red": "#0E2A3A",
}

# Categoría: Google Cloud, AWS, Azure, capa, para qué sirve, cómo cobra y otros nombres conocidos
CATEGORIAS = {
    "Externo": {
        "gcp": "", "aws": "", "azure": "", "capa": "Externo",
        "uso": "Personas, dispositivos o sistemas fuera de la nube", "cobro": "No es un servicio de nube",
        "alias": []},
    "Máquinas virtuales": {
        "gcp": "Compute Engine", "aws": "Amazon EC2", "azure": "Azure Virtual Machines", "capa": "Cómputo",
        "uso": "Servidores virtuales con la CPU, memoria y disco que se elijan",
        "cobro": "Por tiempo encendida, según CPU y memoria, más el disco", "alias": ["EC2", "VM"]},
    "Grupos de máquinas autoescalables": {
        "gcp": "Grupos de instancias administrados (MIG)", "aws": "Amazon EC2 Auto Scaling",
        "azure": "Azure Virtual Machine Scale Sets", "capa": "Cómputo",
        "uso": "VMs iguales que crecen o se reducen según la carga",
        "cobro": "Por las VMs encendidas; el grupo no cobra aparte", "alias": ["MIG", "Auto Scaling"]},
    "Máquinas interrumpibles (Spot)": {
        "gcp": "Spot VMs", "aws": "Amazon EC2 Spot Instances", "azure": "Azure Spot Virtual Machines",
        "capa": "Cómputo", "uso": "VMs con gran descuento que el proveedor puede detener",
        "cobro": "Por tiempo encendida, con gran descuento", "alias": ["Preemptible VMs", "VMs interrumpibles"]},
    "Almacenamiento de objetos": {
        "gcp": "Cloud Storage", "aws": "Amazon S3", "azure": "Azure Blob Storage", "capa": "Datos",
        "uso": "Archivos en buckets con acceso por URL o API",
        "cobro": "Por GB guardado al mes, operaciones y datos que salen a internet",
        "alias": ["S3", "Blob Storage", "GCS", "bucket"]},
    "Discos para máquinas virtuales": {
        "gcp": "Persistent Disk / Hyperdisk", "aws": "Amazon EBS", "azure": "Azure Managed Disks", "capa": "Datos",
        "uso": "Discos en bloques conectados a una VM",
        "cobro": "Por GB aprovisionado al mes, aunque la VM esté apagada", "alias": ["EBS"]},
    "Archivos compartidos": {
        "gcp": "Filestore", "aws": "Amazon EFS", "azure": "Azure Files", "capa": "Datos",
        "uso": "Carpetas compartidas por varias máquinas", "cobro": "Por capacidad aprovisionada", "alias": ["EFS"]},
    "Base de datos relacional": {
        "gcp": "Cloud SQL", "aws": "Amazon RDS", "azure": "Azure SQL Database", "capa": "Datos",
        "uso": "Tablas con SQL y transacciones, sin administrar el servidor",
        "cobro": "Por instancia encendida y almacenamiento", "alias": ["RDS", "PostgreSQL", "Postgres", "MySQL", "AlloyDB", "Aurora"]},
    "Base de datos NoSQL de documentos": {
        "gcp": "Firestore", "aws": "Amazon DynamoDB", "azure": "Azure Cosmos DB", "capa": "Datos",
        "uso": "Documentos o pares clave-valor con esquema flexible",
        "cobro": "Por lecturas, escrituras y GB guardado", "alias": ["DynamoDB", "Cosmos DB", "MongoDB"]},
    "Almacén de datos analítico": {
        "gcp": "BigQuery", "aws": "Amazon Redshift", "azure": "Microsoft Fabric Data Warehouse", "capa": "Datos",
        "uso": "Consultas SQL sobre grandes volúmenes para análisis",
        "cobro": "Por datos procesados en las consultas (o capacidad reservada) y GB guardado",
        "alias": ["Redshift", "Azure Synapse Analytics", "Synapse", "data warehouse"]},
    "Plataforma para apps (PaaS)": {
        "gcp": "App Engine", "aws": "AWS Elastic Beanstalk", "azure": "Azure App Service", "capa": "Cómputo",
        "uso": "Se sube el código y la plataforma lo publica", "cobro": "Por instancias en ejecución",
        "alias": ["Elastic Beanstalk", "App Service", "Render", "Heroku"]},
    "Contenedores sin servidor": {
        "gcp": "Cloud Run", "aws": "Amazon ECS Express Mode", "azure": "Azure Container Apps", "capa": "Cómputo",
        "uso": "Contenedores que escalan solos, sin administrar servidores",
        "cobro": "Por CPU y memoria mientras atiende solicitudes; sin tráfico puede bajar a cero",
        "alias": ["AWS App Runner", "App Runner", "AWS Fargate", "Fargate", "Container Apps"]},
    "Funciones sin servidor": {
        "gcp": "Cloud Run functions", "aws": "AWS Lambda", "azure": "Azure Functions", "capa": "Cómputo",
        "uso": "Funciones pequeñas que responden a eventos",
        "cobro": "Por número de invocaciones y tiempo de ejecución", "alias": ["Cloud Functions", "Lambda"]},
    "Kubernetes gestionado": {
        "gcp": "Google Kubernetes Engine (GKE)", "aws": "Amazon EKS", "azure": "Azure Kubernetes Service (AKS)",
        "capa": "Cómputo", "uso": "Clústeres de contenedores con Kubernetes",
        "cobro": "Por los nodos (o los pods en modo Autopilot) y una tarifa por clúster",
        "alias": ["GKE", "EKS", "AKS", "Kubernetes"]},
    "Registro de imágenes": {
        "gcp": "Artifact Registry", "aws": "Amazon ECR", "azure": "Azure Container Registry", "capa": "Operación",
        "uso": "Guarda las imágenes de contenedores", "cobro": "Por GB guardado y datos que salen",
        "alias": ["ECR", "ACR", "Container Registry", "Docker Hub"]},
    "Mensajería (publicar y suscribir)": {
        "gcp": "Pub/Sub", "aws": "Amazon SNS y Amazon SQS", "azure": "Azure Service Bus", "capa": "Integración",
        "uso": "Mensajes entre sistemas desacoplados", "cobro": "Por volumen de mensajes",
        "alias": ["SNS", "SQS", "Service Bus", "Event Hubs", "Kafka", "Kinesis Data Streams"]},
    "Procesamiento de flujos de datos": {
        "gcp": "Dataflow", "aws": "Amazon Managed Service for Apache Flink", "azure": "Azure Stream Analytics",
        "capa": "Integración", "uso": "Procesa datos por lotes o en tiempo real",
        "cobro": "Por los recursos de los trabajadores mientras corre el trabajo",
        "alias": ["Apache Beam", "Kinesis Data Analytics", "Stream Analytics", "Flink"]},
    "Procesamiento con Spark": {
        "gcp": "Dataproc", "aws": "Amazon EMR", "azure": "Azure Databricks", "capa": "Integración",
        "uso": "Clústeres de Apache Spark gestionados", "cobro": "Por las máquinas del clúster mientras existe",
        "alias": ["Spark", "Databricks", "EMR", "Hadoop"]},
    "Plataforma IoT": {
        "gcp": "Sin servicio propio desde 2023 (socios y Pub/Sub)", "aws": "AWS IoT Core", "azure": "Azure IoT Hub",
        "capa": "Integración", "uso": "Conecta y administra dispositivos con sensores",
        "cobro": "Por mensajes de los dispositivos", "alias": ["IoT Core", "IoT Hub"]},
    "Orquestación de flujos de trabajo": {
        "gcp": "Cloud Composer", "aws": "Amazon MWAA", "azure": "Azure Data Factory", "capa": "Integración",
        "uso": "Programa y encadena tareas de datos", "cobro": "Por el entorno encendido o por ejecuciones",
        "alias": ["Airflow", "Apache Airflow", "Data Factory", "Step Functions", "Workflows"]},
    "Plataforma de aprendizaje automático": {
        "gcp": "Gemini Enterprise Agent Platform (antes Vertex AI)", "aws": "Amazon SageMaker AI",
        "azure": "Azure Machine Learning", "capa": "IA",
        "uso": "Entrenar, registrar, desplegar y vigilar modelos",
        "cobro": "Por horas de entrenamiento y por endpoints encendidos",
        "alias": ["Vertex AI", "SageMaker", "Azure ML", "MLflow"]},
    "Modelos de IA generativa por API": {
        "gcp": "Gemini API", "aws": "Amazon Bedrock", "azure": "Microsoft Foundry", "capa": "IA",
        "uso": "Modelos de lenguaje e imagen por API", "cobro": "Por tokens de entrada y de salida",
        "alias": ["Gemini", "Bedrock", "Azure OpenAI", "Azure AI Foundry", "LLM", "OpenAI"]},
    "Búsqueda vectorial": {
        "gcp": "Vector Search (Agent Platform)", "aws": "Amazon OpenSearch Service", "azure": "Azure AI Search",
        "capa": "IA", "uso": "Busca por significado con embeddings, base de RAG",
        "cobro": "Por nodos o capacidad del índice", "alias": ["pgvector", "OpenSearch", "Pinecone", "embeddings"]},
    "Red privada virtual": {
        "gcp": "Virtual Private Cloud (VPC)", "aws": "Amazon VPC", "azure": "Azure Virtual Network",
        "capa": "Seguridad y red", "uso": "Red aislada para los recursos de la organización",
        "cobro": "La red no cobra; se cobra el tráfico de salida y algunos componentes", "alias": ["VPC", "VNet"]},
    "Balanceo de carga": {
        "gcp": "Cloud Load Balancing", "aws": "Elastic Load Balancing", "azure": "Azure Load Balancer",
        "capa": "Seguridad y red", "uso": "Reparte las solicitudes entre varias máquinas o zonas",
        "cobro": "Por reglas configuradas y datos procesados",
        "alias": ["Load Balancer", "ELB", "ALB", "Application Gateway"]},
    "Gestión de identidades y accesos": {
        "gcp": "Identity and Access Management (IAM)", "aws": "AWS IAM", "azure": "Microsoft Entra ID y Azure RBAC",
        "capa": "Seguridad y red", "uso": "Quién puede hacer qué sobre cada recurso", "cobro": "Sin costo",
        "alias": ["IAM", "Entra ID", "Azure Active Directory", "RBAC", "cuentas de servicio"]},
    "Gestión de secretos": {
        "gcp": "Secret Manager", "aws": "AWS Secrets Manager", "azure": "Azure Key Vault", "capa": "Seguridad y red",
        "uso": "Guarda claves y contraseñas fuera del código", "cobro": "Por secretos guardados y accesos",
        "alias": ["Key Vault", "Secrets Manager", "variables de entorno"]},
    "Monitoreo y métricas": {
        "gcp": "Cloud Monitoring", "aws": "Amazon CloudWatch", "azure": "Azure Monitor", "capa": "Operación",
        "uso": "Métricas, tableros y alertas del sistema", "cobro": "Capa gratuita y luego por volumen de métricas",
        "alias": ["CloudWatch", "Prometheus", "Grafana"]},
    "Registros (logs)": {
        "gcp": "Cloud Logging", "aws": "Amazon CloudWatch Logs", "azure": "Azure Monitor Logs", "capa": "Operación",
        "uso": "Guarda y busca los mensajes de las apps", "cobro": "Por GB de registros guardados, con capa gratuita",
        "alias": ["logs", "Log Analytics", "CloudWatch Logs"]},
    "Construcción automática (CI/CD)": {
        "gcp": "Cloud Build", "aws": "AWS CodeBuild", "azure": "Azure Pipelines", "capa": "Operación",
        "uso": "Construye y prueba cada cambio del repositorio", "cobro": "Por minutos de construcción, con capa gratuita",
        "alias": ["GitHub Actions", "CodePipeline", "Jenkins", "GitLab CI", "Auto-Deploy"]},
    "Infraestructura como código": {
        "gcp": "Infrastructure Manager (Terraform)", "aws": "AWS CloudFormation", "azure": "Azure Resource Manager (Bicep)",
        "capa": "Operación", "uso": "Crea la infraestructura desde archivos",
        "cobro": "Casi sin costo; se cobran los recursos que crea", "alias": ["Terraform", "Pulumi", "Bicep", "CloudFormation"]},
    "Costos y presupuestos": {
        "gcp": "Cloud Billing (presupuestos y alertas)", "aws": "AWS Budgets", "azure": "Microsoft Cost Management",
        "capa": "Operación", "uso": "Muestra el gasto y avisa al acercarse a un monto", "cobro": "Sin costo",
        "alias": ["presupuesto", "alertas de presupuesto", "Cost Explorer", "FinOps"]},
}

# Buenas prácticas: (pilar, qué se revisa, categorías que la cumplen, sugerencia si falta)
PRACTICAS = [
    ("Seguridad", "Las claves están fuera del código",
     ["Gestión de secretos"], "Agregar un gestor de secretos para las claves y contraseñas."),
    ("Seguridad", "Hay permisos por persona y por servicio",
     ["Gestión de identidades y accesos"], "Definir con IAM quién puede hacer qué, con el menor permiso posible."),
    ("Seguridad", "Lo interno va por una red privada",
     ["Red privada virtual"], "Ubicar bases de datos y servicios internos en una red privada (VPC)."),
    ("Confiabilidad", "El cómputo escala o se recupera solo",
     ["Contenedores sin servidor", "Funciones sin servidor", "Kubernetes gestionado",
      "Grupos de máquinas autoescalables", "Plataforma para apps (PaaS)"],
     "Usar un servicio que escale solo (contenedores sin servidor, funciones o un grupo autoescalable)."),
    ("Confiabilidad", "Los datos están en un servicio gestionado",
     ["Almacenamiento de objetos", "Base de datos relacional", "Base de datos NoSQL de documentos",
      "Almacén de datos analítico", "Archivos compartidos"],
     "Guardar los datos en un servicio gestionado, con copias automáticas, y no dentro de una máquina."),
    ("Excelencia operativa", "Se puede vigilar qué pasa",
     ["Monitoreo y métricas", "Registros (logs)"], "Agregar monitoreo y registros para ver errores y alertas."),
    ("Excelencia operativa", "El despliegue es automático y repetible",
     ["Construcción automática (CI/CD)", "Infraestructura como código"],
     "Automatizar el despliegue con CI/CD o describir la infraestructura como código."),
    ("Costo", "El gasto está vigilado",
     ["Costos y presupuestos"], "Crear un presupuesto con alertas para no llevarse sorpresas en la factura."),
]

# Plantillas de referencia. Cada línea: "Origen [categoría] > Destino [categoría] : acción"
PLANTILLAS = {
    "Web o API con contenedores": {
        "descripcion": "Una app web o una API en un contenedor que escala solo, con base de datos y clave protegida.",
        "flechas": [
            "Usuarios [Externo] > API en contenedor [Contenedores sin servidor] : HTTPS",
            "API en contenedor [Contenedores sin servidor] > Base de datos [Base de datos relacional] : consulta",
            "API en contenedor [Contenedores sin servidor] > Clave de la API [Gestión de secretos] : la lee",
            "Repositorio [Externo] > Construcción [Construcción automática (CI/CD)] : cada commit",
            "Construcción [Construcción automática (CI/CD)] > Imágenes [Registro de imágenes] : publica",
            "Imágenes [Registro de imágenes] > API en contenedor [Contenedores sin servidor] : despliega",
        ]},
    "Analítica por lotes": {
        "descripcion": "Archivos que llegan cada día, se transforman con Spark y se analizan en un almacén de datos.",
        "flechas": [
            "Archivos CSV [Externo] > Lago de datos [Almacenamiento de objetos] : carga diaria",
            "Programador [Orquestación de flujos de trabajo] > Transformación [Procesamiento con Spark] : lanza",
            "Lago de datos [Almacenamiento de objetos] > Transformación [Procesamiento con Spark] : lee",
            "Transformación [Procesamiento con Spark] > Almacén [Almacén de datos analítico] : escribe",
            "Almacén [Almacén de datos analítico] > Tablero [Externo] : consultas",
        ]},
    "Tiempo real con sensores": {
        "descripcion": "Lecturas de sensores que se procesan al llegar, con tablero y alertas.",
        "flechas": [
            "Sensores [Externo] > Ingesta [Mensajería (publicar y suscribir)] : publican",
            "Ingesta [Mensajería (publicar y suscribir)] > Procesamiento [Procesamiento de flujos de datos] : entrega",
            "Procesamiento [Procesamiento de flujos de datos] > Almacén [Almacén de datos analítico] : escribe",
            "Procesamiento [Procesamiento de flujos de datos] > Alertas [Funciones sin servidor] : eventos",
            "Almacén [Almacén de datos analítico] > Tablero [Externo] : consultas",
            "Procesamiento [Procesamiento de flujos de datos] > Métricas [Monitoreo y métricas] : reporta",
        ]},
    "Modelo de ML en producción": {
        "descripcion": "Entrenamiento programado de un modelo y una API que sirve predicciones.",
        "flechas": [
            "Datos históricos [Almacenamiento de objetos] > Entrenamiento [Plataforma de aprendizaje automático] : alimentan",
            "Programador [Orquestación de flujos de trabajo] > Entrenamiento [Plataforma de aprendizaje automático] : reentrena",
            "Entrenamiento [Plataforma de aprendizaje automático] > API de predicción [Contenedores sin servidor] : despliega el modelo",
            "Usuarios [Externo] > API de predicción [Contenedores sin servidor] : piden predicciones",
            "API de predicción [Contenedores sin servidor] > Métricas [Monitoreo y métricas] : reporta",
        ]},
    "Asistente con IA generativa (RAG)": {
        "descripcion": "Una app que responde preguntas con documentos propios y un modelo de lenguaje.",
        "flechas": [
            "Usuarios [Externo] > App web [Contenedores sin servidor] : preguntan",
            "Documentos [Almacenamiento de objetos] > Índice vectorial [Búsqueda vectorial] : se indexan",
            "App web [Contenedores sin servidor] > Índice vectorial [Búsqueda vectorial] : busca",
            "App web [Contenedores sin servidor] > Modelo de lenguaje [Modelos de IA generativa por API] : pregunta con contexto",
            "App web [Contenedores sin servidor] > Clave del modelo [Gestión de secretos] : la lee",
        ]},
    "Esta app en la nube": {
        "descripcion": "El propio Arquitecto en la nube, publicado con servicios de un proveedor en lugar de Render.",
        "flechas": [
            "Estudiantes [Externo] > App Gradio [Contenedores sin servidor] : HTTPS",
            "App Gradio [Contenedores sin servidor] > Gemini [Modelos de IA generativa por API] : consulta",
            "App Gradio [Contenedores sin servidor] > GEMINI_API_KEY [Gestión de secretos] : la lee",
            "GitHub [Externo] > Construcción [Construcción automática (CI/CD)] : cada commit",
            "Construcción [Construcción automática (CI/CD)] > Imágenes [Registro de imágenes] : publica",
            "Imágenes [Registro de imágenes] > App Gradio [Contenedores sin servidor] : despliega",
            "App Gradio [Contenedores sin servidor] > Registros [Registros (logs)] : escribe",
        ]},
}

# Proyectos de ejemplo para la pestaña Diseñar
CASOS = {
    "Caso 1: tarifas de taxi": (
        "API que recibe la distancia y la hora de un viaje en taxi y devuelve la tarifa estimada con un modelo "
        "de machine learning. Los datos históricos de viajes llegan cada noche en archivos CSV y el modelo se "
        "reentrena cada semana."),
    "Caso 2: sensores de cultivos": (
        "Sensores de humedad y temperatura en 200 cultivos envían una lectura cada minuto. Se necesita un tablero "
        "en tiempo real y una alerta cuando la humedad baje del 30 %."),
    "Caso 3: asistente de reglamentos": (
        "Asistente que responde preguntas de los estudiantes usando los reglamentos de la universidad en PDF, "
        "con una página web sencilla y pocos usuarios al mismo tiempo."),
}

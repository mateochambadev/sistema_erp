# Arquitectura del Sistema ERP

## 1. Diagrama de Componentes y Despliegue Local

```mermaid
flowchart TB
    subgraph PC_Cliente["PC del Negocio (Windows / Linux + Docker)"]
        Browser["Navegador Web (Caja / Admin)"]
        
        subgraph Docker_Network["Red Interna Docker (erp-net)"]
            FE["Frontend Container<br/>React + Vite (Puerto 5173 / 80)"]
            BE["Backend Container<br/>Python + FastAPI (Puerto 8000)"]
            DB[("Database Container<br/>PostgreSQL 16 (Puerto 5432)")]
            Vol[("Volumen Persistente<br/>pgdata")]
        end
        
        Cert["Firma Electrónica (.p12)<br/>Almacenamiento Local Seguro"]
    end

    SRI["Web Services SRI Ecuador<br/>(Recepción y Autorización SOAP)"]

    Browser -- "HTTP / REST JSON" --> FE
    FE -- "API REST / JWT" --> BE
    BE -- "SQLAlchemy / Asyncpg" --> DB
    DB --- Vol
    BE -- "Lee certificado para firmar XML" --> Cert
    BE -- "HTTPS / SOAP XML" --> SRI

    * **Qué estás definiendo aquí:**
  * **Aislamiento y persistencia:** El volumen `pgdata` garantiza que aunque reinicies o actualices el contenedor de PostgreSQL, los datos de ventas e inventario del cliente no se borren.
  * **Seguridad de firma:** El archivo `.p12` del contribuyente reside localmente y solo el backend accede a él para firmar los comprobantes XML.

---

### Paso 3: Diseñar el Diagrama de Secuencia del Flujo Crítico (Venta + Inventario + SRI)

Este es el corazón de tu ERP. Define el orden exacto de operaciones para evitar que se cobre una venta sin descontar stock o que una caída de internet con el SRI bloquee la caja del micromercado.

Agrega este segundo bloque debajo del anterior en `docs/arquitectura.md`:

```markdown
## 2. Diagrama de Secuencia: Venta POS y Facturación Electrónica

```mermaid
sequenceDiagram
    autonumber
    actor Cajero
    participant POS as Frontend (React POS)
    participant API as Backend (FastAPI)
    participant DB as PostgreSQL
    participant SRI as Web Services SRI

    Cajero->>POS: Escanea productos y confirma cobro
    POS->>API: POST /api/v1/ventas (items, cliente, pago)
    
    rect rgb(30, 45, 60)
        note right of API: Transacción Atómica en BD
        API->>DB: Verifica stock disponible
        DB-->>API: Stock OK
        API->>DB: Registra Venta + Detalles
        API->>DB: Descuenta Stock y crea Movimiento Kardex
        API->>DB: Guarda Factura con estado "PENDIENTE_SRI"
    end

    API-->>POS: 201 Created (Ticket / Comprobante interno listo)
    POS-->>Cajero: Imprime comprobante / Permite seguir cobrando

    note over API,SRI: Proceso de autorización (síncrono rápido o cola en segundo plano)
    API->>API: Genera XML (v2.10/vigente), Clave de Acceso y firma con .p12
    API->>SRI: Envia XML firmado (Recepción)
    SRI-->>API: RECIBIDA
    API->>SRI: Consulta estado (Autorización)
    SRI-->>API: AUTORIZADO + Número de Autorización
    API->>DB: Actualiza Factura a "AUTORIZADA" y guarda XML/RIDE

    * **Decisión arquitectónica clave:** Separar el registro transaccional de la venta/inventario del envío al SRI evita que el cajero quede congelado si los servidores del SRI están lentos o intermitentes (un problema muy común en Ecuador). Si queda en `PENDIENTE_SRI`, un proceso de reintento lo autoriza automáticamente cuando vuelva la conexión.

---

### Paso 4: Definir la Estructura Modular del Backend y Frontend

Antes de pasar a modelar tablas en **CDE-6**, deja plasmada la arquitectura interna de carpetas para mantener orden:

```markdown
## 3. Arquitectura Interna de Carpetas

### Backend (`backend/app/`)
- `core/`: Configuración (`config.py`), conexión a BD (`database.py`), seguridad/JWT.
- `models/`: Modelos ORM (SQLAlchemy) -> Productos, Categorías, Inventario, Ventas, Facturas.
- `schemas/`: Esquemas Pydantic para validación de entrada/salida.
- `api/v1/`: Endpoints agrupados por dominio (`productos.py`, `ventas.py`, `inventario.py`, `sri.py`).
- `services/`: Lógica de negocio pura (cálculo de impuestos IVA 15%/0%, generación XML SRI, firma XAdES-BES).

### Frontend (`frontend/src/`)
- `pages/`: Vistas principales (`POS.jsx`, `Productos.jsx`, `Inventario.jsx`, `Facturas.jsx`).
- `components/`: Componentes reutilizables (buscador rápido, carrito de venta, modales).
- `services/`: Clientes Axios/Fetch hacia FastAPI.
```mermaid
erDiagram
    CATEGORIAS ||--o{ PRODUCTOS : agrupa
    IMPUESTOS ||--o{ PRODUCTOS : grava
    PRODUCTOS ||--o{ HISTORIAL_PRECIOS : registra
    PRODUCTOS ||--o{ MOVIMIENTOS_INVENTARIO : registra
    PRODUCTOS ||--o{ DETALLE_VENTAS : incluye
    CLIENTES ||--o{ VENTAS : realiza
    VENTAS ||--|{ DETALLE_VENTAS : contiene
    VENTAS ||--o| COMPROBANTES_ELECTRONICOS : genera

    CATEGORIAS {
        bigint id PK
        varchar nombre
        boolean activo
    }
    IMPUESTOS {
        bigint id PK
        varchar codigo_sri
        varchar descripcion
        numeric porcentaje
    }
    PRODUCTOS {
        bigint id PK
        bigint categoria_id FK
        bigint impuesto_id FK
        varchar codigo_barras
        varchar nombre
        numeric precio_venta
        numeric stock_actual
        numeric stock_minimo
        boolean activo
    }
    HISTORIAL_PRECIOS {
        bigint id PK
        bigint producto_id FK
        numeric precio_venta
        timestamptz fecha_inicio
        timestamptz fecha_fin
        varchar motivo
    }
    MOVIMIENTOS_INVENTARIO {
        bigint id PK
        bigint producto_id FK
        varchar tipo_movimiento
        numeric cantidad
        numeric costo_unitario
        varchar referencia
        timestamptz creado_en
    }
    CLIENTES {
        bigint id PK
        varchar tipo_identificacion
        varchar identificacion
        varchar razon_social
        varchar correo
        varchar direccion
    }
    VENTAS {
        bigint id PK
        bigint cliente_id FK
        varchar numero_comprobante
        numeric subtotal
        numeric total_impuesto
        numeric total
        varchar estado
        timestamptz fecha_emision
    }
    DETALLE_VENTAS {
        bigint id PK
        bigint venta_id FK
        bigint producto_id FK
        numeric cantidad
        numeric precio_unitario
        numeric descuento
        numeric porcentaje_impuesto
        numeric valor_impuesto
        numeric subtotal_linea
    }
    COMPROBANTES_ELECTRONICOS {
        bigint id PK
        bigint venta_id FK
        varchar clave_acceso
        varchar numero_autorizacion
        varchar estado_sri
        text mensaje_sri
        timestamptz autorizado_en
    }
```
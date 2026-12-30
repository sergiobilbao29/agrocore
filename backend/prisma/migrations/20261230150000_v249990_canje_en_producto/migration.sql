-- v2.499.90 - Cuenta de canje en kilos de PRODUCTO (ej. expeller), ademas de soja.
-- Solo agrega dos columnas opcionales: los movimientos existentes quedan igual (en soja).
ALTER TABLE "CanjeCtaMov" ADD COLUMN IF NOT EXISTS "cuentaProductoId" TEXT;
ALTER TABLE "CanjeCtaMov" ADD COLUMN IF NOT EXISTS "kgCuenta" DOUBLE PRECISION;

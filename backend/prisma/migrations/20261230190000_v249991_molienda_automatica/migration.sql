-- v2.499.91 - Molienda automatica (se activa por formula) + tildes de carga historica en el ticket.
-- Solo agrega columnas: no cambia ningun dato existente y la molienda automatica arranca apagada.
ALTER TABLE "FormulaMolienda" ADD COLUMN IF NOT EXISTS "autoMoliendaDesde" TIMESTAMP(3);
ALTER TABLE "ParteMolienda" ADD COLUMN IF NOT EXISTS "origenRef" TEXT;
CREATE INDEX IF NOT EXISTS "ParteMolienda_companyId_origenRef_idx" ON "ParteMolienda" ("companyId", "origenRef");
ALTER TABLE "Ticket" ADD COLUMN IF NOT EXISTS "yaPagado" BOOLEAN NOT NULL DEFAULT false;
ALTER TABLE "Ticket" ADD COLUMN IF NOT EXISTS "yaEnStock" BOOLEAN NOT NULL DEFAULT false;

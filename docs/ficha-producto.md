# Ficha de Producto: Skeilo POS

> Esta ficha documenta el producto **tal como existe hoy**, no una idea nueva. Se apoya en `docs/auditoria-legado.md`, en el código del backend y en una entrevista sobre su uso.

## 1. ¿Qué problema resuelve?

Operar todo el local en un solo sistema: pedidos, cobro, caja e inventario.

## 2. ¿Para quién?

- **Usuario principal**: el dueño o administrador de una heladería. Configura el menú, controla caja e inventario y revisa reportes.
- **Otros roles**: cajero (cobra y maneja el turno), mesero (toma y confirma pedidos), comensal (pide desde la mesa por QR) y super admin de la plataforma (gestiona negocios y planes).

## 3. ¿Cómo lo usan hoy y qué les falta?

Hay negocios reales usándolo a diario.

**Lo que hoy cubre**

- Pedidos en mesa por QR, para llevar y a domicilio, con estados de cocina.
- Cobro con cuentas divididas y pagos mixtos, turnos de caja con arqueo y factura interna.
- Catálogo con variantes, recetas, toppings y promociones; inventario, proveedores y compras.
- Reportes, usuarios y roles, planes con límites y auditoría.

**Lo que duele**

- **Errores en el cobro.** La auditoría encontró que un pedido ya pagado se puede volver a cobrar y que las facturas de cobros por pedido salen sin el prefijo del negocio.
- **Cierres de caja.** El arqueo existe, pero da problemas. Causa sin identificar.
- **Pagos por transferencia.** No se verifican contra el banco o la billetera: el personal revisa el comprobante y lo aprueba o rechaza.
- **Sin factura electrónica.** Las facturas son internas. El modelo ya reserva los campos para la DIAN, sin uso; está previsto a futuro.

## 4. ¿Qué hace el producto hoy? (en una frase)

Skeilo POS es un punto de venta para heladerías que permite al dueño manejar pedidos, cobro, caja e inventario en un solo sistema.

## 5. ¿Cómo sabemos que funciona?

- **Métrica**: porcentaje de turnos de caja que cierran sin diferencia.
- **Valor actual**: sin medir todavía. El sistema ya registra el monto contado en cada cierre y exige una nota cuando hay diferencia.

## 6. ¿Qué NO es este producto?

- No es software contable: no lleva contabilidad, impuestos ni nómina.
- No es una pasarela de pagos: no mueve dinero ni valida transferencias por sí mismo.
- No es una app de domicilios: admite pedidos a domicilio del local, pero no es un marketplace ni gestiona repartidores.

---

**Nombre del producto:** Skeilo POS

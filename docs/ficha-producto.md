# Ficha de Producto: Skeilo POS

**Skeilo POS es el sistema con el que una heladería toma pedidos, cobra, cuadra la caja y controla lo que le queda en inventario.** El cliente puede pedir desde su mesa escaneando un código QR. Hay negocios reales usándolo a diario.

> Describe el producto **tal como existe hoy**. Se basa en `docs/auditoria-legado.md`, en el código del servidor (este repositorio) y en una entrevista sobre su uso.

## 1. ¿Qué problema resuelve?

Permite operar todo el local en un solo sistema, en vez de repartirlo entre papel, hojas de cálculo y herramientas sueltas.

## 2. ¿Para quién?

- **Usuario principal**: el dueño o administrador de una heladería. Arma el menú, vigila la caja y el inventario, y revisa los reportes.
- **También lo usan**: el cajero (cobra), el mesero (toma y confirma pedidos), el cliente (pide desde la mesa) y el equipo de Skeilo (da de alta negocios y administra sus planes).

## 3. ¿Cómo lo usan hoy y qué les falta?

**Lo que ya hace**

- Recibe pedidos en la mesa, para llevar y a domicilio, y muestra a la cocina en qué va cada uno.
- Cobra, incluso con la cuenta dividida o con varios medios de pago, y emite una factura interna.
- Registra cada turno de caja y el conteo del dinero al cerrarlo.
- Administra productos, recetas, promociones, existencias, proveedores y compras.
- Entrega reportes y controla qué puede hacer cada usuario.

**Lo que duele**

- **Errores al cobrar.** El servidor permite cobrar dos veces un mismo pedido, y las facturas de los cobros hechos desde un pedido salen sin el prefijo que identifica al negocio en la numeración.
- **Cierres de caja.** Dan problemas; todavía no se sabe por qué.
- **Pagos por transferencia.** El sistema no confirma que el dinero llegó: una persona revisa el comprobante y lo aprueba o lo rechaza.
- **Factura electrónica.** No la emite. Está prevista a futuro.

## 4. ¿Qué hace el producto hoy? (en una frase)

Skeilo POS es un punto de venta para heladerías que permite al dueño manejar pedidos, cobro, caja e inventario en un solo sistema.

## 5. ¿Cómo sabemos que funciona?

- **Métrica**: de cada 100 cierres de caja, cuántos cuadran sin que sobre ni falte dinero.
- **Valor actual**: sin medir todavía. El sistema ya guarda el dinero contado en cada cierre y exige una explicación cuando hay diferencia.

## 6. ¿Qué NO es este producto?

- No es un programa de contabilidad: no lleva libros, impuestos ni nómina.
- No es una pasarela de pagos: no mueve dinero ni valida transferencias por sí mismo.
- No es una aplicación de domicilios: recibe los pedidos a domicilio del propio local, pero no conecta clientes con negocios ni administra repartidores.

## Supuestos sin validar

Damos estas tres cosas por ciertas sobre el uso actual, pero nadie las ha comprobado.

| Supuesto | Por qué está en duda | Cómo comprobarlo |
|---|---|---|
| Los negocios usan el pedido desde la mesa con código QR. | Sabemos que usan el sistema a diario, no qué partes usan. | Contar, por negocio, cuántos pedidos hace el cliente y cuántos registra el personal. |
| El problema al cerrar la caja es que el dinero no cuadra. | El sistema tampoco deja cerrar mientras quede en el negocio un pedido sin cobrar o sin marcar como entregado. La métrica de la sección 5 no vería ese caso. | Preguntar a quien cierra la caja qué le pasa la última vez que tuvo problemas. |
| Los errores al cobrar de la sección 3 les ocurren a los negocios. | Se encontraron leyendo el código. No se ha revisado si la pantalla impide el doble cobro ni si ha pasado alguna vez. | Buscar en los datos reales pedidos con dos ventas y probar a repetir un cobro en la aplicación, en un entorno de pruebas. |

## Dónde la deuda técnica contradice lo anterior

Comparación con `docs/auditoria-legado.md`. En estos tres puntos el producto no cumple del todo lo que esta ficha dice que hace.

| La ficha dice | La auditoría encontró | Prioridad |
|---|---|---|
| Cobra los pedidos. | Un pedido ya pagado se puede volver a cobrar, lo que crea una segunda venta y una segunda factura. | Alta |
| Emite una factura interna. | La numeración no es uniforme: los cobros hechos desde un pedido salen sin el prefijo del negocio, a diferencia de los de mostrador y cierre de mesa. | Alta |
| Controla qué puede hacer cada usuario. | Hay contraseñas escritas en el repositorio, que es público, incluida la de ejemplo del administrador de la plataforma. Además, algunas librerías de inicio de sesión tienen fallos de seguridad publicados. Falta confirmar que el sistema en uso no tenga esas contraseñas. | Alta |

---

**Nombre del producto:** Skeilo POS

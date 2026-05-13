"""
Demostración ejecutable: ≥10 operaciones (válidas e inválidas) para Software FJ.
Muestra try/except, try/except/else, try/except/finally y encadenamiento (raise ... from).
"""

from __future__ import annotations

from software_fj.cliente import Cliente
from software_fj.excepciones import ErrorSoftwareFJ
from software_fj.gestor import GestorSoftwareFJ
from software_fj.logger_sistema import obtener_logger, registrar_evento
from software_fj.servicios import AlquilerEquipos, AsesoriaEspecializada, ReservaSala


def imprimir_titulo(texto: str) -> None:
    print("\n" + "=" * 60)
    print(texto)
    print("=" * 60)


def main() -> None:
    obtener_logger()
    registrar_evento("=== Inicio demostración Software FJ ===")

    gestor = GestorSoftwareFJ()
    imprimir_titulo("Software FJ — Demostración integral (sin base de datos)")

    # 1) Cliente válido
    def op1():
        c = Cliente("C-001", "Ana Pérez", "ana.perez@mail.com", "3001234567", "DOC1001")
        gestor.registrar_cliente(c)
        print("1) Cliente válido registrado:", c)

    gestor.manejar_operacion("Op1_cliente_valido", op1)

    # 2) Cliente inválido (correo mal formado) — try / except / else / finally en la demo
    def op2():
        try:
            Cliente("C-002", "Luis Gómez", "correo-sin-arroba", "3009876543", "DOC2002")
        except ErrorSoftwareFJ as e:
            print("2) Error esperado (correo inválido):", e)
        else:
            print("2) No se esperaba cliente inválido creado.")
        finally:
            print("2) Fin validación cliente inválido (finally).")

    gestor.manejar_operacion("Op2_cliente_invalido", op2)

    # 3) Cliente desde dict con campos faltantes
    def op3():
        try:
            Cliente.desde_diccionario({"identificador": "C-003", "nombre_completo": "X"})
        except ErrorSoftwareFJ as e:
            print("3) Parámetros faltantes:", e)

    gestor.manejar_operacion("Op3_dict_incompleto", op3)

    # 4) Servicio sala correcto
    def op4():
        s = ReservaSala("SALA-A", "Sala Innovación", 45.0, capacidad_maxima=8)
        gestor.registrar_servicio(s)
        print("4) Servicio sala OK:", s.describir())

    gestor.manejar_operacion("Op4_servicio_sala", op4)

    # 5) Servicio alquiler con tarifa inválida
    def op5():
        try:
            AlquilerEquipos("EQ-01", "Laptop", -10.0, costo_logistica_fijo=15.0)
        except ErrorSoftwareFJ as e:
            print("5) Creación incorrecta de servicio (tarifa negativa):", e)

    gestor.manejar_operacion("Op5_servicio_invalido", op5)

    # 6) Servicios adicionales correctos
    def op6():
        gestor.registrar_servicio(
            AlquilerEquipos("EQ-01", "Laptop premium", 12.5, costo_logistica_fijo=20.0)
        )
        gestor.registrar_servicio(
            AsesoriaEspecializada("ASE-1", "Arquitectura cloud", 80.0, factor_especializacion=2.2)
        )
        print("6) Servicios de alquiler y asesoría registrados.")

    gestor.manejar_operacion("Op6_servicios_ok", op6)

    # 7) Intento duplicar servicio
    def op7():
        try:
            gestor.registrar_servicio(ReservaSala("SALA-A", "Otra sala", 30.0, 4))
        except ErrorSoftwareFJ as e:
            print("7) Duplicado de código de servicio:", e)

    gestor.manejar_operacion("Op7_servicio_duplicado", op7)

    # 8) Reserva exitosa (sala)
    def op8():
        r = gestor.crear_reserva("R-100", "C-001", "SALA-A", 2.0, {"personas": 4})
        monto = r.procesar()
        r.confirmar()
        print("8) Reserva confirmada", r.codigo, "monto", monto, "estado", r.estado)

    gestor.manejar_operacion("Op8_reserva_sala_ok", op8)

    # 9) Reserva fallida (capacidad excedida) + encadenamiento
    def op9():
        r = gestor.crear_reserva("R-101", "C-001", "SALA-A", 1.0, {"personas": 99})
        try:
            r.procesar()
        except ErrorSoftwareFJ as e:
            print("9) Reserva rechazada:", e)
            if e.__cause__:
                print("    Causa encadenada (__cause__):", e.__cause__)

    gestor.manejar_operacion("Op9_reserva_capacidad", op9)

    # 10) Servicio no disponible
    def op10():
        sala_off = ReservaSala("SALA-Z", "Sala mantenimiento", 10.0, 5, disponible=False)
        gestor.registrar_servicio(sala_off)
        r = gestor.crear_reserva("R-102", "C-001", "SALA-Z", 1.0, {"personas": 2})
        try:
            r.procesar()
        except ErrorSoftwareFJ as e:
            print("10) Servicio no disponible:", e)

    gestor.manejar_operacion("Op10_servicio_off", op10)

    # 11) Cálculo con impuesto y descuento (sobrecarga / parámetros opcionales)
    def op11():
        eq = gestor.obtener_servicio("EQ-01")
        assert eq is not None
        eq.preparar_contexto_reserva(unidades=3)
        try:
            base = eq.calcular_costo(4.0)
            con_iva = eq.calcular_costo(4.0, impuesto_pct=19.0)
            mixto = eq.calcular_costo(4.0, impuesto_pct=19.0, descuento_pct=10.0)
            print("11) Costos alquiler 4h, 3 und — base:", base, "IVA:", con_iva, "mixto:", mixto)
        finally:
            eq.limpiar_contexto_reserva()

    gestor.manejar_operacion("Op11_costos_sobrecarga", op11)

    # 12) Cancelación de reserva pendiente ficticia + asesoría sin tema
    def op12():
        r = gestor.crear_reserva("R-103", "C-001", "ASE-1", 1.5, {"tema": "Kubernetes seguridad"})
        r.procesar()
        r.cancelar("Cambio de agenda cliente")
        print("12) Tras cancelar:", r.codigo, r.estado)
        r2 = gestor.crear_reserva("R-104", "C-001", "ASE-1", 1.0, {})
        try:
            r2.procesar()
        except ErrorSoftwareFJ as e:
            print("12b) Asesoría sin tema:", e)

    gestor.manejar_operacion("Op12_cancelar_y_param", op12)

    # 13) Cálculo inconsistente (descuento imposible)
    def op13():
        ase = gestor.obtener_servicio("ASE-1")
        assert ase is not None
        try:
            ase.calcular_costo(2.0, descuento_pct=150.0)
        except ErrorSoftwareFJ as e:
            print("13) Cálculo inconsistente:", e)

    gestor.manejar_operacion("Op13_calculo_inconsistente", op13)

    imprimir_titulo("Resumen en memoria")
    print(gestor.listar_resumen())
    print("Log de eventos en: logs/software_fj.log")
    registrar_evento("=== Fin demostración Software FJ ===")


if __name__ == "__main__":
    main()

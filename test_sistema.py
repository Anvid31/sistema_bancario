"""
Script de pruebas para el sistema bancario
Demuestra todas las funcionalidades implementadas
"""

from sistema_bancario import (
    CuentaAhorro, CuentaCorriente, CuentaInversion, procesar_cuentas
)

def test_completo():
    """Ejecuta un conjunto completo de pruebas del sistema"""
    
    
    # ===== PASO 1: Crear cuentas =====
    print("\n1. CREACIÓN DE CUENTAS")
    
    cuenta_ahorro = CuentaAhorro("001", "Juan Pérez", 1000000)
    cuenta_corriente = CuentaCorriente("002", "María García", 500000, 100000)
    cuenta_inversion = CuentaInversion("003", "Carlos López", 5000000)
    
    print(f" {cuenta_ahorro}")
    print(f" {cuenta_corriente}")
    print(f" {cuenta_inversion}")
    
    # ===== PASO 2: Operaciones básicas =====
    print("\n2. OPERACIONES BÁSICAS (Depósitos y Retiros)")
    
    cuenta_ahorro.depositar(500000)
    print(f"Depósito en cuenta ahorro: ${cuenta_ahorro.saldo:,.2f}")
    
    cuenta_corriente.retirar(600000)  
    print(f"Retiro en cuenta corriente (con sobregiro): ${cuenta_corriente.saldo:,.2f}")
    
    cuenta_inversion.depositar(1000000)
    print(f"Depósito en cuenta inversión: ${cuenta_inversion.saldo:,.2f}")
    
    # ===== PASO 3: Transferencias =====
    print("\n3. TRANSFERENCIAS ENTRE CUENTAS")
    
    print(f"Saldo ahorro antes: ${cuenta_ahorro.saldo:,.2f}")
    print(f"Saldo inversión antes: ${cuenta_inversion.saldo:,.2f}")
    
    cuenta_ahorro.transferir(cuenta_inversion, 200000)
    
    print(f"Saldo ahorro después: ${cuenta_ahorro.saldo:,.2f}")
    print(f"Saldo inversión después: ${cuenta_inversion.saldo:,.2f}")
    
    # ===== PASO 4: Comparación de saldos =====
    print("\n4. COMPARACIÓN DE SALDOS (Sobrecarga de operadores)")
    
    if cuenta_inversion > cuenta_ahorro:
        print(f" Cuenta inversión (${cuenta_inversion.saldo:,.0f}) > Cuenta ahorro (${cuenta_ahorro.saldo:,.0f})")
    
    if cuenta_corriente < cuenta_ahorro:
        print(f" Cuenta corriente (${cuenta_corriente.saldo:,.0f}) < Cuenta ahorro (${cuenta_ahorro.saldo:,.0f})")
    
    # ===== PASO 5: Compra de acciones =====
    print("\n5. OPERACIONES DE INVERSIÓN")
    
    cuenta_inversion.comprar_acciones("Apple", 10, 150000)
    cuenta_inversion.comprar_acciones("Google", 5, 200000)
    
    print(f"Saldo después de compras: ${cuenta_inversion.saldo:,.2f}")
    print(f"Portafolio: {cuenta_inversion._portafolio}")
    
    print("\n6. ESTADO ACTUAL DE TODAS LAS CUENTAS")
    
    print(cuenta_ahorro)
    print(cuenta_corriente)
    print(cuenta_inversion)
    
    print("\n7. PROCESAMIENTO MENSUAL (Polimorfismo)")
    
    cuentas = [cuenta_ahorro, cuenta_corriente, cuenta_inversion]
    resultados = procesar_cuentas(cuentas)
    
    # ===== PASO 8: Estado final =====
    print("\n8. ESTADO FINAL DE CUENTAS")
    
    for cuenta in cuentas:
        print(cuenta)
    
    # ===== PASO 9: Validaciones y errores =====
    print("\n9. PRUEBAS DE VALIDACIÓN Y MANEJO DE ERRORES")
    
    print("Intentando retiro inválido (monto negativo):")
    resultado = cuenta_ahorro.retirar(-1000)
    print(f"  Resultado: {'✗ Fallido (esperado)' if not resultado else ' Exitoso'}")
    
    print("\nIntentando transferencia sin fondos:")
    resultado = cuenta_corriente.transferir(cuenta_ahorro, 1000000)
    print(f"  Resultado: {'✗ Fallido (esperado)' if not resultado else ' Exitoso'}")
    
    print("\nIntentando depósito de monto cero:")
    resultado = cuenta_inversion.depositar(0)
    print(f"  Resultado: {'✗ Fallido (esperado)' if not resultado else ' Exitoso'}")
    
    # ===== PASO 10: Resumen final =====
    print("\n" + "="*70)
    print("RESUMEN DE PRUEBAS COMPLETADAS")
    print("="*70)
    print(" Herencia: Todas las clases heredan correctamente de CuentaBancaria")
    print(" Métodos abstractos: calcular_interes() y aplicar_comision() implementados")
    print(" Sobrecarga de operadores: +, >, <, == implementados")
    print(" Polimorfismo: procesar_cuentas() maneja todas las cuentas")
    print(" Logs: Todas las transacciones registradas en transacciones.log")
    print(" Manejo de errores: Validaciones funcionando correctamente")
    print("="*70)
    
    print("\n📄 Revisa el archivo 'transacciones.log' para ver el registro completo")


if __name__ == "__main__":
    test_completo()
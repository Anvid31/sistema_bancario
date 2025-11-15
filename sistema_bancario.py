from abc import ABC, abstractmethod
from datetime import datetime
from typing import List
import logging

# Configuración del sistema de logs
logging.basicConfig(
    filename='transacciones.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

class CuentaBancaria(ABC):    
    def __init__(self, numero_cuenta: str, titular: str, saldo_inicial: float = 0):
        self._numero_cuenta = numero_cuenta
        self._titular = titular
        self._saldo = saldo_inicial
        self._transacciones = []
        logging.info(f"Cuenta creada: {numero_cuenta} - Titular: {titular} - Saldo inicial: ${saldo_inicial:,.2f}")
    
    @property
    def saldo(self) -> float:
        return self._saldo
    
    @property
    def numero_cuenta(self) -> str:
        return self._numero_cuenta
    
    def depositar(self, monto: float) -> bool:
        if monto <= 0:
            logging.warning(f"Intento de depósito inválido en {self._numero_cuenta}: ${monto}")
            return False
        
        self._saldo += monto
        self._transacciones.append(f"Depósito: +${monto:,.2f}")
        logging.info(f"Depósito en {self._numero_cuenta}: ${monto:,.2f} - Nuevo saldo: ${self._saldo:,.2f}")
        return True
    
    def retirar(self, monto: float) -> bool:
        if monto <= 0:
            logging.warning(f"Intento de retiro inválido en {self._numero_cuenta}: ${monto}")
            return False
        
        if self._saldo >= monto:
            self._saldo -= monto
            self._transacciones.append(f"Retiro: -${monto:,.2f}")
            logging.info(f"Retiro de {self._numero_cuenta}: ${monto:,.2f} - Nuevo saldo: ${self._saldo:,.2f}")
            return True
        
        logging.warning(f"Fondos insuficientes en {self._numero_cuenta} para retirar ${monto:,.2f}")
        return False
    
    @abstractmethod
    def calcular_interes(self) -> float:
        pass
    
    @abstractmethod
    def aplicar_comision(self) -> float:
        pass
    
    def __add__(self, otra_cuenta):
        if not isinstance(otra_cuenta, CuentaBancaria):
            raise TypeError("Solo se pueden sumar cuentas bancarias")
        
        # Retorna una tupla con ambas cuentas para permitir especificar el monto
        return (self, otra_cuenta)
    
    def transferir(self, destino: 'CuentaBancaria', monto: float) -> bool:
        if monto <= 0:
            logging.warning(f"Intento de transferencia inválida: ${monto}")
            return False
        
        if self.retirar(monto):
            if destino.depositar(monto):
                logging.info(f"Transferencia exitosa: {self._numero_cuenta} → {destino._numero_cuenta}: ${monto:,.2f}")
                return True
            else:
                # Revertir retiro si el depósito falla
                self.depositar(monto)
                logging.error(f"Error en transferencia: depósito fallido")
                return False
        
        return False
    
    def __gt__(self, otra_cuenta):
        if not isinstance(otra_cuenta, CuentaBancaria):
            raise TypeError("Solo se pueden comparar cuentas bancarias")
        return self._saldo > otra_cuenta._saldo
    
    def __lt__(self, otra_cuenta):
        if not isinstance(otra_cuenta, CuentaBancaria):
            raise TypeError("Solo se pueden comparar cuentas bancarias")
        return self._saldo < otra_cuenta._saldo
    
    def __eq__(self, otra_cuenta):
        if not isinstance(otra_cuenta, CuentaBancaria):
            raise TypeError("Solo se pueden comparar cuentas bancarias")
        return self._saldo == otra_cuenta._saldo
    
    @abstractmethod
    def __str__(self) -> str:
        pass


class CuentaAhorro(CuentaBancaria):
    
    TASA_INTERES_ANUAL = 0.02
    
    def __init__(self, numero_cuenta: str, titular: str, saldo_inicial: float = 0):
        super().__init__(numero_cuenta, titular, saldo_inicial)
        self._tipo = "CuentaAhorro"
    
    def calcular_interes(self) -> float:
        interes_mensual = self._saldo * (self.TASA_INTERES_ANUAL / 12)
        return interes_mensual
    
    def aplicar_comision(self) -> float:
        return 0.0
    
    def aplicar_interes(self) -> float:
        interes = self.calcular_interes()
        self._saldo += interes
        self._transacciones.append(f"Interés aplicado: +${interes:,.2f}")
        logging.info(f"Interés aplicado en {self._numero_cuenta}: ${interes:,.2f}")
        return interes
    
    def __str__(self) -> str:
        return f"{self._tipo}-{self._numero_cuenta}: Saldo: ${self._saldo:,.0f} (Interés: {self.TASA_INTERES_ANUAL*100}%)"


class CuentaCorriente(CuentaBancaria):
    
    COMISION_MANTENIMIENTO = 5000
    
    def __init__(self, numero_cuenta: str, titular: str, saldo_inicial: float = 0, 
                 limite_sobregiro: float = 100000):
        super().__init__(numero_cuenta, titular, saldo_inicial)
        self._tipo = "CuentaCorriente"
        self._limite_sobregiro = limite_sobregiro
    
    def retirar(self, monto: float) -> bool:
        if monto <= 0:
            logging.warning(f"Intento de retiro inválido en {self._numero_cuenta}: ${monto}")
            return False
        
        if self._saldo - monto >= -self._limite_sobregiro:
            self._saldo -= monto
            self._transacciones.append(f"Retiro: -${monto:,.2f}")
            if self._saldo < 0:
                logging.info(f"Retiro con sobregiro en {self._numero_cuenta}: ${monto:,.2f} - Saldo: ${self._saldo:,.2f}")
            else:
                logging.info(f"Retiro de {self._numero_cuenta}: ${monto:,.2f} - Nuevo saldo: ${self._saldo:,.2f}")
            return True
        
        logging.warning(f"Límite de sobregiro excedido en {self._numero_cuenta}")
        return False
    
    def calcular_interes(self) -> float:
        return 0.0
    
    def aplicar_comision(self) -> float:
        self._saldo -= self.COMISION_MANTENIMIENTO
        self._transacciones.append(f"Comisión mantenimiento: -${self.COMISION_MANTENIMIENTO:,.2f}")
        logging.info(f"Comisión aplicada en {self._numero_cuenta}: ${self.COMISION_MANTENIMIENTO:,.2f}")
        return self.COMISION_MANTENIMIENTO
    
    @property
    def sobregiro_usado(self) -> float:
        """Retorna el monto de sobregiro usado"""
        return abs(min(0, self._saldo))
    
    def __str__(self) -> str:
        if self._saldo < 0:
            return f"{self._tipo}-{self._numero_cuenta}: Saldo: ${self._saldo:,.0f} (Sobregiro usado: ${abs(self._saldo):,.0f})"
        return f"{self._tipo}-{self._numero_cuenta}: Saldo: ${self._saldo:,.0f} (Límite sobregiro: ${self._limite_sobregiro:,.0f})"


class CuentaInversion(CuentaBancaria):
    
    def __init__(self, numero_cuenta: str, titular: str, saldo_inicial: float = 0):
        super().__init__(numero_cuenta, titular, saldo_inicial)
        self._tipo = "CuentaInversion"
        self._portafolio = {}  
        self._rendimiento_mensual = 0.085 / 12  
    
    def comprar_acciones(self, empresa: str, cantidad: int, precio_unitario: float) -> bool:
        costo_total = cantidad * precio_unitario
        
        if self.retirar(costo_total):
            if empresa in self._portafolio:
                self._portafolio[empresa] += cantidad
            else:
                self._portafolio[empresa] = cantidad
            
            self._transacciones.append(f"Compra acciones {empresa}: {cantidad} x ${precio_unitario:,.2f}")
            logging.info(f"Compra de acciones en {self._numero_cuenta}: {empresa} - {cantidad} acciones")
            return True
        
        return False
    
    def calcular_interes(self) -> float:
        rendimiento = self._saldo * self._rendimiento_mensual
        return rendimiento
    
    def aplicar_comision(self) -> float:
        comision = self._saldo * 0.005
        self._saldo -= comision
        self._transacciones.append(f"Comisión administrativa: -${comision:,.2f}")
        logging.info(f"Comisión aplicada en {self._numero_cuenta}: ${comision:,.2f}")
        return comision
    
    def aplicar_rendimiento(self) -> float:
        rendimiento = self.calcular_interes()
        self._saldo += rendimiento
        self._transacciones.append(f"Rendimiento aplicado: +${rendimiento:,.2f}")
        logging.info(f"Rendimiento aplicado en {self._numero_cuenta}: ${rendimiento:,.2f}")
        return rendimiento
    
    def __str__(self) -> str:
        rendimiento_anual = self._rendimiento_mensual * 12 * 100
        acciones_info = f" - Acciones: {len(self._portafolio)} empresas" if self._portafolio else ""
        return f"{self._tipo}-{self._numero_cuenta}: Saldo: ${self._saldo:,.0f} (Rendimiento: {rendimiento_anual:.1f}%){acciones_info}"


def procesar_cuentas(cuentas: List[CuentaBancaria]) -> dict:
    resultados = {
        'intereses_generados': 0,
        'comisiones_aplicadas': 0,
        'cuentas_procesadas': 0
    }
    
    print("PROCESAMIENTO MENSUAL DE CUENTAS")

    
    for cuenta in cuentas:
        print(f"\nProcesando: {cuenta.numero_cuenta} ({cuenta.__class__.__name__})")
        
        # Calcular y aplicar interés (polimorfismo)
        interes = cuenta.calcular_interes()
        if interes > 0:
            if isinstance(cuenta, CuentaInversion):
                cuenta.aplicar_rendimiento()
            elif isinstance(cuenta, CuentaAhorro):
                cuenta.aplicar_interes()
            resultados['intereses_generados'] += interes
            print(f"Interés/Rendimiento: ${interes:,.2f}")
        
        comision = cuenta.aplicar_comision()
        if comision > 0:
            resultados['comisiones_aplicadas'] += comision
            print(f"Comisión aplicada: ${comision:,.2f}")
        
        print(f"Saldo final: ${cuenta.saldo:,.2f}")
        resultados['cuentas_procesadas'] += 1
    
    print("RESUMEN DEL PROCESAMIENTO")
    print(f"Cuentas procesadas: {resultados['cuentas_procesadas']}")
    print(f"Total intereses/rendimientos: ${resultados['intereses_generados']:,.2f}")
    print(f"Total comisiones: ${resultados['comisiones_aplicadas']:,.2f}")
    
    logging.info(f"Procesamiento mensual completado: {resultados['cuentas_procesadas']} cuentas")
    
    return resultados


def mostrar_menu():
    print("SISTEMA BANCARIO - MENÚ PRINCIPAL - Juan David Mendoza")
    print("1. Crear cuenta de ahorro")
    print("2. Crear cuenta corriente")
    print("3. Crear cuenta de inversión")
    print("4. Depositar dinero")
    print("5. Retirar dinero")
    print("6. Transferir entre cuentas")
    print("7. Comprar acciones (solo inversión)")
    print("8. Ver estado de cuentas")
    print("9. Comparar saldos de cuentas")
    print("10. Procesar operaciones mensuales")
    print("11. Ver historial de transacciones")
    print("0. Salir")


def main():
    cuentas = {}
    
    print("BIENVENIDO AL SISTEMA BANCARIO HECHO POR JUAN DAVID MENDOZA")
    
    while True:
        mostrar_menu()
        
        try:
            opcion = input("\nSeleccione una opción: ").strip()
            
            if opcion == "0":
                print("\n¡Gracias por usar el Sistema Bancario!")
                logging.info("Sistema finalizado")
                break
            
            elif opcion == "1":
                numero = input("Número de cuenta: ").strip()
                titular = input("Nombre del titular: ").strip()
                saldo = float(input("Saldo inicial: "))
                cuentas[numero] = CuentaAhorro(numero, titular, saldo)
                print(f"\n Cuenta de ahorro creada exitosamente")
            
            elif opcion == "2":
                numero = input("Número de cuenta: ").strip()
                titular = input("Nombre del titular: ").strip()
                saldo = float(input("Saldo inicial: "))
                limite = float(input("Límite de sobregiro: "))
                cuentas[numero] = CuentaCorriente(numero, titular, saldo, limite)
                print(f"\n Cuenta corriente creada exitosamente")
            
            elif opcion == "3":
                numero = input("Número de cuenta: ").strip()
                titular = input("Nombre del titular: ").strip()
                saldo = float(input("Saldo inicial: "))
                cuentas[numero] = CuentaInversion(numero, titular, saldo)
                print(f"\n Cuenta de inversión creada exitosamente")
            
            elif opcion == "4":
                numero = input("Número de cuenta: ").strip()
                if numero in cuentas:
                    monto = float(input("Monto a depositar: "))
                    if cuentas[numero].depositar(monto):
                        print(f"\n Depósito exitoso. Nuevo saldo: ${cuentas[numero].saldo:,.2f}")
                else:
                    print("\n Cuenta no encontrada")
            
            elif opcion == "5":
                numero = input("Número de cuenta: ").strip()
                if numero in cuentas:
                    monto = float(input("Monto a retirar: "))
                    if cuentas[numero].retirar(monto):
                        print(f"\n Retiro exitoso. Nuevo saldo: ${cuentas[numero].saldo:,.2f}")
                    else:
                        print("\n Retiro fallido (fondos insuficientes o límite excedido)")
                else:
                    print("\n Cuenta no encontrada")
            
            elif opcion == "6":
                origen = input("Cuenta origen: ").strip()
                destino = input("Cuenta destino: ").strip()
                if origen in cuentas and destino in cuentas:
                    monto = float(input("Monto a transferir: "))
                    if cuentas[origen].transferir(cuentas[destino], monto):
                        print(f"\n Transferencia exitosa")
                    else:
                        print("\n Transferencia fallida")
                else:
                    print("\n Una o ambas cuentas no encontradas")
            
            elif opcion == "7":
                numero = input("Número de cuenta: ").strip()
                if numero in cuentas and isinstance(cuentas[numero], CuentaInversion):
                    empresa = input("Nombre de la empresa: ").strip()
                    cantidad = int(input("Cantidad de acciones: "))
                    precio = float(input("Precio por acción: "))
                    if cuentas[numero].comprar_acciones(empresa, cantidad, precio):
                        print(f"\n Compra de acciones exitosa")
                    else:
                        print("\n Compra fallida (fondos insuficientes)")
                else:
                    print("\n Cuenta no encontrada o no es cuenta de inversión")
            
            elif opcion == "8":
                print("ESTADO DE CUENTAS")
                if cuentas:
                    for cuenta in cuentas.values():
                        print(cuenta)
                else:
                    print("No hay cuentas registradas")
            
            elif opcion == "9":
                if len(cuentas) >= 2:
                    cuenta1 = input("Primera cuenta: ").strip()
                    cuenta2 = input("Segunda cuenta: ").strip()
                    if cuenta1 in cuentas and cuenta2 in cuentas:
                        if cuentas[cuenta1] > cuentas[cuenta2]:
                            print(f"\n{cuenta1} tiene mayor saldo que {cuenta2}")
                        elif cuentas[cuenta1] < cuentas[cuenta2]:
                            print(f"\n{cuenta2} tiene mayor saldo que {cuenta1}")
                        else:
                            print(f"\nAmbas cuentas tienen el mismo saldo")
                    else:
                        print("\n Una o ambas cuentas no encontradas")
                else:
                    print("\n Se necesitan al menos 2 cuentas para comparar")
            
            elif opcion == "10":
                if cuentas:
                    procesar_cuentas(list(cuentas.values()))
                else:
                    print("\n No hay cuentas para procesar")
            
            elif opcion == "11":
                numero = input("Número de cuenta: ").strip()
                if numero in cuentas:
                    print(f"\nHistorial de {numero}:")
                    for trans in cuentas[numero]._transacciones:
                        print(f"  - {trans}")
                else:
                    print("\n Cuenta no encontrada")
            
            else:
                print("\n Opción inválida")
        
        except ValueError:
            print("\n Error: Ingrese un valor numérico válido")
        except Exception as e:
            print(f"\n Error: {str(e)}")
            logging.error(f"Error en el sistema: {str(e)}")


if __name__ == "__main__":
    main()
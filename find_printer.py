#!/usr/bin/env python3
"""
Script para encontrar los IDs USB de tu impresora JALTECH.
Ejecuta esto en la Raspberry Pi con la impresora conectada.

Uso: python find_printer.py
"""
import usb.core
import usb.util


def main():
    print("Buscando dispositivos USB conectados...\n")

    devices = usb.core.find(find_all=True)
    found = False

    for device in devices:
        try:
            manufacturer = "Unknown"
            product = "Unknown"

            try:
                if device.iManufacturer:
                    manufacturer = usb.util.get_string(device, device.iManufacturer)
                if device.iProduct:
                    product = usb.util.get_string(device, device.iProduct)
            except Exception:
                pass

            print(f"Dispositivo encontrado:")
            print(f"  Vendor ID:  {hex(device.idVendor)}")
            print(f"  Product ID: {hex(device.idProduct)}")
            print(f"  Fabricante: {manufacturer}")
            print(f"  Producto:   {product}")
            print("-" * 40)
            found = True

        except Exception as e:
            print(f"Error leyendo dispositivo: {e}")

    if not found:
        print("No se encontraron dispositivos USB.")
        print("\nSi la impresora está conectada, verifica:")
        print("1. Que el cable USB esté bien conectado")
        print("2. Que tengas permisos (ejecuta con sudo)")
        print("3. Que el driver no esté bloqueando el acceso")

    print("\n" + "=" * 40)
    print("INSTRUCCIONES:")
    print("=" * 40)
    print("1. Busca tu impresora JALTECH en la lista de arriba")
    print("2. Anota el Vendor ID y Product ID")
    print("3. Configura las variables de entorno en start.sh:")
    print('   export PRINTER_VENDOR_ID="0xXXXX"')
    print('   export PRINTER_PRODUCT_ID="0xXXXX"')
    print("\nO usa el endpoint POST /printer/config para configurarlos")


if __name__ == "__main__":
    main()

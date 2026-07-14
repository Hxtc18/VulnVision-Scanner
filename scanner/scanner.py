import nmap
import json
import sys
import os

# Agregamos la ruta principal para poder importar la base de datos
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from database.database import guardar_escaneo, guardar_servicios

def escanear_objetivo(ip_target):
    print(f"[*] Iniciando reconocimiento en: {ip_target}...")
    nm = nmap.PortScanner()
    nm.scan(hosts=ip_target, arguments='-p 22,80,443,3306 -sV')
    
    resultados_host = []
    
    for host in nm.all_hosts():
        datos_host = {
            'ip': host,
            'estado': nm[host].state(),
            'servicios': []
        }
        
        for proto in nm[host].all_protocols():
            puertos = nm[host][proto].keys()
            for puerto in puertos:
                info = nm[host][proto][puerto]
                datos_host['servicios'].append({
                    'puerto': puerto,
                    'protocolo': proto,
                    'estado': info['state'],
                    'servicio': info['name'],
                    'version': info['version']
                })
                
        resultados_host.append(datos_host)
        
    return resultados_host

if __name__ == "__main__":
    # Cambiamos localhost por la puerta de enlace real
    objetivo = '192.168.1.1' 
    
    hallazgos = escanear_objetivo(objetivo)
    
    print("\n[+] Resultados del Escaneo:")
    print(json.dumps(hallazgos, indent=4))
    
    # --- CONEXIÓN CON LA BASE DE DATOS ---
    # 1. Creamos el registro del escaneo general
    escaneo_id = guardar_escaneo(objetivo)
    
    # 2. Guardamos todos los puertos encontrados
    for host in hallazgos:
        guardar_servicios(escaneo_id, host)
        
    print(f"\n[+] ¡Éxito! Resultados guardados en SQLite con el ID de escaneo: {escaneo_id}")
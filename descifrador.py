import subprocess
import re
import sys

def ejecutar_git(comando):
    """Ejecuta un comando de git y devuelve la salida limpia."""
    resultado = subprocess.run(comando, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
    return resultado.stdout.strip()

def calcular_llave():
    llave = ""
    
    # 1. Extracción del historial
    # %H saca el hash completo. %P saca los hashes de los padres del commit.
    try:
        lineas_commits = ejecutar_git(["git", "log", "--format=%H %P"]).split("\n")
    except subprocess.CalledProcessError:
        return "Error: No se pudo leer el historial de Git."
    
    # REGLA CRUCIAL: El enunciado pide procesar desde el más antiguo al más reciente.
    # Como 'git log' entrega de más reciente a más antiguo, invertimos la lista.
    lineas_commits.reverse()
    
    
    
    for linea in lineas_commits:
        if not linea.strip():
            continue
            
        partes = linea.split()
        hash_completo = partes[0]
        # Si un commit tiene más de un padre (más de un elemento después del hash), es un Merge.
        es_merge = len(partes) > 2
        
        
        # Extraer el contenido de nucleo.txt en este commit exacto
        try:
            contenido_nucleo = ejecutar_git(["git", "show", f"{hash_completo}:nucleo.txt"])
        except subprocess.CalledProcessError:
            # Si en algún commit inicial no existía el archivo, saltamos al siguiente
            continue

        if not contenido_nucleo:
            continue

        # 2. Evaluación de Estado
        primeros_6 = hash_completo[:6]
        valor_decimal = int(primeros_6, 16) # Convierte hexadecimal a entero decimal
        
        # Contar cuántos números y letras (a-f) tiene el hash completo usando expresiones regulares
        cant_numeros = len(re.findall(r'\d', hash_completo))
        cant_letras = len(re.findall(r'[a-fA-F]', hash_completo))
        # 3. Máquina de Estados (El Cifrado)
        caracter_cifrado = ""
        
        if valor_decimal % 2 == 0:
            # Caso PAR: Primer carácter de nucleo.txt + Cifrado César (shift = cant_numeros)
            primer_char = contenido_nucleo[0]
            caracter_cifrado = chr(ord(primer_char) + cant_numeros)
            
        else:
            # Caso IMPAR: Último carácter de nucleo.txt + cant_letras
            ultimo_char = contenido_nucleo[-1]
            caracter_cifrado = chr(ord(ultimo_char) + cant_letras)
            

        # Concatenamos el resultado al estado de la Llave actual
        llave += caracter_cifrado
        
        # 4. Mutación Final (Si es commit de Merge, se invierte la llave acumulada)
        if es_merge:
            llave = llave[::-1]

    return llave

if __name__ == "__main__":
    # Imprime ÚNICAMENTE la cadena final por consola (Requisito estricto de entrega)
    print(calcular_llave())
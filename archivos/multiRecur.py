
def rec_int_mult(x, y):
    """
    Multiplicacion recursiva de enteros usando divide y venceras.
    
    Args:
        x, y: enteros positivos a multiplicar
    
    Returns:
        Producto de x * y
    """
    # Caso base: numeros pequenios
    if x < 10 or y < 10:
        return x * y
    
    # Calcular el tamanio de los numeros
    n = max(len(str(x)), len(str(y)))
    m = n // 2  # Dividir a la mitad
    
    # Dividir los números en mitades
    high_x = x // (10 ** m)
    low_x = x % (10 ** m)
    high_y = y // (10 ** m)
    low_y = y % (10 ** m)
    
    # Llamadas recursivas
    z0 = rec_int_mult(low_x, low_y)
    z1 = rec_int_mult((low_x + high_x), (low_y + high_y))
    z2 = rec_int_mult(high_x, high_y)
    
    # Combinar resultados
    # z2 * 10^(2*m) + (z1 - z2 - z0) * 10^m + z0
    return (z2 * (10 ** (2 * m))) + ((z1 - z2 - z0) * (10 ** m)) + z0

# Ejemplo de uso
if __name__ == "__main__":
    # Prueba con números grandes
    a = 123456789
    b = 987654321
    
    resultado = rec_int_mult(a, b)
    print(f"{a} × {b} = {resultado}")
    print(f"Verificación: {a * b == resultado}")
    
    # Más ejemplos
    print(f"\n12 × 34 = {rec_int_mult(12, 34)}")
    print(f"567 × 891 = {rec_int_mult(567, 891)}")
    print(f"1234 × 5678 = {rec_int_mult(1234, 5678)}")
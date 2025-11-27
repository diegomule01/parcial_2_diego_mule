# Función de Detección de Colisión 
def verificar_colision(pelota, pala):
    # Condición para la colisión
    if (pelota.x + pelota.radio > pala.x and
        pelota.x - pelota.radio < pala.x + pala.ancho and
        pelota.y + pelota.radio > pala.y and
        pelota.y - pelota.radio < pala.y + pala.alto):
        return True
    return False


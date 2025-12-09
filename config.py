import os

# Clave secreta para las sesiones de Flask. 
# Se recomienda obtenerla de una variable de entorno en producción.
SECRET_KEY = os.environ.get('SECRET_KEY', 'default_clave_desarrollo_insegura_cambiar_urgentemente') 
# Si la variable de entorno SECRET_KEY no está definida, usa un valor por defecto.
# IMPORTANTE: Cambia 'default_clave_desarrollo_insegura_cambiar_urgentemente' por una cadena larga y aleatoria.
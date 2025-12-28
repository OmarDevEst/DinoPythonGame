import speech_recognition as sr
import Levenshtein as lev # Importa la librería para calcular la distancia

# --- CONFIGURACIÓN DE LA COMPARACIÓN ---
ORACION_PREDETERMINADA = "El bombero apaga el fuego"

# 1. Crear un objeto Recognizer
r = sr.Recognizer()

# Función para normalizar la similitud a una puntuación de 1 a 10
def calcular_puntuacion(texto_reconocido, texto_predeterminado):
    """
    Calcula la distancia de Levenshtein, la normaliza y la escala a una puntuación de 1 a 10.
    """
    # 1. Limpieza de texto (opcional, pero ayuda)
    t1 = texto_reconocido.lower().strip()
    t2 = texto_predeterminado.lower().strip()
    
    # 2. Calcular la distancia de Levenshtein (número de cambios necesarios)
    distancia = lev.distance(t1, t2)
    
    # 3. Calcular la longitud máxima de la cadena
    longitud_maxima = max(len(t1), len(t2))
    
    # 4. Calcular la similitud (1.0 = igual, 0.0 = totalmente diferente)
    # Se asegura de que no dividimos por cero
    if longitud_maxima == 0:
        similitud = 1.0 
    else:
        similitud = 1.0 - (distancia / longitud_maxima)
        
    # 5. Escalar a una puntuación de 1 a 10
    # La puntuación más baja posible es 1
    puntuacion_10 = max(1, round(similitud * 10))
    
    return puntuacion_10, similitud, distancia

# 2. Usar el micrófono como fuente de audio
with sr.Microphone() as source:
    print("-" * 50)
    print(f"La frase que debes intentar decir es: **{ORACION_PREDETERMINADA}**")
    print("-" * 50)
    print("Ajustando el ruido ambiental, por favor espere...")
    
    r.adjust_for_ambient_noise(source, duration=1) 
    
    print("¡Diga algo!")
    
    try:
        # 3. Escuchar el audio del micrófono
        audio = r.listen(source, timeout=5, phrase_time_limit=10)
        print("Grabación finalizada, reconociendo...")

        # 4. Convertir la voz a texto
        text = r.recognize_google(audio, language='es-ES') 
        
        print(f"\n✅ Texto reconocido: **{text}**")
        
        # 5. COMPARAR y CALIFICAR
        puntuacion, similitud, distancia_lev = calcular_puntuacion(text, ORACION_PREDETERMINADA)
        
        print("\n--- Resultado de la Calificación ---")
        print(f"Frase Original: {ORACION_PREDETERMINADA}")
        print(f"Frase Reconocida: {text}")
        print(f"Similitud (0.0 a 1.0): **{similitud:.2f}**")
        print(f"Puntuación (1 a 10): **{puntuacion}/10**")
        print(f"(Distancia Levenshtein: {distancia_lev})")
        
        
    except sr.WaitTimeoutError:
        print("❌ No se detectó ninguna frase dentro del tiempo límite.")
    except sr.UnknownValueError:
        print("❌ No se pudo entender el audio.")
    except sr.RequestError as e:
        print(f"❌ Error al solicitar resultados a la API de Google Speech Recognition: {e}")
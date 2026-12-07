from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import time
import json

# Lista de las aplicaciones del portfolio
URLS = [
    "https://jml-ventas-ai.streamlit.app/", # Chatbot de ventas híbrido
    "https://jml-dashboard-adr.streamlit.app/", # URL del dashboard de ADRs argentinos
    "https://jml-smartcredit-ml.streamlit.app/"  # URL de la app SmartCredit-ML
]

def ping_streamlit_apps():
    options = Options()
    options.add_argument("--headless") 
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    # 1 VITAL INICIALIZA LA VARIABLE
    todas_las_apps_ok = True 

    try:
        driver = webdriver.Chrome(options=options)
        
        for url in URLS:
            print(f"Iniciando visita a: {url}")
            try:
                driver.get(url)

                print("Buscando el botón para despertar la app...")
                boton_despertar = WebDriverWait(driver, 25).until(
                    EC.element_to_be_clickable((
                        By.XPATH,
                        "//button[.//*[contains(translate(normalize-space(.), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'get this app back up')] or contains(translate(normalize-space(.), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'get this app back up')]"
                    ))
                )
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", boton_despertar)
                driver.execute_script("arguments[0].click();", boton_despertar)
                print("¡Botón presionado! Esperando 45 segundos para que la app arranque...")
                time.sleep(45)

            except TimeoutException:
                texto_body = driver.find_element(By.TAG_NAME, "body").text.lower()
                if "gone to sleep" in texto_body or "zzzz" in texto_body:
                    print(f"La app {url} está dormida pero no se pudo hacer clic en el botón.")
                    todas_las_apps_ok = False
                else:
                    print("El botón no apareció. La app ya estaba activa.")
                time.sleep(5)
            except Exception as e_inner:
                print(f"Ocurrió un error real cargando {url}: {e_inner}")
                todas_las_apps_ok = False
        
    except Exception as e:
        print(f"Ocurrió un error crítico con el navegador: {e}")
        todas_las_apps_ok = False 

    # Armamos y guardamos el JSON
    badge_data = {
        "schemaVersion": 1,
        "label": "STREAMLIT APPS",
        "message": "ONLINE" if todas_las_apps_ok else "OFFLINE",
        "color": "success" if todas_las_apps_ok else "critical",
        "style": "for-the-badge"
    }

    try:
        with open("uptime.json", "w") as f:
            json.dump(badge_data, f)
        print("Archivo uptime.json generado correctamente.")
        
    except Exception as e:
        print(f"Error al guardar el archivo JSON: {e}")

if __name__ == "__main__":
    ping_streamlit_apps()

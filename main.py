import network
import socket
import json
import time
from machine import Pin, PWM, I2C
from ssd1306 import SSD1306_I2C

# ==========================
# CONFIGURAÇÃO DO WI-FI
# ==========================

SSID = "NOME_DO_SEU_WIFI"
PASSWORD = "SENHA_DO_SEU_WIFI"

# ==========================
# PINOS DA BITDOGLAB
# ==========================

LED_R = Pin(13, Pin.OUT)
LED_G = Pin(11, Pin.OUT)
LED_B = Pin(12, Pin.OUT)

BUZZER = PWM(Pin(21))
BUZZER.duty_u16(0)

# Botão A da BitDogLab
BOTAO_CONFIRMACAO = Pin(5, Pin.IN, Pin.PULL_UP)

# Display OLED I2C
i2c = I2C(
    1,
    scl=Pin(15),
    sda=Pin(14),
    freq=400000
)

oled = SSD1306_I2C(128, 64, i2c)

# ==========================
# VARIÁVEIS GLOBAIS
# ==========================

ultimo_alerta = "Nenhum"
confirmado = False

cores = {
    "vermelho": (1, 0, 0),
    "verde": (0, 1, 0),
    "azul": (0, 0, 1),
    "amarelo": (1, 1, 0),
    "roxo": (1, 0, 1),
    "apagado": (0, 0, 0)
}

# ==========================
# DISPLAY OLED
# ==========================

def limpar_oled():
    oled.fill(0)
    oled.show()

def tela_inicial():
    oled.fill(0)
    oled.text("BEETHOVEN", 25, 10)
    oled.text("ASSIST", 40, 25)
    oled.text("Aguardando...", 15, 45)
    oled.show()

def mostrar_confirmacao():
    oled.fill(0)
    oled.text("CONFIRMADO", 22, 10)
    oled.text("Aluno recebeu", 12, 30)
    oled.text("o alerta", 32, 45)
    oled.show()

def icone_pergunta():
    oled.fill(0)
    oled.text("PERGUNTA", 28, 0)

    oled.rect(50, 18, 28, 28, 1)
    oled.text("?", 60, 28)

    oled.text("Professor", 28, 52)
    oled.show()

def icone_mudanca():
    oled.fill(0)
    oled.text("MUDANCA", 30, 0)

    oled.text("<----", 22, 25)
    oled.text("---->", 66, 25)

    oled.text("Assunto", 32, 52)
    oled.show()

def icone_aviso():
    oled.fill(0)
    oled.text("AVISO", 42, 0)

    oled.rect(50, 16, 28, 34, 1)
    oled.text("!", 61, 28)

    oled.text("Importante", 22, 52)
    oled.show()

def icone_atividade():
    oled.fill(0)
    oled.text("ATIVIDADE", 25, 0)

    oled.fill_rect(42, 18, 10, 30, 1)
    oled.line(52, 18, 82, 33, 1)
    oled.line(82, 33, 52, 48, 1)
    oled.line(52, 48, 52, 18, 1)

    oled.text("Iniciar", 34, 52)
    oled.show()

def icone_emergencia():
    oled.fill(0)
    oled.text("EMERGENCIA", 18, 0)

    oled.line(64, 14, 35, 54, 1)
    oled.line(64, 14, 93, 54, 1)
    oled.line(35, 54, 93, 54, 1)

    oled.text("!", 61, 34)

    oled.show()

def icone_banho():
    oled.fill(0)
    oled.text("BANHO", 42, 0)

    oled.line(35, 18, 90, 18, 1)
    oled.line(40, 18, 40, 28, 1)
    oled.line(85, 18, 85, 28, 1)

    oled.text("| | |", 45, 32)
    oled.text("| | |", 45, 42)

    oled.text("Hora banho", 22, 54)
    oled.show()

def mostrar_icone(rotina):
    rotina_lower = rotina.lower()

    if "pergunta" in rotina_lower:
        icone_pergunta()

    elif "mudanca" in rotina_lower or "mudança" in rotina_lower or "assunto" in rotina_lower:
        icone_mudanca()

    elif "aviso" in rotina_lower or "importante" in rotina_lower:
        icone_aviso()

    elif "atividade" in rotina_lower or "inicio" in rotina_lower or "início" in rotina_lower:
        icone_atividade()

    elif "emergencia" in rotina_lower or "emergência" in rotina_lower:
        icone_emergencia()

    elif "banho" in rotina_lower:
        icone_banho()

    else:
        oled.fill(0)
        oled.text("ALERTA", 38, 15)
        oled.text(rotina[:15], 5, 35)
        oled.show()

# ==========================
# WI-FI
# ==========================

def conectar_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(SSID, PASSWORD)

    oled.fill(0)
    oled.text("Conectando", 20, 20)
    oled.text("ao Wi-Fi...", 20, 35)
    oled.show()

    print("Conectando ao Wi-Fi...")

    while not wlan.isconnected():
        time.sleep(1)
        print(".")

    ip = wlan.ifconfig()[0]

    print("Conectado ao Wi-Fi!")
    print("IP da BitDogLab:", ip)

    oled.fill(0)
    oled.text("Wi-Fi OK", 35, 10)
    oled.text("IP:", 5, 30)
    oled.text(ip, 5, 45)
    oled.show()

    time.sleep(3)

    return ip

# ==========================
# LED E BUZZER
# ==========================

def set_led(cor):
    r, g, b = cores.get(cor, (0, 0, 0))

    LED_R.value(r)
    LED_G.value(g)
    LED_B.value(b)

def buzzer_beep(duracao):
    BUZZER.freq(1000)
    BUZZER.duty_u16(2500)
    time.sleep(duracao)
    BUZZER.duty_u16(0)
    time.sleep(0.2)

def tocar_padrao(toque):
    if toque == "curto":
        buzzer_beep(0.15)

    elif toque == "medio":
        buzzer_beep(0.25)
        buzzer_beep(0.25)

    elif toque == "longo":
        buzzer_beep(0.8)
        buzzer_beep(0.8)

    else:
        buzzer_beep(0.15)

# ==========================
# ALERTAS
# ==========================

def executar_alerta(dados):
    global ultimo_alerta, confirmado

    cor = dados.get("cor", "verde")
    toque = dados.get("toque", "curto")
    rotina = dados.get("rotina", "Sem nome")
    aluno = dados.get("aluno", "Aluno")

    ultimo_alerta = rotina
    confirmado = False

    print("Alerta recebido")
    print("Aluno:", aluno)
    print("Rotina:", rotina)
    print("Cor:", cor)
    print("Toque:", toque)

    mostrar_icone(rotina)

    for _ in range(3):
        set_led(cor)
        tocar_padrao(toque)
        time.sleep(0.2)
        set_led("apagado")
        time.sleep(0.2)

    set_led("apagado")

def verificar_botao():
    global confirmado

    if BOTAO_CONFIRMACAO.value() == 0:
        confirmado = True

        print("Aluno confirmou o alerta:", ultimo_alerta)

        mostrar_confirmacao()

        set_led("verde")
        buzzer_beep(0.1)
        time.sleep(0.2)
        set_led("apagado")

        time.sleep(0.6)

# ==========================
# SERVIDOR HTTP
# ==========================

def criar_resposta(status="200 OK", body='{"status":"ok"}'):
    resposta = "HTTP/1.1 " + status + "\r\n"
    resposta += "Access-Control-Allow-Origin: *\r\n"
    resposta += "Access-Control-Allow-Methods: GET, POST, OPTIONS\r\n"
    resposta += "Access-Control-Allow-Headers: Content-Type\r\n"
    resposta += "Content-Type: application/json\r\n"
    resposta += "Connection: close\r\n\r\n"
    resposta += body
    return resposta

def iniciar_servidor():
    global ultimo_alerta, confirmado
    
    addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]

    servidor = socket.socket()
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind(addr)
    servidor.listen(1)
    servidor.settimeout(0.2)

    print("Servidor iniciado na porta 80")
    print("Aguardando alertas...")

    tela_inicial()

    while True:
        verificar_botao()

        try:
            conn, addr = servidor.accept()
            request = conn.recv(4096).decode()

            if "OPTIONS" in request:
                resposta = criar_resposta()

            elif "POST /alerta" in request:
                partes = request.split("\r\n\r\n")

                if len(partes) > 1:
                    body = partes[1]
                    dados = json.loads(body)

                    executar_alerta(dados)

                    resposta = criar_resposta(
                        "200 OK",
                        '{"status":"alerta executado"}'
                    )
                else:
                    resposta = criar_resposta(
                        "400 Bad Request",
                        '{"erro":"corpo vazio"}'
                    )

            elif "GET /confirmacao" in request:
                body = json.dumps({
                    "confirmado": confirmado,
                    "rotina": ultimo_alerta
                })

                resposta = criar_resposta("200 OK", body)

            elif "DELETE /alerta" in request or "POST /reset" in request:
                ultimo_alerta = "Nenhum"
                confirmado = False
                
                tela_inicial()
                set_led("apagado")

                resposta = criar_resposta(
                    "200 OK",
                    '{"status":"alerta resetado"}'
                )

            else:
                resposta = criar_resposta(
                    "404 Not Found",
                    '{"erro":"rota nao encontrada"}'
                )

            conn.send(resposta)
            conn.close()

        except OSError:
            pass

        except Exception as erro:
            print("Erro:", erro)

# ==========================
# INÍCIO
# ==========================

ip = conectar_wifi()
iniciar_servidor()

# No Thonny, além do main.py, sua placa precisa ter o arquivo:

# ssd1306.py

# Se der erro:

# ImportError: no module named 'ssd1306'

# é porque a biblioteca do OLED ainda não está salva na placa. Depois eu te mando o ssd1306.py completo também.
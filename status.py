import json, os, socket, struct, time, urllib.request

MAGIC = bytes.fromhex("00ffff00fefefefefdfdfdfd12345678")


def online():
    addr = (os.environ["SERVER_IP"].strip(), int(os.environ["SERVER_PORT"].strip()))
    ping = b"\x01" + struct.pack(">Q", int(time.time())) + MAGIC + struct.pack(">Q", 2)
    for _ in range(3):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.settimeout(5)
                s.sendto(ping, addr)
                data = s.recv(2048)
            campos = data[35:].decode("utf-8", "ignore").split(";")
            print("Resposta:", campos)
            texto = " ".join(campos[1:4]).lower()
            # O Aternos responde mesmo desligado, com um aviso no nome
            if any(p in texto for p in ("offline", "starting", "preparing")):
                return False
            return campos[5] != "0"
        except (OSError, IndexError) as erro:
            print("Sem resposta:", erro)
    return False


def avisar(texto):
    req = urllib.request.Request(
        os.environ["WEBHOOK_URL"].strip(),
        data=json.dumps({"content": texto}).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "status-mine"},
    )
    urllib.request.urlopen(req, timeout=15)


try:
    antes = open("estado.txt").read().strip()
except FileNotFoundError:
    antes = ""

agora = "on" if online() else "off"
print("Antes:", antes, "Agora:", agora)

if agora != antes:
    avisar("🟢 **Server ON!** Bora jogar ⛏️" if agora == "on" else "🔴 **Server OFF**")
    with open("estado.txt", "w") as f:
        f.write(agora)

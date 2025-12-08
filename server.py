import socket
import struct
import time
import os
import threading

HOST = "0.0.0.0"
PORT = 50007
AUDIO_FILE = "musica.wav"

# parâmetros do áudio (tem que bater com o cliente)
RATE = 44100
CHANNELS = 2
SAMPLE_WIDTH = 2   # 16 bits = 2 bytes por amostra

BYTES_PER_SECOND = RATE * CHANNELS * SAMPLE_WIDTH
CHUNK_SIZE = 8192
CHUNK_DURATION = CHUNK_SIZE / BYTES_PER_SECOND


def send_chunks(udp_socket: socket.socket, addr):
    try:
        # Só pra mostrar o tamanho do arquivo e quanto de áudio tem
        file_size = os.path.getsize(AUDIO_FILE)
        print(f"[{addr}] Arquivo: {file_size} bytes "
              f"(~{file_size / BYTES_PER_SECOND:.2f} s de áudio)")

        with open(AUDIO_FILE, "rb") as f:
            total_sent = 0
            chunk_index = 0

            while True:
                chunk = f.read(CHUNK_SIZE)

                # Quando acaba a música
                if not chunk:
                    udp_socket.sendto(struct.pack(">I", 0), addr)
                    print(f"[{addr}] Envio finalizado (block_size = 0).")
                    break

                # O pacote é tamanho + dados
                packet = struct.pack(">I", len(chunk)) + chunk
                udp_socket.sendto(packet, addr)

                total_sent += len(chunk)
                chunk_index += 1

                # Só um log pra acompanhar envio
                if chunk_index % 50 == 0:
                    print(f"[{addr}] Enviados {total_sent} bytes "
                          f"(~{total_sent / BYTES_PER_SECOND:.2f} s)")

                # Mantém o ritmo do áudio
                time.sleep(CHUNK_DURATION)

        print(f"[{addr}] Total enviado: {total_sent} bytes "
              f"(~{total_sent / BYTES_PER_SECOND:.2f} s de áudio)")

    except Exception as e:
        print(f"[{addr}] Erro no envio: {e}")


udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
udp.bind((HOST, PORT))

print(f"Servidor UDP rodando em {HOST}:{PORT}")

# Lista de clientes que já fizeram contato
clientes_conectados = set()

while True:
    # Espera qualquer mensagem de um cliente
    msg, address = udp.recvfrom(2048)

    # Se for um cliente novo, cria uma thread pra ele
    if address not in clientes_conectados:
        print(f"Cliente novo conectado: {address}")
        clientes_conectados.add(address)

        t = threading.Thread(
            target=send_chunks,
            args=(udp, address),
            daemon=True
        )
        t.start()

    else:
        # Só ignoramos novas mensagens, já estamos enviando pra ele
        print(f"{address} já estava conectado. Ignorando novo pedido.")

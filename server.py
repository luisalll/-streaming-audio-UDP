import socket
import struct
import time
import os

HOST = "0.0.0.0"
PORT = 50007
AUDIO_FILE = "musica.wav"

# Parâmetros para áudio e cálculo de taxas
RATE = 44100         # Amoatras de áudio por segundo (Hz)
CHANNELS = 2
SAMPLE_WIDTH = 2     # bytes por amostra (16 bits -> 2 bytes)

BYTES_PER_SECOND = RATE * CHANNELS * SAMPLE_WIDTH  # 44100 * 2 * 2 = 176400
CHUNK_SIZE = 8192

# Aproximadamente quantos segundos de áudio cada chunk representa
CHUNK_DURATION = CHUNK_SIZE / BYTES_PER_SECOND  # ~0.046s

#Função para separar e enviar os chunks de audio
def send_chunks(udp, addr):
    try:
        #Tamanho do arquivo em bytes
        file_size = os.path.getsize(AUDIO_FILE)
        print(f"Tamanho do arquivo: {file_size} bytes "
              f"(~{file_size / BYTES_PER_SECOND:.2f} s de áudio)")

        #Lendo o arquivo e separando os chunks
        with open(AUDIO_FILE, "rb") as audio:
            total_sent = 0
            chunk_index = 0

            while True:
                chunk = audio.read(CHUNK_SIZE)

                if not chunk:
                    # Para quando o arquivo de áudio acabar
                    udp.sendto(struct.pack(">I", 0), addr)
                    print("Fim do arquivo enviado.")
                    break

                #Pacote enviado (chunk)
                packet = struct.pack(">I", len(chunk)) + chunk
                udp.sendto(packet, addr)

                total_sent += len(chunk)
                chunk_index += 1

                #Acompanhar quantos bytes já foram enviados
                if chunk_index % 50 == 0:
                    print(f"Enviados {total_sent} bytes "
                          f"(~{total_sent / BYTES_PER_SECOND:.2f} s)")

                #"Dorme" (não envia chunk) enquanto o arquivo está rodando o áudio para não sobrecarregar
                time.sleep(CHUNK_DURATION)

        print(f"Total enviado: {total_sent} bytes "
              f"(~{total_sent / BYTES_PER_SECOND:.2f} s de áudio)")

    except FileNotFoundError:
        print(f"ERRO: não encontrei o arquivo {AUDIO_FILE}")


def main():
    #Criando socket
    udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp.bind((HOST, PORT))
    print(f"Servidor UDP ouvindo em {HOST}:{PORT}")

    #Cliente mandou mensagem
    message, address = udp.recvfrom(1024)
    print(message.decode('utf-8', errors='ignore'))

    #Enviando chunks
    send_chunks(udp, address)

    #Fechando socket
    udp.close()
    print("Servidor encerrado.")


if __name__ == "__main__":
    main()

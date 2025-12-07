import socket
import pyaudio
import struct
import threading
import queue
import time

HOST = "127.0.0.1"
PORT = 50007

FORMAT = pyaudio.paInt16
CHANNELS = 2
RATE = 44100

CHUNK_SIZE = 8192          # tem que bater com o servidor
BUFFER_SECONDS = 3.0       # Segundos para o pré-buffer
MAX_PREBUFFER_WAIT = 10.0  # Tempo máximo de espera do pré-buffer
SOCKET_TIMEOUT = 5.0       # Tempo máximo sem receber nada antes de assumir que acabou (segundos)


def receiver_thread(sock: socket.socket,
                    audio_queue: "queue.Queue[bytes]",
                    finished_event: threading.Event):
    try:
        print("receiver_thread: esperando pacotes UDP...")

        #Timeout
        sock.settimeout(SOCKET_TIMEOUT)

        while True:
            try:
                packet, addr = sock.recvfrom(4 + CHUNK_SIZE)
            except socket.timeout:
                print(f"receiver_thread: {SOCKET_TIMEOUT}s sem receber nada. Assumindo fim da transmissão.")
                break
            except OSError:
                #Socket foi fechado em outro lugar
                print("receiver_thread: socket fechado.")
                break

            if len(packet) < 4:
                print("receiver_thread: pacote muito pequeno, ignorando.")
                continue

            (block_size,) = struct.unpack(">I", packet[:4])
            print(f"receiver_thread: block_size = {block_size}")

            if block_size == 0:
                print("receiver_thread: fim da música recebido (block_size = 0).")
                break

            audio_data = packet[4:4 + block_size]
            audio_queue.put(audio_data)

    finally:
        finished_event.set()
        sock.close()
        print("receiver_thread: finalizada.")


def main():
    #Socket UDP
    cliente = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    servidor = (HOST, PORT)

    #Mensagem inicial para o servidor saber para quem mandar o áudio
    cliente.sendto("Quero desafiar a gravidade!".encode("utf-8"), servidor)
    print("Cliente: pedido de música enviado ao servidor.")

    #Acionando pyAudio
    p = pyaudio.PyAudio()
    stream = p.open(format=FORMAT,
                    channels=CHANNELS,
                    rate=RATE,
                    output=True)

    #Buffer (fila) e evento de término
    audio_queue: "queue.Queue[bytes]" = queue.Queue(maxsize=200)
    finished_event = threading.Event()

    #Thread de recebimento
    t = threading.Thread(
        target=receiver_thread,
        args=(cliente, audio_queue, finished_event),
        daemon=True
    )
    t.start()

    # Pré-buffer (para garantir reprodução contínua)
    sample_width = p.get_sample_size(FORMAT)
    bytes_per_second = RATE * CHANNELS * sample_width
    target_buffer_bytes = int(BUFFER_SECONDS * bytes_per_second)

    print(f"Pré-carregando ~{BUFFER_SECONDS} segundos de áudio no buffer...")
    buffered_bytes = 0
    prebuffer_chunks = []

    start_time = time.time()
    while buffered_bytes < target_buffer_bytes and not (finished_event.is_set() and audio_queue.empty()):
        #Se demorar demais pra encher o pré-buffer, desiste e toca o que tiver
        if time.time() - start_time > MAX_PREBUFFER_WAIT:
            print("Timeout no pré-buffer, seguindo com o que já temos.")
            break

        try:
            chunk = audio_queue.get(timeout=0.1)
            prebuffer_chunks.append(chunk)
            buffered_bytes += len(chunk)
        except queue.Empty:
            #Ainda não chegou nada, tenta de novo
            pass

    print(f"Pré-buffer concluído com {buffered_bytes} bytes (~{buffered_bytes / bytes_per_second:.2f} s).")

    #Toca o que já foi bufferizado
    for chunk in prebuffer_chunks:
        stream.write(chunk)

    print("Começando a reprodução contínua...")

    #Reprodução contínua
    idle_start = None
    while True:
        #Se servidor sinalizou fim e o buffer esvaziou, acabou a música
        if finished_event.is_set() and audio_queue.empty():
            print("Main loop: finished_event set e fila vazia. Encerrando reprodução.")
            break

        try:
            chunk = audio_queue.get(timeout=0.1)
            idle_start = None  # reset ocioso
            stream.write(chunk)
        except queue.Empty:
            #Nada chegou nesse intervalo de 0.1s.
            if idle_start is None:
                idle_start = time.time()
            else:
                #Se o receiver_thread já sinalizou fim, o break acima vai encerrar.
                if time.time() - idle_start > SOCKET_TIMEOUT:
                    print("Main loop: muito tempo sem novos chunks. Encerrando reprodução por inatividade.")
                    break
            pass

    #Encerramento
    print("Reprodução finalizada.")
    stream.stop_stream()
    stream.close()
    p.terminate()
    print("Cliente finalizado.")


if __name__ == "__main__":
    main()

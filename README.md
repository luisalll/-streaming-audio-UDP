# 🎵 Streaming de Áudio UDP (WAV) – Cliente & Servidor

## 📝 Sobre
Este projeto implementa um sistema distribuído de **streaming contínuo de áudio via UDP**, onde um **servidor envia um arquivo WAV em blocos** e um **cliente reproduz em tempo real**, utilizando PyAudio e buffer inteligente.  
A solução simula um fluxo contínuo, com pré-buffer, controle de latência e thread dedicada de recepção.

---

## 📖 Informações
Este projeto demonstra conceitos essenciais de:

- comunicação **cliente-servidor** usando *Sockets UDP*,
- **streaming contínuo** de dados binários,
- reprodução de áudio PCM através do **PyAudio**,
- uso de **threads** para recepção paralela,
- técnicas de **pré-buffer** e detecção automática de fim,
- protocolo básico:  
  **4 bytes (big-endian) com o tamanho do chunk** + **dados do áudio**.

O servidor divide o arquivo WAV em blocos de **8192 bytes**, envia cada um precedido por um cabeçalho, e o cliente recebe e reproduz conforme os chunks chegam.

---

## 🏁 Como Utilizar

### Clone o repositório
```
git clone https://github.com/SEU-USUARIO/streaming-audio-udp.git
cd streaming-audio-udp
```

### Entre no arquivo do cliente e preencha com o IP do servidor onde tem:

`HOST = "IP DO SERVIDOR AQUI" #colocar o ip na hora de testar!!`

(você pode executar o comando `ipconfig` no terminal onde será rodado o servidor para descobrir essa informação)

---

## 📦 Pré-requisitos
Python3 e pip

```
sudo apt install python3 python3-pip
```

PyAudio

```
pip install pyaudio
```
---

## 📱 Usabilidade
### Rodando o Servidor 🔊

O servidor:

- abre um socket UDP,

- aguarda a mensagem inicial do cliente,

- lê o arquivo WAV,

- envia em blocos,

- envia block_size = 0 para indicar o fim.

#### Execute:

```
python server.py
```

### Rodando o Cliente 🎧

O cliente:

- envia sinal “estou pronto” ao servidor,

- inicia uma thread para receber os pacotes,

- monta um pré-buffer de alguns segundos,

- começa a reprodução contínua.

#### Execute:
```
python client.py
```
---

## 🎶 Resultados Esperados


- Carregamento do WAV

- Fatiamento em chunks

- Envio via UDP

- Recepção paralela

- Pré-bufferização

- Reprodução contínua em tempo real

- O sistema valida corretamente o ciclo completo de envio e reprodução assíncrona

---

## ⛏️ Tecnologias Utilizadas

- Python 3

- Sockets UDP

- Threads (threading)

- PyAudio

- Queue

- Struct

- WAV PCM 16-bit

---

## 🎤 Equipe

[Caio Lopes](https://github.com/caioolops)

[Letícia Uchôa](https://github.com/leticiauchoa)

[Lorena Castello Branco](https://github.com/lccb2)

[Luísa Longo](https://github.com/luisalll)

[Maria Eduarda Braga](https://github.com/mecbDuda)

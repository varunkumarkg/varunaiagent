let ws;
let audioContext;
let processor;
let input;

async function startRecording() {
    ws = new WebSocket("ws://127.0.0.1:8000/ws");

    ws.onopen = () => console.log("Connected");
    ws.onmessage = (event) => console.log("Transcript:", event.data);

    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

    audioContext = new AudioContext();
    console.log("Sample Rate:", audioContext.sampleRate);

    input = audioContext.createMediaStreamSource(stream);

    processor = audioContext.createScriptProcessor(4096, 1, 1);

    processor.onaudioprocess = (event) => {
        if (!ws || ws.readyState !== 1) return;

        const inputData = event.inputBuffer.getChannelData(0);
        if (!inputData || inputData.length === 0) return;

        const downsampled = downsampleBuffer(
            inputData,
            audioContext.sampleRate,
            16000
        );

        const int16Data = convertFloat32ToInt16(downsampled);

        ws.send(int16Data);
    };

    input.connect(processor);
    processor.connect(audioContext.destination);
}

function stopRecording() {
    processor.disconnect();
    input.disconnect();
    ws.close();
}

function convertFloat32ToInt16(buffer) {
    let l = buffer.length;
    let buf = new Int16Array(l);

    for (let i = 0; i < l; i++) {
        buf[i] = Math.max(-1, Math.min(1, buffer[i])) * 0x7fff;
    }

    return buf.buffer;
}

function downsampleBuffer(buffer, inputSampleRate, outputSampleRate) {
    if (inputSampleRate === outputSampleRate) return buffer;

    const sampleRateRatio = inputSampleRate / outputSampleRate;
    const newLength = Math.round(buffer.length / sampleRateRatio);
    const result = new Float32Array(newLength);

    let offsetResult = 0;
    let offsetBuffer = 0;

    while (offsetResult < result.length) {
        const nextOffsetBuffer = Math.round((offsetResult + 1) * sampleRateRatio);
        let accum = 0, count = 0;

        for (let i = offsetBuffer; i < nextOffsetBuffer && i < buffer.length; i++) {
            accum += buffer[i];
            count++;
        }

        result[offsetResult] = accum / count;
        offsetResult++;
        offsetBuffer = nextOffsetBuffer;
    }

    return result;
}
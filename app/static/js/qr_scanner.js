document.addEventListener("DOMContentLoaded", () => {
    const startButton = document.getElementById("qr-reader-start");
    const stopButton = document.getElementById("qr-reader-stop");
    const video = document.getElementById("qr-video");
    const status = document.getElementById("qr-reader-status");
    const codeInput = document.getElementById("codigo_qr");
    const form = document.querySelector(".validar-entrada-form");

    if (!startButton || !stopButton || !video || !status || !codeInput || !form) {
        return;
    }

    const canvas = document.createElement("canvas");
    const context = canvas.getContext("2d", {willReadFrequently: true});
    let stream = null;
    let scanning = false;
    let nextFrame = null;

    const updateStatus = (message, state = "") => {
        status.textContent = message;
        if (state) {
            status.dataset.state = state;
        } else {
            delete status.dataset.state;
        }
    };

    const stopScanner = () => {
        scanning = false;

        if (nextFrame !== null) {
            window.clearTimeout(nextFrame);
            nextFrame = null;
        }

        if (stream) {
            stream.getTracks().forEach((track) => track.stop());
            stream = null;
        }

        video.srcObject = null;
        video.hidden = true;
        startButton.hidden = false;
        stopButton.hidden = true;
    };

    const scanFrame = () => {
        if (!scanning) {
            return;
        }

        if (video.readyState >= HTMLMediaElement.HAVE_CURRENT_DATA) {
            canvas.width = video.videoWidth;
            canvas.height = video.videoHeight;
            context.drawImage(video, 0, 0, canvas.width, canvas.height);

            const image = context.getImageData(0, 0, canvas.width, canvas.height);
            const qrCode = window.jsQR(
                image.data,
                image.width,
                image.height,
                {inversionAttempts: "dontInvert"}
            );

            if (qrCode && qrCode.data) {
                codeInput.value = qrCode.data.trim();
                stopScanner();
                updateStatus(
                    "Código QR leído. Revisalo y presioná Validar entrada.",
                    "success"
                );
                codeInput.focus();
                return;
            }
        }

        nextFrame = window.setTimeout(scanFrame, 100);
    };

    const startScanner = () => {
        if (typeof window.jsQR !== "function") {
            updateStatus(
                "No se pudo cargar el lector QR. Ingresá el código manualmente.",
                "error"
            );
            return;
        }

        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            updateStatus(
                "El navegador no permite acceder a la cámara. Ingresá el código manualmente.",
                "error"
            );
            return;
        }

        navigator.mediaDevices.getUserMedia({
            video: {facingMode: {ideal: "environment"}},
            audio: false
        }).then((cameraStream) => {
            stream = cameraStream;
            video.srcObject = stream;
            video.hidden = false;
            return video.play();
        }).then(() => {
            scanning = true;
            startButton.hidden = true;
            stopButton.hidden = false;
            updateStatus("Buscando un código QR frente a la cámara…");
            scanFrame();
        }).catch(() => {
            stopScanner();
            updateStatus(
                "No se pudo abrir la cámara. Revisá el permiso del navegador o ingresá el código manualmente.",
                "error"
            );
        });
    };

    startButton.addEventListener("click", startScanner);
    stopButton.addEventListener("click", () => {
        stopScanner();
        updateStatus("La cámara está detenida.");
    });
    form.addEventListener("submit", () => {
        const submitButton = form.querySelector(".validar-entrada-submit");
        if (submitButton) {
            submitButton.disabled = true;
            submitButton.textContent = "Validando…";
        }
    });
    window.addEventListener("pagehide", stopScanner);
});

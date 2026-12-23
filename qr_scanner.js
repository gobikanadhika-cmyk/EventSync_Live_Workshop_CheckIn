let html5QrCode;

function startQRScanner() {
    const scannerElement = document.getElementById("qr-reader");

    if (!scannerElement) {
        alert("QR scanner area not found.");
        return;
    }

    html5QrCode = new Html5Qrcode("qr-reader");

    html5QrCode.start(
        { facingMode: "environment" },
        {
            fps: 10,
            qrbox: { width: 250, height: 250 }
        },
        function (decodedText) {

            document.getElementById("qr-result").textContent =
                "Participant code detected: " + decodedText;

            document.getElementById("qr-code").value = decodedText;

            html5QrCode.stop().then(function () {
                document.getElementById("qr-form").submit();
            });

        },
        function () { }
    ).catch(function (error) {
        alert("Camera error: " + error);
    });
}
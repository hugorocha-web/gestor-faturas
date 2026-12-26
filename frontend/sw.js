self.addEventListener("install", () => {
    self.skipWaiting();
});

self.addEventListener("activate", () => {
    console.log("Nova versão do Service Worker ativada!");
});

self.addEventListener("push", (event) => {

    const dados = event.data.json();

    console.log("Dados recebidos:", dados);

    event.waitUntil(
        self.registration.showNotification(dados.titulo, {
            body: dados.mensagem,
            icon: "./icons/icon-192.png"
        })
    );

});
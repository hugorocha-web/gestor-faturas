self.addEventListener("install", () => {
    console.log("Service Worker instalado!");
});

self.addEventListener("activate", () => {
    console.log("Service Worker ativado!");
});
self.addEventListener("push", (event) => {

    const dados = event.data.json();

    event.waitUntil(
        self.registration.showNotification(dados.titulo, {
            body: dados.mensagem,
            icon: "./icons/icon-192.png"
        })
    );

});
"use strict";

const API_BASE = "http://127.0.0.1:8000";
const LISTAR_ROTA = "/faturas";

const ATUALIZAR_ROTA = (id, valor) =>
    `/faturas/${encodeURIComponent(id)}/${valor}/pagamento`;

const $ = (id) => document.getElementById(id);

const state = {
    invoices: [],
    demo: false,
    loaded: false,
    loading: false,
    saving: false,
    selected: null,
    ascending: true,
    lastSync: null,
    error: ""
};

const money = new Intl.NumberFormat("pt-BR", {
    style: "currency",
    currency: "BRL"
});

const dateFormatter = new Intl.DateTimeFormat("pt-BR", {
    timeZone: "UTC"
});

const labels = {
    pending: "Em aberto",
    soon: "Vence em breve",
    late: "Atrasada",
    paid: "Paga",
    unknown: "Sem vencimento"
};

let toastTimer;

function dateKey(value) {
    const match = String(value ?? "").match(
        /^(\d{4})-(\d{2})-(\d{2})(?:$|T)/
    );

    if (!match) return null;

    const [, y, m, d] = match;
    const result = new Date(Date.UTC(+y, +m - 1, +d));

    return result.toISOString().slice(0, 10) === y + "-" + m + "-" + d
        ? result.getTime()
        : null;
}

function todayKey() {
    const now = new Date();

    return Date.UTC(
        now.getFullYear(),
        now.getMonth(),
        now.getDate()
    );
}

function formatDate(value) {
    const key = dateKey(value);

    return key === null
        ? "—"
        : dateFormatter.format(new Date(key));
}

function daysUntil(value) {
    const key = dateKey(value);

    return key === null
        ? null
        : Math.round((key - todayKey()) / 86400000);
}

function statusOf(invoice) {
    if (invoice.paga) return "paid";

    const days = daysUntil(invoice.vencimento);

    if (days === null) return "unknown";
    if (days < 0) return "late";
    if (days <= 7) return "soon";

    return "pending";
}

function normalized(value) {
    return String(value ?? "")
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .toLowerCase();
}

function companyName(name) {
    const lower = normalized(name);

    if (lower.includes("agua")) return "Águas do Piauí";
    if (lower.includes("equatorial")) return "Equatorial Energia";

    return String(name || "Empresa não identificada");
}

function normalizeInvoice(item) {
    if (!item || typeof item !== "object") {
        throw new Error("A API retornou uma fatura inválida.");
    }

    const id = item._id ?? item.id;
    const rawAmount = item.valor_total;

    const amount =
        typeof rawAmount === "string"
            ? Number(rawAmount.replace(",", "."))
            : typeof rawAmount === "number"
                ? rawAmount
                : NaN;

    if (
        id == null ||
        typeof id !== "string" ||
        !id ||
        !Number.isFinite(amount) ||
        amount < 0 ||
        typeof item.paga !== "boolean"
    ) {
        throw new Error(
            "A fatura precisa ter ID, valor_total e paga válidos."
        );
    }

    return {
        ...item,
        _id: id,
        nome_da_empresa: companyName(
            item.nome_da_empresa ?? item.nome_empresa
        ),
        valor_total: amount,
        paga: item.paga
    };
}

function make(tag, className, text) {
    const el = document.createElement(tag);

    if (className) el.className = className;
    if (text !== undefined) el.textContent = text;

    return el;
}

function setNotice(message, error = false) {
    $("notice").hidden = !message;
    $("notice").textContent = message;
    $("notice").classList.toggle("error", error);
}

function connection(message, kind) {
    $("connection-status").textContent = message;
    $("connection-dot").className =
        "connection-dot " + (kind || "");
}

function toast(message) {
    if ($("details-dialog").open) {
        $("detail-feedback").textContent = message;
        $("detail-feedback").hidden = false;
        return;
    }

    $("toast").textContent = message;
    $("toast").hidden = false;

    clearTimeout(toastTimer);

    toastTimer = setTimeout(() => {
        $("toast").hidden = true;
    }, 4200);
}

async function api(path, options = {}) {
    const controller = new AbortController();

    const timeout = setTimeout(
        () => controller.abort(),
        15000
    );

    try {
        const response = await fetch(
            API_BASE.replace(/\/$/, "") + path,
            {
                ...options,
                signal: controller.signal,
                headers: {
                    Accept: "application/json",
                    ...(options.headers || {})
                }
            }
        );

        if (!response.ok) {
            let detail;

            try {
                detail = (await response.json()).detail;
            } catch {}

            throw new Error(
                "HTTP " + response.status +
                (typeof detail === "string" ? ": " + detail : "")
            );
        }

        if (response.status === 204) return null;

        const content = await response.text();

        return content ? JSON.parse(content) : null;

    } finally {
        clearTimeout(timeout);
    }
}

function renderCompanies() {
    const previous = $("company-filter").value;

    const names = [
        ...new Set(state.invoices.map(x => x.nome_da_empresa))
    ].sort((a, b) => a.localeCompare(b, "pt-BR"));

    $("company-filter").replaceChildren(
        new Option("Todas as empresas", "")
    );

    names.forEach(name => {
        $("company-filter").append(new Option(name, name));
    });

    $("company-filter").value =
        names.includes(previous) ? previous : "";
}

function updateSummary() {
    const groups = {
        open: state.invoices.filter(f => !f.paga),
        soon: state.invoices.filter(f => statusOf(f) === "soon"),
        late: state.invoices.filter(f => statusOf(f) === "late"),
        paid: state.invoices.filter(f => f.paga)
    };

    const hints = {
        open: "pendente",
        soon: "nos próximos 7 dias",
        late: "em atraso",
        paid: "quitada"
    };

    for (const [key, items] of Object.entries(groups)) {
        const totalCents = items.reduce(
            (sum, f) => sum + Math.round(f.valor_total * 100),
            0
        );

        $("total-" + key).textContent = state.loaded
            ? money.format(totalCents / 100)
            : "—";

        $("count-" + key).textContent = state.loaded
            ? items.length +
              (items.length === 1 ? " fatura " : " faturas ") +
              (
                  items.length !== 1 &&
                  ["open", "paid"].includes(key)
                      ? hints[key] + "s"
                      : hints[key]
              )
            : "—";
    }
}

function filteredInvoices() {
    const query = normalized($("search").value.trim());
    const company = $("company-filter").value;
    const status = $("status-filter").value;

    return state.invoices.filter(f => {
        const searchable = normalized([
            f.nome_da_empresa,
            f.matricula,
            f.referencia,
            f.n_fatura
        ].join(" "));

        const statusMatch =
            !status ||
            (
                status === "pending"
                    ? !f.paga &&
                      ["pending", "soon"].includes(statusOf(f))
                    : statusOf(f) === status
            );

        return (
            (!query || searchable.includes(query)) &&
            (!company || f.nome_da_empresa === company) &&
            statusMatch
        );

    }).sort((a, b) => {
        const x = dateKey(a.vencimento);
        const y = dateKey(b.vencimento);

        if (x === null) return y === null ? 0 : 1;
        if (y === null) return -1;

        return (x - y) * (state.ascending ? 1 : -1);
    });
}

function cell(row, label, content, className) {
    const td = make("td", className);

    if (label) td.dataset.label = label;

    if (typeof content === "string") {
        td.textContent = content;
    } else {
        td.append(content);
    }

    row.append(td);
}

function render() {
    updateSummary();

    const items = filteredInvoices();

    $("invoice-list").replaceChildren();

    for (const f of items) {
        const row = make("tr");
        const company = make("div", "company");

        const isWater = normalized(f.nome_da_empresa)
            .includes("agua");

        const icon = make(
            "span",
            "company-icon " + (isWater ? "water" : "energy"),
            isWater ? "♒" : "ϟ"
        );

        icon.setAttribute("aria-hidden", "true");

        const info = make("div");

        info.append(
            make("strong", "", f.nome_da_empresa),
            make("small", "", "Matrícula " + (f.matricula || "—"))
        );

        company.append(icon, info);

        cell(row, "", company);

        cell(
            row,
            "Referência",
            String(f.referencia || "—")
        );

        cell(
            row,
            "Vencimento",
            formatDate(f.vencimento)
        );

        cell(
            row,
            "Valor",
            money.format(f.valor_total),
            "amount"
        );

        cell(
            row,
            "Situação",
            make(
                "span",
                "badge " + statusOf(f),
                labels[statusOf(f)]
            )
        );

        const button = make(
            "button",
            "row-button",
            "Ver detalhes →"
        );

        button.type = "button";

        button.addEventListener("click", () => {
            openDetails(f._id);
        });

        cell(row, "", button);

        $("invoice-list").append(row);
    }

    $("record-count").textContent = state.loaded
        ? state.invoices.length +
          (
              state.invoices.length === 1
                  ? " fatura registrada"
                  : " faturas registradas"
          )
        : state.loading
            ? "Consultando a API…"
            : "Faturas indisponíveis";

    $("result-count").textContent = state.loaded
        ? "Exibindo " + items.length +
          " de " + state.invoices.length + " faturas"
        : "—";

    $("empty").hidden = items.length > 0;

    $("empty-title").textContent = state.loading
        ? "Carregando faturas"
        : !state.loaded
            ? "Não foi possível carregar"
            : state.invoices.length
                ? "Nenhuma fatura encontrada"
                : "Nenhuma fatura cadastrada";

    $("empty-message").textContent = state.loading
        ? "Consultando seu servidor."
        : !state.loaded
            ? "Verifique se o FastAPI está rodando e tente atualizar."
            : state.invoices.length
                ? "Experimente alterar os filtros de busca."
                : "As faturas aparecerão aqui após serem importadas pelo backend.";

    $("last-updated").textContent = state.lastSync
        ? "Atualizado às " +
          state.lastSync.toLocaleTimeString("pt-BR", {
              hour: "2-digit",
              minute: "2-digit"
          })
        : "";

    $("refresh-button").disabled =
        state.loading || state.saving;

    $("demo-button").disabled =
        state.loading || state.saving;
}

async function loadInvoices() {
    if (state.loading || state.saving) return;

    if (state.demo) {
        render();
        toast("Dados de demonstração atualizados.");
        return;
    }

    state.loading = true;

    connection("Conectando…");
    setNotice("");
    render();

    try {
        const data = await api(LISTAR_ROTA);

        const items = Array.isArray(data)
            ? data
            : data?.faturas ?? data?.results;

        if (!Array.isArray(items)) {
            throw new Error("Esperava uma lista de faturas.");
        }

        state.invoices = items.map(normalizeInvoice);
        state.loaded = true;
        state.lastSync = new Date();
        state.error = "";

        connection("API conectada", "online");
        renderCompanies();

    } catch (error) {
        state.error = error.message;

        connection("API indisponível", "offline");

        setNotice(
            (
                state.loaded
                    ? "Não foi possível atualizar. Exibindo os últimos dados recebidos. "
                    : "Não foi possível conectar à API. "
            ) + error.message,
            true
        );

    } finally {
        state.loading = false;
        render();
    }
}

function demoDate(days) {
    return new Date(
        todayKey() + days * 86400000
    ).toISOString().slice(0, 10);
}

function demoInvoices() {
    return [
        ["demo1", "Águas do Piauí", "100000001-0", 109.75, -4, false],
        ["demo2", "Equatorial Energia", "200000001", 129.57, 4, false],
        ["demo3", "Águas do Piauí", "100000002-0", 98.20, 12, false],
        ["demo4", "Equatorial Energia", "200000002", 245.90, -8, true],
        ["demo5", "Águas do Piauí", "100000003-0", 87.40, 1, false]

    ].map(([id, company, matricula, valor, days, paga]) => {
        const due = demoDate(days);

        return {
            _id: id,
            nome_da_empresa: company,
            matricula,
            valor_total: valor,
            vencimento: due,
            emissao: demoDate(days - 25),
            referencia: due.slice(5, 7) + "/" + due.slice(0, 4),
            n_fatura: id,
            linha_pagamento: "",
            paga
        };
    });
}

function switchDemo() {
    if (state.loading || state.saving) return;

    $("details-dialog").close();

    state.demo = !state.demo;
    state.invoices = [];
    state.lastSync = null;
    state.loaded = false;
    state.error = "";

    $("demo-button").textContent = state.demo
        ? "Voltar à API"
        : "Modo demonstração";

    if (state.demo) {
        state.invoices = demoInvoices();
        state.loaded = true;

        connection("Demonstração");

        setNotice(
            "Modo demonstração: dados fictícios. As alterações não afetam seu banco de dados."
        );

        renderCompanies();
        render();

    } else {
        renderCompanies();
        loadInvoices();
    }
}

function findSelected() {
    return state.invoices.find(
        f => f._id === state.selected
    );
}

function openDetails(id) {
    state.selected = id;

    const f = findSelected();

    if (!f) return;

    $("detail-title").textContent = f.nome_da_empresa;

    const details = make("div", "detail-grid");

    const fields = [
        ["Matrícula", f.matricula],
        ["Número da fatura", f.n_fatura],
        ["Referência", f.referencia],
        ["Emissão", formatDate(f.emissao)],
        ["Vencimento", formatDate(f.vencimento)],
        ["Valor total", money.format(f.valor_total)],
        ["Situação", labels[statusOf(f)]]
    ];

    for (const [key, value] of fields) {
        const field = make("div", "detail-field");

        field.append(
            make("span", "", key),
            make("strong", "", String(value || "—"))
        );

        details.append(field);
    }

    const payment = make("div", "payment-line");

    payment.append(
        make("p", "", "Linha digitável"),
        make("code", "", f.linha_pagamento || "Não disponível")
    );

    $("detail-content").replaceChildren(details, payment);

    $("copy-button").disabled =
        !f.linha_pagamento || state.demo || state.saving;

    $("pay-button").textContent = f.paga
        ? "Marcar como não paga"
        : "Marcar como paga";

    $("pay-button").disabled =
        state.saving ||
        state.loading ||
        (!state.demo && !!state.error);

    if (!$("details-dialog").open) {
        $("detail-feedback").hidden = true;
        $("details-dialog").showModal();
    }
}

async function copyPayment() {
    const f = findSelected();

    if (!f?.linha_pagamento || state.demo) return;

    try {
        await navigator.clipboard.writeText(f.linha_pagamento);

        toast("Linha digitável copiada.");

    } catch {
        const selection = window.getSelection();
        const range = document.createRange();

        range.selectNodeContents(
            $("detail-content").querySelector("code")
        );

        selection.removeAllRanges();
        selection.addRange(range);

        toast("Código selecionado. Use Ctrl+C ou a opção Copiar.");
    }
}

async function togglePayment() {
    const f = findSelected();

    if (
        !f ||
        state.saving ||
        state.loading ||
        (!state.demo && state.error)
    ) return;

    const next = !f.paga;

    state.saving = true;

    $("pay-button").disabled = true;
    $("pay-button").textContent = "Salvando…";

    render();

    try {
        if (state.demo) {
            f.paga = next;

        } else {
            await api(ATUALIZAR_ROTA(f._id, next), {
                method: "PATCH"
            });

            const data = await api(LISTAR_ROTA);

            const items = Array.isArray(data)
                ? data
                : data?.faturas ?? data?.results;

            if (!Array.isArray(items)) {
                throw new Error("Resposta de confirmação inválida.");
            }

            state.invoices = items.map(normalizeInvoice);
            state.lastSync = new Date();

            if (
                state.invoices.find(
                    item => item._id === f._id
                )?.paga !== next
            ) {
                throw new Error(
                    "O servidor não confirmou a alteração."
                );
            }
        }

        toast(
            next
                ? "Fatura marcada como paga."
                : "Fatura marcada como não paga."
        );

    } catch (error) {
        toast("Não foi possível confirmar a alteração: " + error.message);

    } finally {
        state.saving = false;

        renderCompanies();
        render();

        if ($("details-dialog").open && findSelected()) {
            openDetails(state.selected);
        }
    }
}

$("today").textContent = new Date().toLocaleDateString(
    "pt-BR",
    {
        weekday: "long",
        day: "numeric",
        month: "long",
        year: "numeric"
    }
);

$("refresh-button").addEventListener("click", loadInvoices);

$("demo-button").addEventListener("click", switchDemo);

$("search").addEventListener("input", render);

$("company-filter").addEventListener("change", render);

$("status-filter").addEventListener("change", render);

$("sort-button").addEventListener("click", () => {
    state.ascending = !state.ascending;

    $("sort-button").textContent =
        state.ascending ? "↑" : "↓";

    render();
});

$("clear-filters").addEventListener("click", () => {
    $("search").value = "";
    $("company-filter").value = "";
    $("status-filter").value = "";

    render();
});

$("close-dialog").addEventListener("click", () => {
    $("details-dialog").close();
});

$("copy-button").addEventListener("click", copyPayment);

$("pay-button").addEventListener("click", togglePayment);

document.querySelectorAll(".nav-link").forEach(link => {
    link.addEventListener("click", () => {
        document.querySelectorAll(".nav-link").forEach(item => {
            item.classList.toggle("active", item === link);
        });
    });
});

loadInvoices();

if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("./sw.js")
        .then(registration => {
            console.log("Service Worker registrado!", registration);
        })
        .catch(error => {
            console.log("Erro no registro:", error);
        });
}

async function permitirNotificacoes() {

    const permissao = await Notification.requestPermission();

    if (permissao === "granted") {

        const registro = await navigator.serviceWorker.ready;

        registro.showNotification("Gestor de Faturas", {
            body: "Minha primeira notificação!",
            icon: "./icons/icon-192.png"
        });

    }

}
async function inscreverDispositivo() {

    const registro = await navigator.serviceWorker.ready;

    const inscricao = await registro.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: "BHs7eOdJ0bB7TL7qNVLppyEvpLMh-mYls0mkPDrzcZ4rbYg8hVQhIl4IGf-LOivmc69XRt00Vvm3aFDfWPuWjpQ"
    });

    console.log(inscricao.toJSON());
    await api("/notificacoes/inscricao", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(inscricao.toJSON())
    });

}

async function permitirNotificacoes() {

    const permissao = await Notification.requestPermission();

    if (permissao === "granted") {

        await inscreverDispositivo();

    }

}
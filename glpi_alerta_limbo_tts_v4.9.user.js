// ==UserScript==
// @name         GLPI Alerta de Limbo TTS (v4.9)
// @namespace    http://tampermonkey.net/
// @version      4.9
// @description  Notifica novos chamados e emite alerta de voz (TTS) após 3 minutos sem atribuição.
// @author       Manus
// @match        *://*/front/ticket.php*
// @grant        GM_notification
// @grant        GM_setValue
// @grant        GM_getValue
// @run-at       document-end
// ==/UserScript==

(function() {
    'use strict';

    // --- CONFIGURAÇÕES ---
    const POLLING_INTERVAL_MS = 30000; // 30 segundos para recarregar e verificar
    const LIMBO_THRESHOLD_MS = 180000; // 3 minutos (180.000 ms)

    // Estado persistente usando localStorage para garantir que sobrevive ao reload
    let limboState = JSON.parse(localStorage.getItem('glpi_limbo_state') || '{}');

    function saveState() {
        localStorage.setItem('glpi_limbo_state', JSON.stringify(limboState));
    }

    function speak(text) {
        const msg = new SpeechSynthesisUtterance(text);
        msg.lang = 'pt-BR';
        msg.rate = 0.9; // Um pouco mais lento para ser claro
        window.speechSynthesis.speak(msg);
    }

    function triggerLimboAlert() {
        console.log("[GLPI Alerta] Disparando alerta de voz...");
        // Frase solicitada pelo usuário com as pausas
        speak("Ainda tem chamado na fila sem atribuição.");
        setTimeout(() => {
            speak("Por favor verifiquem.");
            setTimeout(() => {
                speak("Temos que diminuir a glosa.");
            }, 1500);
        }, 3500);
    }

    function checkTickets() {
        console.log("[GLPI Alerta] Verificando chamados...");
        const table = document.querySelector('table.search-results');
        if (!table) return;

        const rows = table.querySelectorAll('tbody tr');
        const now = Date.now();
        let activeLimboIds = new Set();

        rows.forEach(row => {
            const cells = row.cells;
            if (cells.length < 7) return;

            const ticketId = cells[1].innerText.trim().replace(/\s/g, '');
            const tecnico = cells[6].innerText.trim(); // Coluna 7 (índice 6) - Atribuído Técnico

            // Se o técnico estiver vazio ou for um traço
            if (tecnico === "" || tecnico === "-") {
                activeLimboIds.add(ticketId);
                
                if (!limboState[ticketId]) {
                    // Primeiro registro do chamado no limbo
                    limboState[ticketId] = { start: now, alerted: false };
                    console.log(`[GLPI Alerta] Chamado ${ticketId} entrou no limbo.`);
                } else {
                    const timeInLimbo = now - limboState[ticketId].start;
                    console.log(`[GLPI Alerta] Chamado ${ticketId} está no limbo há ${Math.round(timeInLimbo/1000)}s`);
                    
                    if (timeInLimbo >= LIMBO_THRESHOLD_MS) {
                        triggerLimboAlert();
                        limboState[ticketId].alerted = true;
                    }
                }
            } else {
                // Se o chamado foi atribuído, remove do estado
                if (limboState[ticketId]) {
                    console.log(`[GLPI Alerta] Chamado ${ticketId} foi atribuído. Parando alerta.`);
                    delete limboState[ticketId];
                }
            }
        });

        // Limpeza de chamados que não estão mais na tela
        Object.keys(limboState).forEach(id => {
            if (!activeLimboIds.has(id)) {
                delete limboState[id];
            }
        });

        saveState();
    }

    // Inicia a verificação
    checkTickets();

    // Agenda o recarregamento da página
    setTimeout(() => {
        window.location.reload();
    }, POLLING_INTERVAL_MS);

})();

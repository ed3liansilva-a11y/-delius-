// ==UserScript==
// @name         GLPI Auto-Assign Meritocracia
// @namespace    http://tampermonkey.net/
// @version      2.0
// @description  Atribuição automática de chamados baseada em meritocracia (menor carga de esforço).
// @author       Manus
// @match        *://*/front/ticket.php*
// @grant        GM_xmlhttpRequest
// @grant        GM_notification
// ==/UserScript==

(function() {
    'use strict';

    // --- CONFIGURAÇÕES ---
    const REFRESH_INTERVAL = 30000; // 30 segundos
    const LIMBO_TIME_THRESHOLD = 3 * 60 * 1000; // 3 minutos no limbo antes da auto-atribuição
    
    // Lista de Técnicos N2 Sede e seus IDs internos no GLPI (Exemplo - Você precisará ajustar os IDs)
    // Para descobrir o ID, inspecione o dropdown de atribuição no GLPI
    const TECNICOS_N2 = [
        { nome: "ROBSON RODRIGUES DE SOUZA", id: 101, esforço: 0 },
        { nome: "ROLINDO MARQUES FRAGA COSTA", id: 102, esforço: 0 },
        { nome: "TIAGO VINICIUS DE CASTRO", id: 103, esforço: 0 },
        { nome: "RAIONE ALVES", id: 104, esforço: 0 },
        { nome: "MATEUS JUNIO LOPES DE ARAUJO", id: 105, esforço: 0 }
    ];

    // Pesos de Esforço (Mesma lógica do Dashboard)
    const PESOS = {
        AUDIENCIA: 20,
        FORMATACAO: 12,
        INCIDENTE: 8,
        CONFIGURACAO: 5,
        PADRAO: 1
    };

    function init() {
        console.log("[GLPI Auto-Assign] Sistema de Meritocracia Ativo.");
        analisarCargaAtual();
        verificarLimbo();
    }

    function analisarCargaAtual() {
        const table = document.querySelector('table.search-results');
        if (!table) return;

        const rows = table.querySelectorAll('tbody tr');
        rows.forEach(row => {
            const cells = row.cells;
            if (cells.length < 10) return;

            const tecnicoNome = cells[6].innerText.trim();
            const titulo = cells[2].innerText.trim().toUpperCase();
            
            const tecnico = TECNICOS_N2.find(t => t.nome === tecnicoNome);
            if (tecnico) {
                let peso = PESOS.PADRAO;
                if (titulo.includes("AUDIÊNCIA") || titulo.includes("EVENTO")) peso = PESOS.AUDIENCIA;
                else if (titulo.includes("FORMATAÇÃO")) peso = PESOS.FORMATACAO;
                else if (titulo.includes("INCIDENTE")) peso = PESOS.INCIDENTE;
                else if (titulo.includes("CONFIGURAÇÃO")) peso = PESOS.CONFIGURACAO;
                
                tecnico.esforço += peso;
            }
        });
        console.log("[GLPI Auto-Assign] Carga calculada:", TECNICOS_N2);
    }

    function verificarLimbo() {
        const table = document.querySelector('table.search-results');
        if (!table) return;

        const rows = table.querySelectorAll('tbody tr');
        rows.forEach(row => {
            const cells = row.cells;
            const tecnico = cells[6].innerText.trim();
            const ticketID = cells[1].innerText.trim().replace(/\s/g, '');

            if (tecnico === "" || tecnico === "-") {
                console.log(`[GLPI Auto-Assign] Chamado ${ticketID} está no limbo. Iniciando processo de atribuição...`);
                atribuirParaMenorCarga(ticketID);
            }
        });
    }

    function atribuirParaMenorCarga(ticketID) {
        // Encontra o técnico com menor esforço acumulado
        const tecnicoEscolhido = TECNICOS_N2.reduce((prev, curr) => (prev.esforço < curr.esforço) ? prev : curr);

        console.log(`[GLPI Auto-Assign] Atribuindo chamado ${ticketID} para ${tecnicoEscolhido.nome} (Carga: ${tecnicoEscolhido.esforço})`);

        // Ação de Atribuição via AJAX (Simulação da ação em massa do GLPI)
        // Nota: O endpoint e os parâmetros dependem da versão exata do seu GLPI
        const csrfToken = document.querySelector('meta[name="glpi:csrf_token"]')?.content;

        GM_xmlhttpRequest({
            method: "POST",
            url: "/ajax/massiveaction.php",
            data: `action=assign&itemtype=Ticket&items[Ticket][]=${ticketID}&users_id_assign=${tecnicoEscolhido.id}&_glpi_csrf_token=${csrfToken}`,
            headers: {
                "Content-Type": "application/x-www-form-urlencoded"
            },
            onload: function(response) {
                if (response.status === 200) {
                    GM_notification({
                        title: "Atribuição Automática",
                        text: `Chamado ${ticketID} atribuído a ${tecnicoEscolhido.nome} por meritocracia.`,
                        timeout: 5000
                    });
                    // Atualiza o esforço localmente para não sobrecarregar o mesmo técnico antes do reload
                    tecnicoEscolhido.esforço += 5; 
                }
            }
        });
    }

    // Iniciar
    init();

    // Reload para atualizar a lista e o ranking
    setTimeout(() => location.reload(), REFRESH_INTERVAL);

})();

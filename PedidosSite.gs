/**
 * Little Lotus — Pedidos de marcação do site
 *
 * Recebe os pedidos do formulário de babyspa-littlelotus.com, grava-os no separador
 * "Pedidos do site" da folha de gestão e envia um aviso por e-mail à clínica.
 *
 * Instalação (projeto Apps Script NOVO e separado da app de gestão):
 * 1. Em script.google.com › Novo projeto, com a conta da clínica. Nome: "Little Lotus — Pedidos do site".
 * 2. Cole este ficheiro e preencha ID_FOLHA e EMAIL_AVISO abaixo.
 * 3. Implementar › Nova implementação › Aplicação Web:
 *      Executar como: Eu  ·  Quem tem acesso: Qualquer pessoa
 * 4. Copie o URL (termina em /exec) e cole-o no painel do site:
 *      Definições do site › Ligação dos pedidos de marcação
 */

// ID da Google Sheet da app de gestão (parte do link entre /d/ e /edit)
const ID_FOLHA = 'COLE_AQUI_O_ID_DA_FOLHA';
// E-mail que recebe o aviso de cada pedido novo
const EMAIL_AVISO = 'littlelotus.babyspa@gmail.com';
const SEPARADOR = 'Pedidos do site';
const CABECALHO = ['Recebido em', 'Estado', 'Nome', 'Telemóvel', 'E-mail', 'Serviço',
                   'Para quem', 'Preferências de horário', 'Mensagem', 'Consentimento', 'Origem'];

function doPost(e) {
  try {
    const p = (e && e.parameter) || {};
    if (p.website) return resposta_('ok'); // campo escondido preenchido = robô
    const limpo = k => String(p[k] || '').replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, 1000);
    const nome = limpo('nome'), tel = limpo('telefone'), servico = limpo('servico'), pref = limpo('preferencias');
    if (!nome || !tel || !servico || !pref || p.consentimento !== 'sim') return resposta_('dados em falta');

    // no máximo 3 pedidos por telemóvel a cada 10 minutos
    const cache = CacheService.getScriptCache();
    const chave = 'tel_' + tel.replace(/\D/g, '');
    const n = Number(cache.get(chave) || 0);
    if (n >= 3) return resposta_('limite');
    cache.put(chave, String(n + 1), 600);

    const lock = LockService.getScriptLock();
    lock.waitLock(10000);
    try {
      const folha = folha_();
      // evita fórmulas injetadas: texto que comece por = + - @ fica com apóstrofo
      const seguro = v => /^[=+\-@]/.test(v) ? "'" + v : v;
      folha.appendRow([new Date(), 'Novo', nome, tel, limpo('email'), servico, limpo('para_quem'),
                       pref, limpo('mensagem'), 'Sim', limpo('origem')].map(v => typeof v === 'string' ? seguro(v) : v));
    } finally {
      lock.releaseLock();
    }

    MailApp.sendEmail({
      to: EMAIL_AVISO,
      subject: 'Novo pedido de marcação pelo site: ' + servico,
      body: [
        'Novo pedido de marcação recebido pelo site.', '',
        'Nome: ' + nome, 'Telemóvel: ' + tel, 'E-mail: ' + (limpo('email') || '—'),
        'Serviço: ' + servico, 'Para quem: ' + (limpo('para_quem') || '—'),
        'Preferências: ' + pref, 'Mensagem: ' + (limpo('mensagem') || '—'), '',
        'Responder por WhatsApp: https://wa.me/351' + tel.replace(/\D/g, '').replace(/^351/, ''), '',
        'O pedido ficou registado no separador "' + SEPARADOR + '" da folha de gestão.'
      ].join('\n')
    });
    return resposta_('ok');
  } catch (err) {
    console.error(err);
    return resposta_('erro');
  }
}

function doGet() {
  return resposta_('Little Lotus — pedidos do site: ativo');
}

function folha_() {
  const ss = SpreadsheetApp.openById(ID_FOLHA);
  let sh = ss.getSheetByName(SEPARADOR);
  if (!sh) {
    sh = ss.insertSheet(SEPARADOR);
    sh.appendRow(CABECALHO);
    sh.setFrozenRows(1);
    sh.getRange(1, 1, 1, CABECALHO.length).setFontWeight('bold').setBackground('#D8EEEE');
  }
  return sh;
}

function resposta_(texto) {
  return ContentService.createTextOutput(texto).setMimeType(ContentService.MimeType.TEXT);
}

/** Corra uma vez no editor para dar as autorizações e testar a gravação e o e-mail. */
function testar() {
  doPost({ parameter: { nome: 'Teste', telefone: '934296636', servico: 'Baby spa',
                        preferencias: 'Teste do formulário', consentimento: 'sim', origem: 'teste' } });
}

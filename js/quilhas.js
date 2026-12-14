/* Catálogo dos jogos de quilhas Baltazar.
   Um lugar só pra preço, sistemas e foto: usado pela home, pela proposta,
   pelo admin (window.QUILHAS) e pelas APIs (require). preco null = sob consulta. */
(function (root) {
  var JOGOS = [
    { id: 'Triquilha', nome: 'Triquilha', detalhe: '3 quilhas (thruster)', preco: 450, sistemas: ['FCS II', 'Futures'],
      foto: { 'FCS II': 'quilhas-fcs2.jpg', 'Futures': 'quilhas-futures.jpg' } },
    { id: 'Twin', nome: 'Twin', detalhe: '2 quilhas', preco: 450, sistemas: ['FCS II', 'Futures'], foto: 'quilhas-twin.jpg' },
    { id: 'Twin + 1', nome: 'Twin + 1', detalhe: '2 quilhas e um estabilizador', preco: null, sistemas: ['FCS II', 'Futures'], foto: 'quilhas-twin1.jpg' },
    { id: 'Quad', nome: 'Quad', detalhe: '4 quilhas', preco: 550, sistemas: ['FCS II', 'Futures'], foto: 'quilhas-quad.jpg' },
    { id: 'Single fin', nome: 'Single fin', detalhe: '1 quilha central', preco: null, sistemas: ['Caixa US'], foto: 'quilhas-single.jpg' },
  ];
  function jogo(id) { for (var i = 0; i < JOGOS.length; i++) if (JOGOS[i].id === id) return JOGOS[i]; return null; }
  function foto(j, sistema) {
    var f = typeof j.foto === 'string' ? j.foto : (j.foto[sistema] || j.foto[j.sistemas[0]]);
    return '/images/quilhas/' + f;
  }
  function precoTxt(j) { return j && j.preco ? 'R$ ' + j.preco.toLocaleString('pt-BR') : 'sob consulta'; }
  // "Quad · Futures" -> { jogo, sistema, texto }. Aceita o formato antigo ("FCS II" = triquilha).
  function ler(txt) {
    txt = String(txt || '').trim();
    if (txt === 'FCS II' || txt === 'Futures') txt = 'Triquilha · ' + txt;
    var p = txt.split(' · '), j = jogo(p[0]);
    if (!j || p.length !== 2 || j.sistemas.indexOf(p[1]) < 0) return null;
    return { jogo: j, sistema: p[1], texto: j.id + ' · ' + p[1] };
  }
  var Q = { JOGOS: JOGOS, jogo: jogo, foto: foto, precoTxt: precoTxt, ler: ler };
  if (typeof module !== 'undefined' && module.exports) module.exports = Q; else root.QUILHAS = Q;
})(typeof window !== 'undefined' ? window : this);

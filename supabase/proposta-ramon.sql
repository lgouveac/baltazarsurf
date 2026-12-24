-- Proposta do Ramon (pedido BC-20261224-3604): Mid-Length 7'0" com as medidas do César.
-- Nome e contato vêm do próprio pedido (não ficam no repositório).
-- Preço: R$ 3.200 com pintura; Promoção de Natal leva a R$ 2.500 (R$ 700 de desconto, ~22%).
insert into public.proposals (lead_pedido, cliente_nome, cliente_contato, modelo, imagem, detalhes, tamanho, medidas,
  pintura, quilhas, nota_shaper, preco_tabela, cupom, desconto_pct, preco_final, status, escolhe_cores, escolhe_quilhas)
select l.pedido, l.nome, l.contato,
  'Mid-Length 7''0" sob medida', 'IMG_6837.jpeg',
  'Na foto, a referência que você escolheu (Mid-Length 7''3" Round Tail Channels). A sua sai em 7''0".',
  '7''0"', '7''0" × 20 3/4" × 2 1/2" · 38,5 L',
  'Inclusa. Você escolhe as cores logo abaixo', 'Triquilha com canaletas',
  'Triquilha com canaleta e essas medidas são o ideal pro tipo de prancha que você quer.',
  3200, 'Promoção de Natal', 22, 2500, 'enviada', true, false
from public.leads l
where l.pedido = 'BC-20261224-3604'
  and not exists (select 1 from public.proposals p where p.lead_pedido = 'BC-20261224-3604');

-- Só o token (id) da proposta, pra montar o link.
select id from public.proposals where lead_pedido = 'BC-20261224-3604';

-- Baltazar Customs: pedidos do site e propostas para o cliente aprovar.
-- Rode UMA vez no SQL Editor do Supabase. Pode rodar de novo sem estragar nada.
--
-- leads      = cada pedido enviado pelo formulário do site (salvo pelo /api/lead,
--              além do email). Só o admin lê.
-- proposals  = a proposta final que o shaper monta a partir do pedido. O id é o
--              token do link que vai pro cliente (/proposta?t=<id>). O cliente
--              não lê a tabela: só acessa a proposta dele pelas funções abaixo.

-- ---------------------------------------------------------------- leads
create table if not exists public.leads (
  id          uuid primary key default gen_random_uuid(),
  pedido      text unique,
  created_at  timestamptz not null default now(),
  nome        text,
  contato     text,
  modelo      text,
  altura      text,
  peso        text,
  nivel       text,
  onda        text,
  mensagem    text,
  cupom       text,
  referencias jsonb not null default '[]'::jsonb,
  origem      text
);
-- Jogo de quilhas Baltazar pedido no formulário ("Jogo · Sistema"; vazio = não quis).
alter table public.leads add column if not exists kit_quilhas text;
alter table public.leads enable row level security;

drop policy if exists leads_insert_site on public.leads;
create policy leads_insert_site on public.leads
  for insert to anon, authenticated with check (true);          -- o site só grava, nunca lê

drop policy if exists leads_admin_all on public.leads;
create policy leads_admin_all on public.leads
  for all using (exists (select 1 from public.profiles p where p.id = auth.uid() and p.role in ('owner','shaper')))
  with check (exists (select 1 from public.profiles p where p.id = auth.uid() and p.role in ('owner','shaper')));

-- ---------------------------------------------------------------- proposals
create table if not exists public.proposals (
  id               uuid primary key default gen_random_uuid(),
  created_at       timestamptz not null default now(),
  updated_at       timestamptz not null default now(),
  lead_pedido      text,
  cliente_nome     text not null,
  cliente_contato  text,
  lang             text not null default 'pt' check (lang in ('pt','en','es')),
  modelo           text not null,
  imagem           text not null default '',
  detalhes         text not null default '',
  tamanho          text,
  medidas          text,
  pintura          text,
  quilhas          text,
  observacoes      text,
  nota_shaper      text,
  preco_tabela     integer not null,
  cupom            text,
  desconto_pct     integer not null default 0 check (desconto_pct between 0 and 100),
  preco_final      integer not null,
  prazo            text,
  status           text not null default 'enviada' check (status in ('rascunho','enviada','aceita','cancelada')),
  aceito_em        timestamptz,
  aceito_nome      text
);
-- Escolhas que o cliente faz na própria página, junto com o de acordo.
alter table public.proposals add column if not exists escolhe_cores   boolean not null default false;
alter table public.proposals add column if not exists escolhe_quilhas boolean not null default false;
alter table public.proposals add column if not exists escolha_cores   text;
alter table public.proposals add column if not exists escolha_quilhas text;
-- Mais de uma prancha na mesma proposta: cada uma em itens (modelo, imagem,
-- detalhes, tamanho, medidas, pintura, quilhas, observacoes, preco_tabela e as
-- pré-escolhas pre_quilha/pre_sistema/pre_cores). Vazio = proposta de uma prancha.
alter table public.proposals add column if not exists itens jsonb not null default '[]'::jsonb;
-- Frete (já somado no preco_final) e a descrição dele pro cliente.
alter table public.proposals add column if not exists frete integer;
alter table public.proposals add column if not exists frete_desc text;
-- Jogo de quilhas Baltazar (R$ 450). kit_incluido: já está no preco_final.
-- kit_sistema: FCS II ou Futures definido pelo shaper (vazio = o cliente escolhe).
-- escolha_kit: o que o cliente marcou na página (incluir o jogo / sistema).
alter table public.proposals add column if not exists kit_incluido boolean not null default false;
alter table public.proposals add column if not exists kit_sistema text;
alter table public.proposals add column if not exists kit_preco integer not null default 450;
alter table public.proposals add column if not exists escolha_kit text;

alter table public.proposals enable row level security;

drop policy if exists proposals_admin_all on public.proposals;
create policy proposals_admin_all on public.proposals
  for all using (exists (select 1 from public.profiles p where p.id = auth.uid() and p.role in ('owner','shaper')))
  with check (exists (select 1 from public.profiles p where p.id = auth.uid() and p.role in ('owner','shaper')));

create or replace function public.touch_proposals() returns trigger language plpgsql as $$
begin new.updated_at = now(); return new; end $$;
drop trigger if exists proposals_touch on public.proposals;
create trigger proposals_touch before update on public.proposals for each row execute function public.touch_proposals();

-- O cliente vê a proposta dele pelo token, e só ela.
create or replace function public.get_proposal(t uuid)
returns setof public.proposals language sql security definer set search_path = public as $$
  select * from public.proposals where id = t and status in ('enviada','aceita');
$$;

-- "De acordo": registra uma vez (aceitar de novo não muda data, nome nem escolhas).
-- Cores e quilhas só são gravadas quando a proposta deixa o cliente escolher.
drop function if exists public.accept_proposal(uuid, text);
drop function if exists public.accept_proposal(uuid, text, text, text);
create or replace function public.accept_proposal(t uuid, nome text, cores text default null, quilhas text default null, kit text default null)
returns setof public.proposals language sql security definer set search_path = public as $$
  update public.proposals
     set status = 'aceita',
         aceito_em = coalesce(aceito_em, now()),
         aceito_nome = coalesce(aceito_nome, left(nullif(trim(nome), ''), 120)),
         escolha_cores = case when escolhe_cores then coalesce(escolha_cores, left(nullif(trim(cores), ''), 1500)) else escolha_cores end,
         escolha_quilhas = case when escolhe_quilhas then coalesce(escolha_quilhas, left(nullif(trim(quilhas), ''), 400)) else escolha_quilhas end,
         -- jogo de quilhas: o cliente adiciona (ou escolhe o sistema do jogo incluído); só FCS II ou Futures
         escolha_kit = case when (not kit_incluido or kit_sistema is null or kit_sistema !~ ' · ') and (kit ~ '^(Triquilha|Twin|Twin \+ 1|Quad) · (FCS II|Futures)$' or kit = 'Single fin · Caixa US')
                            then coalesce(escolha_kit, kit) else escolha_kit end
   where id = t and status in ('enviada','aceita')
  returning *;
$$;

revoke all on function public.get_proposal(uuid) from public;
revoke all on function public.accept_proposal(uuid, text, text, text, text) from public;
grant execute on function public.get_proposal(uuid) to anon, authenticated;
grant execute on function public.accept_proposal(uuid, text, text, text, text) to anon, authenticated;

-- ---------------------------------------------------------------- Eduardo (BC-20261011-8432)
insert into public.leads (pedido, created_at, nome, contato, altura, peso, nivel, mensagem, cupom, origem)
values ('BC-20261011-8432', '2026-10-11 17:31:00-03', 'Eduardo', '21995630013', '182', '105', 'Iniciante',
        'Acredito que a minha prancha ideal seja 8''6" e 100 litros. Mas aceito sugestões',
        'CARBON1000', 'https://www.baltazarcustomssurfboards.com/')
on conflict (pedido) do nothing;

insert into public.proposals (id, lead_pedido, cliente_nome, cliente_contato, modelo, imagem, detalhes, tamanho, medidas, pintura, quilhas,
                              observacoes, nota_shaper, preco_tabela, cupom, desconto_pct, preco_final)
values ('d323316e-1616-48ec-95e8-f57570aecbba', 'BC-20261011-8432', 'Eduardo', '21995630013',
        'Fun Board 8''6" sob medida', 'upload-1785695731210-wp5ly5.jpg',
        'Na foto, o Fun Board que o César escolheu como base pra sua. A sua sai em 8''6".', '8''6"',
        'Volume calculado pelo shaper para 182 cm, 105 kg e nível iniciante',
        'A combinar com o shaper', 'A combinar com o shaper',
        'Você comentou 8''6" e 100 litros. O tamanho fica em 8''6"; a litragem sai das suas medidas.',
        'Não precisa se preocupar com o volume: ele vai estar de acordo com as suas medidas. Vou fazer a sua prancha em 8''6".',
        3600, 'CARBON1000', 10, 3240)
on conflict (id) do nothing;

-- Se a proposta já existia (SQL rodado antes), atualiza modelo e foto.
update public.proposals
   set modelo = 'Fun Board 8''6" sob medida',
       imagem = 'upload-1785695731210-wp5ly5.jpg',
       detalhes = 'Na foto, o Fun Board que o César escolheu como base pra sua. A sua sai em 8''6".'
 where id = 'd323316e-1616-48ec-95e8-f57570aecbba' and imagem = '';

-- Link da proposta do Eduardo:
-- https://www.baltazarcustomssurfboards.com/proposta?t=d323316e-1616-48ec-95e8-f57570aecbba

-- Faz a API do Supabase enxergar as tabelas e funções novas na hora.
notify pgrst, 'reload schema';
